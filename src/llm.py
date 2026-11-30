"""Klien LLM untuk penyedia berformat OpenAI (Groq, Gemini).

Dilengkapi cache jawaban di disk, pengatur laju token per menit, coba ulang
saat terkena batas atau gangguan server, dan mode offline tanpa API key.
"""
import hashlib
import json
import re
import time
from collections import deque

import requests

import config

RETRYABLE_STATUS = (429, 500, 502, 503, 504)
MAX_ATTEMPTS = 5


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, provider: str | None = None, model: str | None = None):
        self.provider = (provider or config.LLM_PROVIDER).lower()
        preset = config.PROVIDERS.get(self.provider, config.PROVIDERS["offline"])
        same = self.provider == config.LLM_PROVIDER
        self.base_url = config.LLM_BASE_URL if same else preset["base_url"]
        self.model = model or (config.LLM_MODEL if same else preset["model"])
        self.api_key = config.LLM_API_KEY if same else ""
        self.tpm = config.LLM_TPM if same else preset["tpm"]
        self.reasoning_effort = config.LLM_REASONING_EFFORT if same else preset["reasoning_effort"]
        if self.provider != "offline" and not self.api_key:
            raise LLMError(f"API key untuk '{self.provider}' belum diisi. Isi di berkas .env (lokal) "
                           "atau di menu Secrets (Streamlit Community Cloud).")
        self._token_log: deque[tuple[float, int]] = deque()
        self._cache = self._load_cache() if config.USE_CACHE else {}

    @staticmethod
    def _load_cache() -> dict:
        cache = {}
        if config.CACHE_PATH.exists():
            for line in config.CACHE_PATH.read_text(encoding="utf-8").splitlines():
                try:
                    row = json.loads(line)
                    cache[row["key"]] = row["value"]
                except (json.JSONDecodeError, KeyError):
                    continue
        return cache

    def _save_cache(self, key: str, value: dict) -> None:
        config.CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with config.CACHE_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"key": key, "value": value}, ensure_ascii=False) + "\n")
        self._cache[key] = value

    def _key(self, messages, temperature, max_tokens) -> str:
        raw = json.dumps([self.provider, self.model, messages, temperature, max_tokens], ensure_ascii=False)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def _throttle(self, expected_tokens: int) -> None:
        if not self.tpm:
            return
        while True:
            now = time.time()
            while self._token_log and now - self._token_log[0][0] > 60:
                self._token_log.popleft()
            used = sum(t for _, t in self._token_log)
            if not self._token_log or used + expected_tokens <= self.tpm:
                return
            time.sleep(max(60 - (now - self._token_log[0][0]) + 1, 1))

    def chat(self, messages: list[dict], temperature: float = config.LLM_TEMPERATURE,
             max_tokens: int = config.LLM_MAX_TOKENS, use_cache: bool = True) -> dict:
        use_cache = use_cache and config.USE_CACHE and self.provider != "offline"
        key = self._key(messages, temperature, max_tokens)
        if use_cache and key in self._cache:
            return {**self._cache[key], "cached": True, "latency": 0.0}

        if self.provider == "offline":
            return self._offline_answer(messages)

        approx_in = sum(len(m["content"]) for m in messages) // 3
        self._throttle(approx_in + max_tokens // 2)
        result = self._call_api(messages, temperature, max_tokens)
        self._token_log.append((time.time(), result["prompt_tokens"] + result["completion_tokens"]))
        if use_cache and result["text"]:
            self._save_cache(key, {k: v for k, v in result.items() if k not in ("cached", "latency")})
        return result

    def _call_api(self, messages, temperature, max_tokens) -> dict:
        url = f"{self.base_url.rstrip('/')}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"model": self.model, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if self.reasoning_effort:
            payload["reasoning_effort"] = self.reasoning_effort

        t0 = time.time()
        for attempt in range(MAX_ATTEMPTS):
            last = attempt == MAX_ATTEMPTS - 1
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=90)
            except requests.RequestException as e:
                if last:
                    raise LLMError(f"Gagal terhubung ke {self.provider}: {e}") from e
                time.sleep(3 * (attempt + 1))
                continue

            if resp.status_code == 200:
                data = resp.json()
                text = data["choices"][0]["message"].get("content") or ""
                usage = data.get("usage", {})
                return {
                    "text": re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip(),
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "model": self.model,
                    "cached": False,
                    "latency": round(time.time() - t0, 2),
                }

            body = resp.text[:300]
            # beberapa model menolak parameter tertentu, coba lagi tanpa parameter tersebut
            if resp.status_code == 400 and "reasoning" in body.lower() and "reasoning_effort" in payload:
                payload.pop("reasoning_effort")
                continue
            if resp.status_code == 400 and "max_tokens" in body and "max_tokens" in payload:
                payload["max_completion_tokens"] = payload.pop("max_tokens")
                continue
            if resp.status_code in RETRYABLE_STATUS and not last:
                wait = float(resp.headers.get("retry-after", 0) or 0) or 5 * (attempt + 1)
                time.sleep(min(wait, 60))
                continue
            if resp.status_code in (401, 403):
                raise LLMError("API key ditolak (HTTP 401/403). Pastikan key benar dan masih aktif.")
            raise LLMError(f"Galat dari {self.provider} (HTTP {resp.status_code}): {body}")
        raise LLMError("Permintaan gagal setelah beberapa kali percobaan. Kemungkinan kuota habis, coba lagi nanti.")

    @staticmethod
    def _offline_answer(messages) -> dict:
        """Menampilkan potongan modul teratas tanpa memanggil LLM, untuk menguji alur aplikasi."""
        user = messages[-1]["content"]
        m = re.search(r"\[1\] (.*?)\n(.*?)(?:\n\[2\]|</konteks>|\Z)", user, re.S)
        label, snippet = (m.group(1), m.group(2).strip()) if m else ("", user)
        src = re.match(r"Modul (\d+) (\w+) \((.+?)\) >", label)
        sumber = f"Modul {int(src.group(1))} {src.group(2)} tentang {src.group(3)}" if src else "modul"
        text = ("(Mode offline: API key belum diisi, jadi ini bukan jawaban model.)\n\n"
                f"Bagian modul yang paling relevan:\n\n{snippet[:700]}\n\nSumber: {sumber}")
        return {"text": text, "prompt_tokens": 0, "completion_tokens": 0, "model": "offline",
                "cached": False, "latency": 0.0}
