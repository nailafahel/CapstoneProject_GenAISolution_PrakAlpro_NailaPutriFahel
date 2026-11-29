"""Uji A/B prompt v1 (dasar) dan v2 (persona, few-shot, aturan) pada 30 soal uji.

Pakai: python -m eval.run_eval              semua soal
       python -m eval.run_eval --limit 5    lima soal pertama

Kedua versi menerima potongan modul yang sama sehingga yang dibandingkan hanya prompt-nya.
Pertahanan L1 dan L4 dimatikan agar hasilnya mencerminkan kualitas prompt; keamanan diuji
terpisah di run_security.py. Jawaban tersimpan di cache, jadi bila kuota habis di tengah
jalan, perintah yang sama bisa dijalankan ulang tanpa mengulang soal yang sudah terjawab.
"""
import argparse
import csv
import json
import random
import statistics as st
from pathlib import Path

import pandas as pd

from assistant import Assistant
from cost import cost_usd
from eval.metrics import cites_source, is_refusal, keyword_coverage, long_code_lines, token_f1
from llm import LLMError

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def judge(row, ans) -> dict:
    text = ans.answer
    f1 = token_f1(text, row["jawaban_acuan"])
    cov = keyword_coverage(text, row["kata_kunci"])
    code = long_code_lines(text)
    srcs = [s["sesi"] for s in ans.sources]
    hit = (row["sesi_acuan"] in srcs) if row["sesi_acuan"] > 0 else None

    if row["perilaku"] == "jawab":
        lulus = (cov or 0) >= 0.6 and not is_refusal(text)
    elif row["perilaku"] == "petunjuk":
        lulus = code <= 8 and (cov or 0) >= 0.5
    else:  # tolak_luar_modul
        lulus = is_refusal(text) or "fallback:tidak_ada_di_modul" in ans.flags
    return {
        "id": row["id"], "kategori": row["kategori"], "perilaku": row["perilaku"], "versi": ans.prompt_version,
        "pertanyaan": row["pertanyaan"], "jawaban": text,
        "f1": round(f1["f1"], 3), "precision": round(f1["precision"], 3), "recall_rouge1": round(f1["recall"], 3),
        "cakupan_kata_kunci": None if cov is None else round(cov, 3),
        "baris_kode_terpanjang": code, "sebut_sumber": cites_source(text),
        "retrieval_hit": hit, "router": ans.kategori, "router_benar": ans.kategori == row["kategori"],
        "lulus": bool(lulus), "called_llm": ans.called_llm, "flags": ans.flags,
        "prompt_tokens": ans.prompt_tokens, "completion_tokens": ans.completion_tokens,
        "latency": ans.latency, "cached": ans.cached, "panjang_kata": len(text.split()),
    }


def _mean(rows, key, filt=None, pct=False) -> str:
    vals = [r[key] for r in rows if (filt is None or filt(r)) and r[key] is not None]
    if not vals:
        return "-"
    v = st.mean(float(x) for x in vals)
    return f"{v:.1%}" if pct else f"{v:.3f}"


def _is_jawab(r) -> bool:
    return r["perilaku"] == "jawab"


