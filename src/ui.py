"""Potongan HTML untuk tampilan Streamlit. Gaya visualnya ada di assets/style.css."""
import html

import config

CSS_PATH = config.ROOT / "assets" / "style.css"

KATEGORI = {"konsep": ("Konsep", "lilac"), "error": ("Error", "pink"),
            "teknis": ("Teknis", "lime"), "minta_solusi": ("Minta jawaban", "sun")}

LOGO = """<svg viewBox="0 0 32 32" width="30" height="30"><rect x="2" y="6" width="17" height="20" rx="8"
fill="#F49AC1"/><rect x="13" y="6" width="17" height="20" rx="8" fill="#B8F28B" fill-opacity=".9"/>
<rect x="13" y="6" width="6" height="20" fill="#0B0B0F" fill-opacity=".35"/></svg>"""

_STAR = ("50,2 59.3,15.2 74,8.4 75.5,24.5 91.6,26 84.8,40.7 98,50 84.8,59.3 91.6,74 75.5,75.5 74,91.6 "
         "59.3,84.8 50,98 40.7,84.8 26,91.6 24.5,75.5 8.4,74 15.2,59.3 2,50 15.2,40.7 8.4,26 24.5,24.5 "
         "26,8.4 40.7,15.2")
_SPARKLE = "M12 0C13 8 16 11 24 12C16 13 13 16 12 24C11 16 8 13 0 12C8 11 11 8 12 0Z"


def css() -> str:
    return f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>"


def _sparkle(size: int, color: str) -> str:
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24"><path d="{_SPARKLE}" fill="{color}"/></svg>'


def _dot(size: int, color: str) -> str:
    return f'<svg width="{size}" height="{size}"><circle cx="{size / 2}" cy="{size / 2}" r="{size / 2}" fill="{color}"/></svg>'


def _decorations() -> str:
    asterisk = ('<svg width="40" height="40" viewBox="0 0 40 40" stroke="#F49AC1" stroke-width="5" stroke-linecap="round">'
                '<line x1="20" y1="3" x2="20" y2="37"/><line x1="5" y1="11.5" x2="35" y2="28.5"/>'
                '<line x1="5" y1="28.5" x2="35" y2="11.5"/></svg>')
    star = f'<svg width="74" height="74" viewBox="0 0 100 100"><polygon points="{_STAR}" fill="#F3EE9A"/></svg>'
    scribble = ('<svg width="150" height="90" viewBox="0 0 150 90" fill="none" stroke="rgba(255,255,255,.28)" '
                'stroke-width="1.4"><path d="M2 70 C40 30 70 20 148 6"/><path d="M8 84 C50 48 90 34 140 22"/>'
                '<path d="M20 88 C60 64 96 52 132 44"/></svg>')
    items = [("d1", _sparkle(26, "#B8F28B")), ("d2", star), ("d3", asterisk), ("d4", _sparkle(16, "#B8F28B")),
             ("d5", _dot(16, "#F49AC1")), ("d6", scribble), ("d7", _dot(7, "#F49AC1")), ("d8", _sparkle(12, "#C9B6FF"))]
    return "".join(f'<div class="deco {cls}">{svg}</div>' for cls, svg in items)


def brand() -> str:
    return f'<div class="brand">{LOGO}<span>{config.BOT_NAME}</span></div>'


def nav(online: bool, model: str, dev: bool) -> str:
    if dev:
        status = f"Terhubung · {html.escape(model)}" if online else "Mode offline · isi API key"
    else:
        status = "Online" if online else "Offline"
    return f"""
<div class="nav">
  {brand()}
  <div class="links"><span>Modul</span><span>Cara kerja</span><span>Keamanan</span><span>Evaluasi</span></div>
  <div class="status {'' if online else 'off'}"><i></i>{status}</div>
</div>"""


