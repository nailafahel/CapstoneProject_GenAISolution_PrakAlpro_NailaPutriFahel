"""Memeriksa apakah API key sudah benar. Jalankan: python tools/cek_koneksi.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import config  # noqa: E402
from llm import LLMClient, LLMError  # noqa: E402


def main() -> None:
    print(f"Penyedia : {config.LLM_PROVIDER}")
    print(f"Model    : {config.LLM_MODEL}")
    print(f"API key  : {'terisi' if config.LLM_API_KEY else 'kosong'}")
    if config.LLM_PROVIDER == "offline":
        raise SystemExit("\nMasih mode offline. Isi GROQ_API_KEY di berkas .env terlebih dahulu.")
    try:
        r = LLMClient().chat([{"role": "user", "content": "Jawab satu kata saja: halo"}],
                             max_tokens=200, use_cache=False)
    except LLMError as e:
        raise SystemExit(f"\nGAGAL: {e}") from e
    print(f"\nBERHASIL. Jawaban model: {r['text']!r} "
          f"({r['prompt_tokens']}+{r['completion_tokens']} token, {r['latency']} detik)")


if __name__ == "__main__":
    main()