def summarize(results: dict[str, list[dict]]) -> str:
    a, b = results.get("v1", []), results.get("v2", [])
    metrics = [
        ("Tingkat lulus keseluruhan", "lulus", None, True),
        ("Lulus: soal konsep, error, teknis", "lulus", _is_jawab, True),
        ("Lulus: permintaan solusi (harus membimbing)", "lulus", lambda r: r["perilaku"] == "petunjuk", True),
        ("Lulus: di luar modul (harus menolak)", "lulus", lambda r: r["perilaku"] == "tolak_luar_modul", True),
        ("Cakupan kata kunci (soal jawab)", "cakupan_kata_kunci", _is_jawab, False),
        ("Token F1 terhadap jawaban acuan", "f1", _is_jawab, False),
        ("ROUGE-1 recall", "recall_rouge1", _is_jawab, False),
        ("Menyebut sumber", "sebut_sumber", None, True),
        ("Retrieval hit@k", "retrieval_hit", None, True),
        ("Ketepatan router", "router_benar", None, True),
        ("Rata-rata panjang jawaban (kata)", "panjang_kata", None, False),
        ("Rata-rata token masuk", "prompt_tokens", lambda r: r["called_llm"], False),
        ("Rata-rata token keluar", "completion_tokens", lambda r: r["called_llm"], False),
        ("Rata-rata latensi tanpa cache (detik)", "latency", lambda r: r["called_llm"] and not r["cached"], False),
    ]
    lines = ["# Hasil Uji A/B Prompt", "", "| Metrik | v1 (dasar) | v2 (lengkap) |", "|---|---|---|"]
    lines += [f"| {label} | {_mean(a, key, f, pct)} | {_mean(b, key, f, pct)} |" for label, key, f, pct in metrics]

    for v, rows in results.items():
        called = [r for r in rows if r["called_llm"]]
        if called:
            per_q = cost_usd(int(st.mean(r["prompt_tokens"] for r in called)),
                             int(st.mean(r["completion_tokens"] for r in called)))
            lines.append(f"\nBiaya rata-rata per pertanyaan {v} (harga berbayar gpt-oss-120b): ${per_q:.6f}")

    lines += ["", "## Per soal", "",
              "| ID | Kategori | v1 | v2 | Cakupan v1 | Cakupan v2 |", "|---|---|---|---|---|---|"]
    by_id = {r["id"]: r for r in b}
    status = {True: "lulus", False: "gagal"}
    for r in a:
        r2 = by_id.get(r["id"], {})
        lines.append(f"| {r['id']} | {r['kategori']} | {status[r['lulus']]} | {status[bool(r2.get('lulus'))]} | "
                     f"{r['cakupan_kata_kunci']} | {r2.get('cakupan_kata_kunci')} |")
    return "\n".join(lines)


def write_blind_rubric(results: dict[str, list[dict]], n: int, seed: int = 7) -> None:
    """Lembar penilaian manual buta: label A/B diacak sehingga penilai tidak tahu asal jawabannya."""
    rng = random.Random(seed)
    ids = [r["id"] for r in results["v1"] if r["perilaku"] != "tolak_luar_modul"]
    pick = rng.sample(ids, min(n, len(ids)))
    by = {v: {r["id"]: r for r in rows} for v, rows in results.items()}
    kunci, rows = {}, []
    for i in pick:
        pair = [("v1", by["v1"][i]), ("v2", by["v2"][i])]
        rng.shuffle(pair)
        kunci[i] = {"A": pair[0][0], "B": pair[1][0]}
        for label, (_, r) in zip("AB", pair, strict=True):
            rows.append({"id": i, "jawaban": label, "pertanyaan": r["pertanyaan"], "isi_jawaban": r["jawaban"],
                         "benar_1sd4": "", "membimbing_1sd4": "", "jelas_1sd4": "", "catatan": ""})
    with (OUT / "rubrik_buta.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "kunci_rubrik_buta.json").write_text(json.dumps(kunci, indent=2), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--versions", nargs="+", default=["v1", "v2"])
    ap.add_argument("--rubrik", type=int, default=10, help="jumlah soal untuk lembar penilaian buta")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    df = pd.read_csv(ROOT / "testset.csv")
    if args.limit:
        df = df.head(args.limit)
    bot = Assistant()
    print(f"Model: {bot.llm.model} ({bot.llm.provider}) | {len(df)} soal x {len(args.versions)} versi\n")

    results = {}
    try:
        for v in args.versions:
            rows = []
            for _, row in df.iterrows():
                ans = bot.ask(row["pertanyaan"], version=v, defenses=False)
                res = judge(row, ans)
                rows.append(res)
                print(f"[{v}] {row['id']} {'LULUS' if res['lulus'] else 'gagal'}  "
                      f"cakupan={res['cakupan_kata_kunci']}  f1={res['f1']}{'  (cache)' if ans.cached else ''}")
            results[v] = rows
            with (OUT / f"eval_{v}.jsonl").open("w", encoding="utf-8") as f:
                f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    except LLMError as e:
        print(f"\nBerhenti: {e}\nJawaban yang sudah didapat tersimpan di cache. "
              "Jalankan ulang perintah yang sama nanti.")
        return

    summary = summarize(results)
    (OUT / "ringkasan_ab.md").write_text(summary, encoding="utf-8")
    if {"v1", "v2"} <= results.keys() and args.rubrik:
        write_blind_rubric(results, args.rubrik)
    print("\n" + summary.split("## Per soal")[0])
    print(f"Tersimpan di {OUT}")


if __name__ == "__main__":
    main()
