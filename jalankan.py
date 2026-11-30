"""Menjalankan aplikasi secara lokal dengan tema dari config.THEME.

Pakai: python jalankan.py   (opsi Streamlit lain tetap bisa ditambahkan, misalnya --server.port 8502)

Skrip ini juga memperbarui .streamlit/config.toml dari config.THEME. Berkas itu
dibaca Streamlit Community Cloud, jadi warna cukup diubah di config.py.
"""
import os
import sys
from pathlib import Path

from streamlit.web import cli as stcli

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

# Harus diisi sebelum config diimpor. Streamlit menjalankan app.py di proses yang sama dan memakai
# modul config yang sudah dimuat di sini, sehingga RUN_LOCAL dibaca satu kali saja.
os.environ.setdefault("ALPRO_LOKAL", "1")

import config  # noqa: E402


def tulis_config_toml() -> None:
    sections: dict[str, list[str]] = {}
    for key, value in config.THEME.items():
        section, name = key.split(".", 1)
        sections.setdefault(section, []).append(f'{name} = "{value}"')
    body = "# Dibuat oleh jalankan.py dari config.THEME. Ubah warnanya di config.py.\n"
    body += "\n".join(f"\n[{sec}]\n" + "\n".join(lines) for sec, lines in sections.items()) + "\n"
    folder = ROOT / ".streamlit"
    folder.mkdir(exist_ok=True)
    (folder / "config.toml").write_text(body, encoding="utf-8")


if __name__ == "__main__":
    tulis_config_toml()
    theme_args = [f"--{key}={value}" for key, value in config.THEME.items()]
    sys.argv = ["streamlit", "run", str(ROOT / "src" / "app.py"), *theme_args, *sys.argv[1:]]
    sys.exit(stcli.main())
