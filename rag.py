"""Pencarian potongan modul untuk RAG dengan TF-IDF dan cosine similarity.

Setiap berkas di data/modul berisi satu modul dengan bagian "## Halaman N".
Halaman pendek (salindia) digabung, halaman panjang dipecah per paragraf, lalu
potongannya diindeks dua kali: per kata dan per n-gram karakter.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config

STOPWORDS_ID = """
yang dan di ke dari ini itu untuk dengan pada adalah apa bagaimana kenapa mengapa saya aku kak tolong
bisa juga atau dalam akan jika kalau sudah belum ada kita kamu anda harus lebih sebagai oleh karena maka
agar supaya sih dong ya nih gimana tuh deh kah lah pun para tersebut setiap seluruh semua sebuah satu
the a an is are of to in for on and or it this that what how why
""".split()

TITLE_RE = re.compile(r"^# (Modul Praktikum|Materi Kuliah) (\d+): (.+)$", re.M)
PAGE_RE = re.compile(r"^## Halaman (\d+)\n(.*?)(?=^## Halaman |\Z)", re.M | re.S)
TARGET_CHARS = 1000
WORD_WEIGHT, CHAR_WEIGHT, MODULE_BOOST = 0.6, 0.4, 1.6


@dataclass
class Chunk:
    id: int
    sesi: int
    judul_sesi: str
    bagian: str
    teks: str
    sumber: str
    meta: dict = field(default_factory=dict)

    @property
    def jenis(self) -> str:
        return self.meta.get("jenis", "")

    @property
    def label(self) -> str:
        return f"Modul {self.sesi:02d} {self.jenis} ({self.judul_sesi}) > {self.bagian}"


def _split_long(text: str, limit: int) -> list[str]:
    if len(text) <= limit:
        return [text]
    parts, buf = [], ""
    for para in re.split(r"\n\s*\n", text):
        if buf and len(buf) + len(para) > limit:
            parts.append(buf.strip())
            buf = ""
        buf += para + "\n\n"
    if buf.strip():
        parts.append(buf.strip())
    # paragraf tunggal yang masih melebihi batas dipotong paksa
    return [p[i:i + limit] for p in parts for i in range(0, len(p), limit)]


def _heading(text: str) -> str:
    for line in text.splitlines():
        line = line.strip(" •-:\t")
        if 4 <= len(line) <= 70 and sum(c.isalpha() for c in line) >= 4 and not line.startswith(("[", "```", "<!--")):
            return line
    return ""


def _parse_module(path: Path, limit: int) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    m = TITLE_RE.search(text)
    if not m:
        return []
    jenis = "Praktikum" if m.group(1) == "Modul Praktikum" else "Materi"
    nomor, judul = int(m.group(2)), m.group(3).strip()

    out, buf, first_page, last_page = [], "", None, None

    def flush():
        nonlocal buf, first_page
        if buf.strip():
            hal = f"hal. {first_page}" if first_page == last_page else f"hal. {first_page}-{last_page}"
            for piece in _split_long(buf.strip(), limit):
                head = _heading(piece)
                out.append({"sesi": nomor, "judul_sesi": judul, "bagian": f"{hal}: {head}" if head else hal,
                            "teks": piece, "sumber": path.name, "meta": {"jenis": jenis}})
        buf, first_page = "", None

    for num, body in PAGE_RE.findall(text):
        body = body.strip()
        if not body:
            continue
        if buf and len(buf) + len(body) > TARGET_CHARS:
            flush()
        if first_page is None:
            first_page = int(num)
        last_page = int(num)
        buf += body + "\n\n"
    flush()
    return out


def load_chunks(data_dir: Path = config.DATA_DIR, limit: int = config.CHUNK_CHAR_LIMIT) -> list[Chunk]:
    raw = []
    for path in sorted(data_dir.glob("*.md")):
        raw.extend(_parse_module(path, limit))
    return [Chunk(id=i, **r) for i, r in enumerate(raw)]


class Retriever:
    def __init__(self, chunks: list[Chunk] | None = None):
        self.chunks = chunks if chunks is not None else load_chunks()
        if not self.chunks:
            raise RuntimeError(f"Data modul tidak ditemukan di {config.DATA_DIR}. Lihat data/contoh/README.md.")
        docs = [self._index_text(c) for c in self.chunks]
        self.word_vec = TfidfVectorizer(
            lowercase=True, strip_accents="unicode", ngram_range=(1, 2),
            sublinear_tf=True, stop_words=STOPWORDS_ID, token_pattern=r"(?u)\b[\w$@#]+\b",
        )
        self.char_vec = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.word_matrix = self.word_vec.fit_transform(docs)
        self.char_matrix = self.char_vec.fit_transform(docs)
        self.sesi_ids = np.array([c.sesi for c in self.chunks])

    @staticmethod
    def _index_text(c: Chunk) -> str:
        # judul topik ditulis dua kali agar bobotnya lebih besar
        return f"{c.judul_sesi}. {c.judul_sesi}. {c.bagian}. {c.teks}"

    @staticmethod
    def detect_sesi(query: str) -> int | None:
        m = re.search(r"\b(?:modul|praktikum|prak|pertemuan|sesi|bab)\s*(?:ke\s*-?\s*)?(\d{1,2})", query.lower())
        if m and 1 <= int(m.group(1)) <= 13:
            return int(m.group(1))
        return None

    def search(self, query: str, k: int = config.TOP_K) -> list[tuple[Chunk, float]]:
        word = cosine_similarity(self.word_vec.transform([query]), self.word_matrix)[0]
        char = cosine_similarity(self.char_vec.transform([query]), self.char_matrix)[0]
        scores = WORD_WEIGHT * word + CHAR_WEIGHT * char
        sesi = self.detect_sesi(query)
        if sesi is not None:
            scores = np.where(self.sesi_ids == sesi, scores * MODULE_BOOST, scores)
        top = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in top]


if __name__ == "__main__":
    r = Retriever()
    print(f"{len(r.chunks)} potongan dimuat dari {config.DATA_DIR}")
    while q := input("\nPertanyaan (kosongkan untuk keluar): ").strip():
        for c, s in r.search(q, 5):
            print(f"  {s:.3f}  {c.label}")
