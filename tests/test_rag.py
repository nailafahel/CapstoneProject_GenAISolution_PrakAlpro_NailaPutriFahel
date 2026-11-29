import pytest

import config
from rag import TITLE_RE, Retriever, load_chunks


def test_deteksi_nomor_modul():
    assert Retriever.detect_sesi("soal prak 6 nomor 2") == 6
    assert Retriever.detect_sesi("materi modul ke-11") == 11
    assert Retriever.detect_sesi("modul 20") is None
    assert Retriever.detect_sesi("apa itu array?") is None


def test_pencarian_mengembalikan_modul_yang_relevan(retriever):
    chunk, score = retriever.search("bedanya while dan do while apa?", k=1)[0]
    assert chunk.sesi == 4
    assert score > config.MIN_SCORE


def test_bobot_modul_yang_disebut(retriever):
    tanpa = dict((c.sesi, s) for c, s in retriever.search("indeks", k=3))
    dengan = dict((c.sesi, s) for c, s in retriever.search("indeks modul 7", k=3))
    assert dengan[7] >= tanpa[7]


def test_parse_berkas_modul(tmp_path):
    (tmp_path / "praktikum-02.md").write_text(
        "# Modul Praktikum 02: Seleksi If dan If-Else\n\n## Halaman 1\nPernyataan if memilih aksi.\n\n"
        "## Halaman 2\nIf-else menyediakan dua cabang.\n", encoding="utf-8")
    chunks = load_chunks(tmp_path)
    assert len(chunks) == 1
    assert chunks[0].sesi == 2
    assert chunks[0].bagian.startswith("hal. 1-2")
    assert chunks[0].label.startswith("Modul 02 Praktikum (Seleksi If dan If-Else)")


@pytest.mark.skipif(not any(config.DATA_DIR.glob("*.md")), reason="data modul tidak disertakan")
def test_format_judul_data_modul():
    for path in config.DATA_DIR.glob("*.md"):
        assert TITLE_RE.search(path.read_text(encoding="utf-8")), path.name
