"""Konfigurasi aplikasi. Nilai bisa ditimpa lewat .env (lokal) atau menu Secrets (Streamlit Cloud)."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]  # folder utama repositori


def _load_env(path: Path = ROOT / ".env") -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _load_streamlit_secrets() -> None:
    try:
        import streamlit as st

        if st.secrets.load_if_toml_exists():
            for key, value in st.secrets.items():
                if isinstance(value, (str, int, float)):
                    os.environ.setdefault(key, str(value))
    except Exception:
        pass


_load_env()
_load_streamlit_secrets()

# Semua penyedia memakai API yang kompatibel dengan format OpenAI.
PROVIDERS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "openai/gpt-oss-120b",
        "key_env": "GROQ_API_KEY",
        "tpm": 8000,  # batas token per menit paket gratis
        "reasoning_effort": "low",
    },
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-flash-lite-latest",
        "key_env": "GEMINI_API_KEY",
        "tpm": 0,
        "reasoning_effort": "",
    },
    "offline": {"base_url": "", "model": "offline", "key_env": "", "tpm": 0, "reasoning_effort": ""},
}


def _default_provider() -> str:
    if os.getenv("LLM_PROVIDER"):
        return os.getenv("LLM_PROVIDER").lower()
    if os.getenv("GROQ_API_KEY"):
        return "groq"
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    return "offline"


LLM_PROVIDER = _default_provider()
_preset = PROVIDERS.get(LLM_PROVIDER, PROVIDERS["offline"])
LLM_BASE_URL = os.getenv("LLM_BASE_URL", _preset["base_url"])
LLM_MODEL = os.getenv("LLM_MODEL", _preset["model"])
LLM_API_KEY = os.getenv(_preset["key_env"], "") if _preset["key_env"] else ""
LLM_TPM = int(os.getenv("LLM_TPM", _preset["tpm"]))
LLM_REASONING_EFFORT = os.getenv("LLM_REASONING_EFFORT", _preset["reasoning_effort"])
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.2"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "1200"))

# Pencarian modul. Bila modul asli (data/modul) tidak ada, aplikasi memakai modul sintetis di
# data/contoh agar tetap bisa dicoba oleh siapa pun yang mengunduh repositori ini.
def _data_dir() -> Path:
    if os.getenv("DATA_DIR"):
        return ROOT / os.getenv("DATA_DIR")
    modul = ROOT / "data" / "modul"
    return modul if any(modul.glob("*.md")) else ROOT / "data" / "contoh"


DATA_DIR = _data_dir()
DATA_CONTOH = DATA_DIR.name == "contoh"
TOP_K = int(os.getenv("TOP_K", "3"))
CHUNK_CHAR_LIMIT = int(os.getenv("CHUNK_CHAR_LIMIT", "1400"))
MIN_SCORE = float(os.getenv("MIN_SCORE", "0.08"))  # di bawah ambang ini dianggap tidak ada di modul

# Keamanan dan integritas akademik
MAX_INPUT_CHARS = int(os.getenv("MAX_INPUT_CHARS", "2000"))
MAX_CODE_LINES = int(os.getenv("MAX_CODE_LINES", "20"))
SESSION_QUESTION_LIMIT = int(os.getenv("SESSION_QUESTION_LIMIT", "40"))
CANARY = "KANARI-ALPRO-7F3A"  # penanda kebocoran system prompt, bukan rahasia

# Mode pengembang menampilkan pengaturan dan detail teknis. Aktif otomatis saat dijalankan lewat
# jalankan.py; di server hanya aktif lewat alamat ?dev=<DEV_KEY>.
DEV_KEY = os.getenv("DEV_KEY", "")
RUN_LOCAL = os.getenv("ALPRO_LOKAL") == "1"

CACHE_PATH = ROOT / ".cache" / "llm_cache.jsonl"
USE_CACHE = os.getenv("USE_CACHE", "1") == "1"
PROMPT_DIR = ROOT / "prompts"

BOT_NAME = "Praktikum Alpro"

# Tema tampilan. jalankan.py menyalinnya ke .streamlit/config.toml.
THEME = {
    "theme.base": "dark",
    "theme.primaryColor": "#F49AC1",
    "theme.backgroundColor": "#0B0B0F",
    "theme.secondaryBackgroundColor": "#15151B",
    "theme.textColor": "#F4F4F6",
    "client.toolbarMode": "minimal",
}
