"""Perkiraan biaya penggunaan LLM.

biaya = (token_masuk x harga_masuk + token_keluar x harga_keluar) / 1.000.000
Harga dalam USD per satu juta token sesuai dokumentasi Groq (diperiksa 29 November 2026).
"""
import argparse
import json
from pathlib import Path

PRICES = {
    "openai/gpt-oss-120b": {"input": 0.15, "output": 0.60, "cached_input": 0.075},
    "openai/gpt-oss-20b": {"input": 0.075, "output": 0.30, "cached_input": 0.037},
}
DEFAULT_MODEL = "openai/gpt-oss-120b"
USD_TO_IDR = 16_500  # asumsi kurs
WEEKS_PER_MONTH = 4.3


def cost_usd(prompt_tokens: int, completion_tokens: int, model: str = DEFAULT_MODEL) -> float:
    p = PRICES.get(model, PRICES[DEFAULT_MODEL])
    return (prompt_tokens * p["input"] + completion_tokens * p["output"]) / 1_000_000


def monthly_estimate(avg_in: float, avg_out: float, praktikan: int, tanya_per_minggu: float,
                     cache_hit: float = 0.0, fallback_rate: float = 0.0, model: str = DEFAULT_MODEL) -> dict:
    """cache_hit dan fallback_rate adalah porsi pertanyaan yang tidak memanggil LLM."""
    total_q = praktikan * tanya_per_minggu * WEEKS_PER_MONTH
    llm_q = total_q * (1 - cache_hit) * (1 - fallback_rate)
    usd = cost_usd(int(avg_in * llm_q), int(avg_out * llm_q), model)
    return {
        "pertanyaan_per_bulan": round(total_q),
        "panggilan_llm": round(llm_q),
        "biaya_usd": round(usd, 4),
        "biaya_idr": round(usd * USD_TO_IDR),
        "per_praktikan_idr": round(usd * USD_TO_IDR / max(praktikan, 1), 1),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Perkiraan biaya bulanan dari hasil evaluasi.")
    ap.add_argument("--hasil", default="eval/results/eval_v2.jsonl", help="berkas hasil eval.run_eval")
    ap.add_argument("--praktikan", type=int, default=40)
    ap.add_argument("--tanya", type=float, default=5, help="pertanyaan per praktikan per minggu")
    args = ap.parse_args()

    path = Path(args.hasil)
    if not path.exists():
        raise SystemExit(f"{path} belum ada. Jalankan python -m eval.run_eval terlebih dahulu.")
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    called = [r for r in rows if r["called_llm"]]
    if not called:
        raise SystemExit("Belum ada jawaban dari LLM. Jalankan evaluasi dengan API key yang aktif.")
    avg_in = sum(r["prompt_tokens"] for r in called) / len(called)
    avg_out = sum(r["completion_tokens"] for r in called) / len(called)
    fallback = 1 - len(called) / len(rows)

    print(f"Rata-rata token per panggilan: masuk {avg_in:.0f}, keluar {avg_out:.0f} (dari {len(called)} panggilan)")
    print(f"Biaya satu pertanyaan: ${cost_usd(int(avg_in), int(avg_out)):.6f}\n")
    print("| Skenario | Praktikan | Tanya/minggu | Cache hit | Pertanyaan/bulan | Biaya/bulan (USD) "
          "| Biaya/bulan (Rp) |")
    print("|---|---|---|---|---|---|---|")
    scenarios = [
        ("Satu kelas", args.praktikan, args.tanya, 0.0),
        ("Satu kelas + cache", args.praktikan, args.tanya, 0.3),
        ("Satu angkatan (5 kelas)", args.praktikan * 5, args.tanya, 0.3),
        ("Minggu ujian (3x lipat)", args.praktikan * 5, args.tanya * 3, 0.3),
    ]
    for nama, n, t, c in scenarios:
        e = monthly_estimate(avg_in, avg_out, n, t, c, fallback)
        print(f"| {nama} | {n} | {t:g} | {c:.0%} | {e['pertanyaan_per_bulan']} | {e['biaya_usd']} "
              f"| {e['biaya_idr']:,} |")


if __name__ == "__main__":
    main()
