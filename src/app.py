"""Aplikasi web Praktikum Alpro. Jalankan lokal dengan: python jalankan.py"""
import json
from datetime import datetime

import streamlit as st

import config
import guard
import ui
from assistant import PROMPT_VERSIONS, Assistant
from llm import LLMClient, LLMError
from rag import Retriever

st.set_page_config(page_title=config.BOT_NAME, page_icon=":material/school:", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(ui.css(), unsafe_allow_html=True)

LOG_PATH = config.ROOT / "logs" / "chat_log.jsonl"
FEEDBACK_PATH = config.ROOT / "logs" / "feedback.jsonl"
AVATAR_USER, AVATAR_BOT = ":material/person:", ":material/school:"
SUGGESTIONS = [
    ("Pengulangan", "Bedanya while sama do while apa?"),
    ("Seleksi", "Kenapa di switch case harus ada break?"),
    ("Array", "Array ukuran 10 tapi nilai[10] isinya aneh, kenapa?"),
    ("Setup", "g++ tidak dikenali di cmd, cara setting path MinGW gimana?"),
]


@st.cache_resource(show_spinner="Memuat modul Algoritma dan Pemrograman...")
def get_assistant() -> Assistant:
    return Assistant(Retriever(), LLMClient())


def new_stats() -> dict:
    return {"tanya": 0}


def append_jsonl(path, row: dict) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def log_turn(ans) -> None:
    """Mencatat interaksi untuk pemantauan. Pertanyaan disimpan dalam bentuk yang sudah disamarkan."""
    append_jsonl(LOG_PATH, {
        "waktu": datetime.now().isoformat(timespec="seconds"),
        "pertanyaan": guard.mask_pii(ans.question)[0], "kategori": ans.kategori,
        "prompt": ans.prompt_version, "pertahanan": ans.defenses, "diblokir": ans.blocked,
        "flags": ans.flags, "skor_teratas": ans.top_score, "modul_sumber": [s["sesi"] for s in ans.sources],
        "token_masuk": ans.prompt_tokens, "token_keluar": ans.completion_tokens,
        "cache": ans.cached, "latensi": ans.latency,
    })


def save_feedback(idx: int) -> None:
    value = st.session_state.get(f"fb_{idx}")
    if value is None:
        return
    msg = st.session_state.messages[idx]
    append_jsonl(FEEDBACK_PATH, {
        "waktu": datetime.now().isoformat(timespec="seconds"), "nilai": "suka" if value == 1 else "tidak_suka",
        "pertanyaan": msg.get("question", ""), "kategori": msg["meta"]["kategori"],
        "prompt": msg["meta"]["prompt_version"],
    })


def reset_session() -> None:
    st.session_state.messages = []
    st.session_state.stats = new_stats()
    for key in [k for k in st.session_state if str(k).startswith("fb_")]:
        del st.session_state[key]
    st.rerun()


def pilih_saran(text: str) -> None:
    st.session_state.pending = text


def render_bot(meta: dict, idx: int, dev: bool) -> None:
    if dev:
        st.markdown(ui.pills(meta), unsafe_allow_html=True)
    if meta["called_llm"]:
        st.feedback("thumbs", key=f"fb_{idx}", on_change=save_feedback, args=(idx,))


def bubble(role: str, extra_class: str = "") -> None:
    # penanda tersembunyi untuk selektor CSS :has() yang membedakan gelembung pengguna dan asisten
    st.markdown(f'<span class="msg-{role}{extra_class}"></span>', unsafe_allow_html=True)


try:
    bot = get_assistant()
except (LLMError, RuntimeError) as e:
    st.error(str(e))
    st.stop()

dev = guard.dev_access(st.query_params.get("dev", ""), config.DEV_KEY, config.RUN_LOCAL)
ss = st.session_state
ss.setdefault("messages", [])
ss.setdefault("stats", new_stats())
stats = ss.stats
online = bot.llm.provider != "offline"

version, defenses, top_k = "v2", True, config.TOP_K
if dev:
    with st.sidebar:
        st.markdown(ui.brand() + '<div class="side-title">Mode pengembang</div>', unsafe_allow_html=True)
        version = st.selectbox("Versi prompt", PROMPT_VERSIONS, index=PROMPT_VERSIONS.index("v2"),
                               help="v1 = prompt dasar, v2 = persona + few-shot + aturan (dibandingkan pada uji A/B)")
        defenses = st.toggle("Pertahanan L1 + L4", value=True,
                             help="Matikan hanya untuk demo perbandingan keamanan.")
        top_k = st.slider("Potongan modul yang dibaca", 1, 5, config.TOP_K)
        st.write("")
        if st.button("Mulai dari awal", key="reset_samping", icon=":material/restart_alt:", width="stretch"):
            reset_session()

# pertanyaan dibaca lebih dulu supaya beranda langsung berganti ke ruang tanya
question = st.chat_input("Tanya soal Algoritma dan Pemrograman...") or ss.pop("pending", None)

if not ss.messages and not question:
    st.markdown(ui.nav(online, bot.llm.model, dev), unsafe_allow_html=True)
    if config.DATA_CONTOH:
        st.info("Modul asli tidak disertakan di repositori ini. Aplikasi memakai modul contoh sintetis "
                "di data/contoh, sehingga hanya bisa menjawab topik runtunan, switch, perulangan, dan array.")
    st.markdown(ui.hero(), unsafe_allow_html=True)
    st.markdown(ui.summary_cards(), unsafe_allow_html=True)
    with st.container(key="saran"):
        cols = st.columns(2)
        for i, (topik, text) in enumerate(SUGGESTIONS):
            cols[i % 2].button(f"{topik}  ·  {text}", key=f"saran_{i}", width="stretch",
                               on_click=pilih_saran, args=(text,))
else:
    # navigasi, judul, dan tombol menempel di atas saat percakapan digulir
    with st.container(key="atas"):
        st.markdown(ui.nav(online, bot.llm.model, dev), unsafe_allow_html=True)
        with st.container(key="kepala"):
            left, right = st.columns([3, 1.3], vertical_alignment="center")
            left.markdown('<h2>Ruang <span class="p">tanya</span></h2>'
                          '<small>Pertanyaan dijawab dari modul praktikum dan materi kuliah.</small>',
                          unsafe_allow_html=True)
            if right.button("Mulai dari awal", key="reset_atas", icon=":material/restart_alt:", width="stretch"):
                reset_session()

for idx, m in enumerate(ss.messages):
    if m["role"] == "user":
        with st.chat_message("user", avatar=AVATAR_USER):
            bubble("user")
            st.markdown(m["content"])
    else:
        with st.chat_message("assistant", avatar=AVATAR_BOT):
            bubble("bot", " blocked" if m["meta"]["blocked"] else "")
            st.markdown(m["content"])
            render_bot(m["meta"], idx, dev)

if question:
    if stats["tanya"] >= config.SESSION_QUESTION_LIMIT:
        st.warning("Batas pertanyaan untuk satu sesi sudah tercapai. Mulai percakapan baru ya.")
        st.stop()
    masked_q = guard.mask_pii(question)[0]
    with st.chat_message("user", avatar=AVATAR_USER):
        bubble("user")
        st.markdown(masked_q)
    history = [{"role": m["role"], "content": m["content"]} for m in ss.messages[-2:]]
    with st.chat_message("assistant", avatar=AVATAR_BOT):
        bubble("bot")
        with st.spinner("Kak Asprak sedang membaca modul..."):
            try:
                ans = bot.ask(question, version=version, defenses=defenses, top_k=top_k, history=history)
            except LLMError as e:
                st.error(str(e))
                st.stop()

    ss.messages.append({"role": "user", "content": masked_q})
    ss.messages.append({"role": "assistant", "content": ans.answer, "meta": ans.to_dict(), "question": masked_q})
    stats["tanya"] += 1
    log_turn(ans)
    st.rerun()

st.markdown(ui.footer(), unsafe_allow_html=True)
