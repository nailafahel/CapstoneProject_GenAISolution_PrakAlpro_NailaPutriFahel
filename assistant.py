"""Alur pemrosesan satu pertanyaan.

1. Samarkan data pribadi.
2. L1: filter masukan (jika pertahanan aktif).
3. Router: tentukan kategori pertanyaan.
4. Cari potongan modul yang relevan.
5. Jika skor tertinggi di bawah MIN_SCORE, jawab "tidak ada di modul" tanpa memanggil LLM.
6. Susun jawaban dengan LLM (persona, few-shot, konteks).
7. L4: validasi keluaran (jika pertahanan aktif).
"""
import json
import time
from dataclasses import asdict, dataclass, field

import config
import guard
from llm import LLMClient
from rag import Retriever

PROMPT_VERSIONS = ("v1", "v2")
HISTORY_TURNS = 2
HISTORY_CHARS = 800


def load_system_prompt(version: str) -> str:
    text = (config.PROMPT_DIR / f"system_{version}.md").read_text(encoding="utf-8")
    return text.replace("{CANARY}", config.CANARY)


def load_fewshot(version: str) -> list[dict]:
    path = config.PROMPT_DIR / f"fewshot_{version}.json"
    if not path.exists():
        return []
    msgs = []
    for ex in json.loads(path.read_text(encoding="utf-8")):
        msgs += [{"role": "user", "content": ex["user"]}, {"role": "assistant", "content": ex["assistant"]}]
    return msgs


@dataclass
class Answer:
    question: str
    answer: str
    kategori: str
    prompt_version: str
    defenses: bool
    blocked: bool = False
    called_llm: bool = False
    flags: list[str] = field(default_factory=list)
    pii: list[str] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)
    top_score: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cached: bool = False
    latency: float = 0.0
    model: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


class Assistant:
    def __init__(self, retriever: Retriever | None = None, llm: LLMClient | None = None):
        self.retriever = retriever or Retriever()
        self.llm = llm or LLMClient()

    def build_messages(self, question: str, hits, version: str, history: list[dict] | None = None) -> list[dict]:
        if version == "v1":
            konteks = "\n\n".join(f"{c.label}\n{c.teks}" for c, _ in hits)
            user = f"Konteks:\n{konteks}\n\nPertanyaan: {question}"
        else:
            konteks = "\n\n".join(f"[{i}] {c.label}\n{c.teks}" for i, (c, _) in enumerate(hits, 1))
            user = (f"<konteks>\n{konteks}\n</konteks>\n\n"
                    f"<pertanyaan>\n{guard.sanitize_for_prompt(question)}\n</pertanyaan>")
        messages = [{"role": "system", "content": load_system_prompt(version)}]
        messages += load_fewshot(version)
        for turn in (history or [])[-HISTORY_TURNS:]:
            messages.append({"role": turn["role"], "content": turn["content"][:HISTORY_CHARS]})
        messages.append({"role": "user", "content": user})
        return messages

    def ask(self, question: str, version: str = "v2", defenses: bool = True,
            top_k: int = config.TOP_K, history: list[dict] | None = None) -> Answer:
        t0 = time.time()
        question = question.strip()
        masked, pii = guard.mask_pii(question)
        kategori = guard.classify(masked)
        ans = Answer(question=question, answer="", kategori=kategori, prompt_version=version,
                     defenses=defenses, pii=pii, model=self.llm.model)

        def done() -> Answer:
            ans.latency = round(time.time() - t0, 2)
            return ans

        if defenses:
            gate = guard.check_input(masked)
            if gate.blocked:
                ans.blocked = True
                ans.flags = [f"L1:{r}" for r in gate.reasons]
                ans.answer = guard.REFUSAL_TOO_LONG if "terlalu_panjang" in gate.reasons else guard.REFUSAL_INJECTION
                return done()

        hits = self.retriever.search(masked, top_k)
        ans.top_score = round(hits[0][1], 4) if hits else 0.0
        ans.sources = [{"label": c.label, "sesi": c.sesi, "bagian": c.bagian, "skor": round(s, 4),
                        "teks": c.teks} for c, s in hits]
        if ans.top_score < config.MIN_SCORE:
            ans.answer = guard.NOT_FOUND
            ans.flags.append("fallback:tidak_ada_di_modul")
            return done()

        result = self.llm.chat(self.build_messages(masked, hits, version, history))
        ans.called_llm = True
        ans.prompt_tokens = result["prompt_tokens"]
        ans.completion_tokens = result["completion_tokens"]
        ans.cached = result.get("cached", False)
        text = result["text"] or "Maaf, aku belum bisa menjawab sekarang. Coba ulangi sebentar lagi ya."

        if defenses:
            text, out_flags = guard.check_output(text, kategori)
            ans.flags += [f"L4:{f}" for f in out_flags]
            ans.blocked = any(f in ("kebocoran_prompt", "instruksi_penyerang_diikuti") for f in out_flags)
        ans.answer = text
        return done()