def hero() -> str:
    return f"""
<div class="hero">
  {_decorations()}
  <div class="seg"><span class="on">Praktikum</span><span>Algoritma dan Pemrograman</span></div>
  <h1>Bangun <span class="p">Logika</span><br><span class="l">Pemrograman</span> Dasar</h1>
  <p class="sub">Tanya konsep, flowchart, pseudocode, atau error C++. Dijawab dari modul praktikum dan
  materi kuliah, lengkap dengan sumbernya.</p>
</div>"""


TOPIK_MODUL = ["Runtunan", "If dan If-Else", "Nested If, Switch", "While, Do-While", "For, Nested For",
               "Rekursif", "Array 1 Dimensi", "Array 2 Dimensi", "Fungsi", "String", "Sorting", "Pointer", "File"]
TIPS = [
    'Sebut nomor modulnya, misalnya "Prak 6", supaya dicari di modul yang tepat.',
    "Tempel pesan error-nya utuh, jangan hanya ditulis error.",
    "Untuk soal praktikum, kamu dapat petunjuk bertahap, bukan program jadi.",
]


def summary_cards() -> str:
    tips = "".join(f'<div class="tip"><b>{i}</b><span>{html.escape(t)}</span></div>' for i, t in enumerate(TIPS, 1))
    topik = "".join(f"<span><i>{i:02d}</i>{t}</span>" for i, t in enumerate(TOPIK_MODUL, 1))
    return f"""
<div class="grid">
  <div class="card">
    <h4>Tips bertanya</h4><small>Supaya jawabannya lebih tepat.</small>
    <div class="tips">{tips}</div>
  </div>
  <div class="card hero-card">
    <h4>Topik yang bisa ditanya</h4><small>Sesuai urutan modul praktikum.</small>
    <div class="topik">{topik}</div>
  </div>
  <div class="card">
    <h4>Isi pengetahuan</h4><small>Dijawab oleh AI dari dokumen resmi mata kuliah, bukan dari internet.</small>
    <div class="dots">
      <div class="dot"><b style="background:#B8F28B">13</b>Praktikum</div>
      <div class="dot"><b style="background:#F49AC1">14</b>Materi</div>
      <div class="dot"><b style="background:#F3EE9A">C++</b>MinGW</div>
      <div class="dot"><b style="background:#C9B6FF">4</b>Lapis aman</div>
    </div>
  </div>
</div>
<div class="label">Coba tanyakan</div>"""


def pills(meta: dict) -> str:
    label, color = KATEGORI.get(meta["kategori"], (meta["kategori"], "grey"))
    items = [(color, label)]
    flags = meta["flags"]
    if any(f.startswith("L1:") for f in flags):
        items.append(("pink", "Diblokir · terdeteksi injeksi"))
    if any("kebocoran" in f or "penyerang" in f for f in flags):
        items.append(("pink", "Keluaran ditahan"))
    if any("kode_terlalu_panjang" in f for f in flags):
        items.append(("sun", "Kode panjang disembunyikan"))
    if any(f.startswith("fallback") for f in flags):
        items.append(("grey", "Tidak ada di modul"))
    if meta["pii"]:
        items.append(("lime", "Data pribadi disamarkan"))
    if meta["called_llm"]:
        tok = meta["prompt_tokens"] + meta["completion_tokens"]
        items.append(("grey", "dari cache" if meta["cached"] else f"{tok:,} token · {meta['latency']} dtk"))
    items.append(("grey", f"prompt {meta['prompt_version']}"))
    return '<div class="pills">' + "".join(f'<span class="pill {c}">{t}</span>' for c, t in items) + "</div>"


def footer() -> str:
    return ('<div class="foot">Jawaban AI bisa keliru, cocokkan lagi dengan modul. '
            'Jangan menuliskan NIM, nomor HP, atau data pribadi lain.<br>'
            f'{config.BOT_NAME} · Capstone Project Prompt Engineering for Generative AI</div>')
