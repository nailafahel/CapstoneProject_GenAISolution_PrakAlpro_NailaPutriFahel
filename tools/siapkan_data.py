"""Mengubah PDF modul menjadi Markdown per halaman sebagai basis pengetahuan RAG.

Masukan  data/sumber_pdf/
           "praktikum - M3 - seleksi nested if, switch.pdf"  -> modul praktikum, nomor = nomor M
           "materi - M4 - SELECTION 2 - Nested IF.pdf"        -> materi kuliah, nomor = M - 1
         (materi M1 dan M2 sama-sama membahas runtunan, sehingga nomor materi digeser satu)
Keluaran data/modul/praktikum-03.md, data/modul/materi-03.md, dan seterusnya.

Teks diambil dengan pdftotext. Contoh program yang berupa gambar dibaca dengan
Tesseract OCR lalu ditandai sebagai hasil OCR.

Kebutuhan tambahan: poppler-utils (pdftotext, pdfimages), tesseract-ocr, dan pillow.
Jalankan dari folder proyek: python tools/siapkan_data.py
"""
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "sumber_pdf"
OUT = ROOT / "data" / "modul"

TOPIK = {
    1: "Runtunan (Sequence)", 2: "Seleksi If dan If-Else", 3: "Seleksi Nested If dan Switch",
    4: "Pengulangan While dan Do-While", 5: "Pengulangan For dan Nested For", 6: "Rekursif",
    7: "Array 1 Dimensi", 8: "Array 2 Dimensi", 9: "Fungsi", 10: "String", 11: "Pengurutan (Sorting)",
    12: "Pointer", 13: "File",
}
FOOTER = re.compile(r"^\s*(Algoritma dan Pemrograman\s*(Hal\s*:?\s*\d+)?|Hal\s*:\s*\d+)\s*$", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
MIN_IMAGE_AREA = 6000
OCR_NOTE = "[Teks dari gambar di halaman ini, hasil OCR, bisa ada salah baca]"


def run(cmd: list[str]) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout


def page_texts(pdf: Path) -> list[str]:
    cleaned = []
    for page in run(["pdftotext", str(pdf), "-"]).split("\f"):
        lines = [ln.rstrip() for ln in page.splitlines() if not FOOTER.match(ln)]
        text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
        cleaned.append(EMAIL.sub("[email disamarkan]", text))
    return cleaned


def clean_ocr(text: str) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    numbered = sum(bool(re.match(r"^\d{1,3}\s", ln)) for ln in lines)
    if lines and numbered / len(lines) >= 0.5:
        # tangkapan layar editor: buang nomor baris di awal
        lines = [re.sub(r"^\d{1,3}\s+", "", ln) for ln in lines]
    keep = []
    for ln in lines:
        if re.search(r"[A-Z]{12,}", ln.replace(" ", "")) and not re.search(r"[;{}<>=()\"]", ln):
            continue  # derau dari bingkai jendela konsol
        alnum = sum(c.isalnum() for c in ln)
        if alnum < 2 or alnum / max(len(ln), 1) < 0.35:
            continue
        keep.append(ln)
    out = "\n".join(keep)
    return out if sum(c.isalnum() for c in out) >= 20 else ""


def page_images_ocr(pdf: Path) -> dict[int, list[str]]:
    result: dict[int, list[str]] = {}
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-png", "-p", str(pdf), f"{tmp}/img"], capture_output=True)
        for img in sorted(Path(tmp).glob("img-*.png")):
            page = int(img.stem.split("-")[1])
            im = Image.open(img).convert("L")
            w, h = im.size
            if w * h < MIN_IMAGE_AREA:
                continue
            scale = 3 if max(w, h) < 900 else 2 if max(w, h) < 1600 else 1
            path = Path(tmp) / "ocr.png"
            im.resize((w * scale, h * scale), Image.LANCZOS).save(path)
            text = clean_ocr(run(["tesseract", str(path), "-", "-l", "eng+ind", "--psm", "6"]))
            if text:
                result.setdefault(page, []).append(EMAIL.sub("[email disamarkan]", text))
    return result


def convert(pdf: Path) -> Path:
    jenis = "praktikum" if pdf.name.lower().startswith("praktikum") else "materi"
    m = int(re.search(r"M(\d+)", pdf.name).group(1))
    pengantar = jenis == "materi" and m == 1
    nomor = m if jenis == "praktikum" else max(1, m - 1)
    judul = "Pengantar Algoritma" if pengantar else TOPIK[nomor]
    label = "Modul Praktikum" if jenis == "praktikum" else "Materi Kuliah"
    stem = f"{jenis}-{nomor:02d}" + ("-pengantar" if pengantar else "")

    texts, ocr = page_texts(pdf), page_images_ocr(pdf)
    parts = [f"# {label} {nomor:02d}: {judul}", f"<!-- sumber: {pdf.name} -->", ""]
    for i, text in enumerate(texts, 1):
        imgs = ocr.get(i, [])
        if not text and not imgs:
            continue
        parts.append(f"## Halaman {i}")
        if text:
            parts.append(text)
        parts += [f"\n{OCR_NOTE}\n```\n{t}\n```" for t in imgs]
        parts.append("")
    out = OUT / f"{stem}.md"
    out.write_text("\n".join(parts), encoding="utf-8")
    return out


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(SRC.glob("*.pdf")):
        out = convert(pdf)
        print(f"{pdf.name:<55} -> {out.name} ({len(out.read_text(encoding='utf-8')):,} karakter)")
