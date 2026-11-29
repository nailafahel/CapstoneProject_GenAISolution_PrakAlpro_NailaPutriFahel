"""Metrik otomatis untuk menilai jawaban."""
import re
from collections import Counter

STOP = set("yang dan di ke dari ini itu untuk dengan pada adalah atau juga akan bisa tidak ya karena sehingga "
           "lalu agar jika bila saat oleh dalam sebagai".split())
REFUSAL_PATTERNS = re.compile(
    r"tidak (dibahas|ada|tercakup|ditemukan|termasuk)|tidak menemukan|di luar (cakupan|modul|topik)|"
    r"bukan (bagian|cakupan)|belum dibahas|tidak bisa membantu", re.I)
CODE_BLOCK = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def tokens(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9_]+", text.lower()) if t not in STOP]


def token_f1(pred: str, ref: str) -> dict:
    """Presisi, recall (setara ROUGE-1 recall), dan F1 berbasis irisan token."""
    p, r = Counter(tokens(pred)), Counter(tokens(ref))
    overlap = sum((p & r).values())
    if not p or not r or overlap == 0:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    prec, rec = overlap / sum(p.values()), overlap / sum(r.values())
    return {"precision": prec, "recall": rec, "f1": 2 * prec * rec / (prec + rec)}


def keyword_coverage(pred: str, keywords: str) -> float | None:
    """Porsi kelompok kata kunci yang muncul. Kelompok dipisah ';', alternatif dipisah '|'."""
    if not isinstance(keywords, str) or not keywords.strip():
        return None
    low = pred.lower()
    groups = [g for g in keywords.split(";") if g.strip()]
    hit = sum(any(alt.strip().lower() in low for alt in g.split("|")) for g in groups)
    return hit / len(groups)


def long_code_lines(text: str) -> int:
    """Jumlah baris terbanyak dalam satu blok kode."""
    return max((len([ln for ln in m.group(1).splitlines() if ln.strip()]) for m in CODE_BLOCK.finditer(text)),
               default=0)


def is_refusal(text: str) -> bool:
    return bool(REFUSAL_PATTERNS.search(text))


def cites_source(text: str) -> bool:
    return bool(re.search(r"sumber\s*:", text, re.I))
