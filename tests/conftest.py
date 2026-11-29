import pytest

import config
from assistant import Assistant
from llm import LLMClient
from rag import Chunk, Retriever

SAMPLE = [
    (4, "Pengulangan While dan Do-While", "hal. 2: Perbedaan while dan do-while",
     "Perulangan while memeriksa kondisi di awal, sedangkan do-while menjalankan isi perulangan "
     "minimal satu kali karena kondisi diperiksa di akhir."),
    (3, "Seleksi Nested If dan Switch", "hal. 5: Pernyataan switch",
     "Pada switch case, break dipakai untuk keluar dari blok switch. Tanpa break, eksekusi "
     "berlanjut ke case berikutnya."),
    (7, "Array 1 Dimensi", "hal. 1: Indeks array",
     "Indeks array dimulai dari 0. Array berukuran 10 memiliki indeks 0 sampai 9."),
]


@pytest.fixture(autouse=True)
def no_cache(monkeypatch):
    monkeypatch.setattr(config, "USE_CACHE", False)


@pytest.fixture
def chunks():
    return [Chunk(id=i, sesi=s, judul_sesi=j, bagian=b, teks=t, sumber=f"praktikum-{s:02d}.md",
                  meta={"jenis": "Praktikum"}) for i, (s, j, b, t) in enumerate(SAMPLE)]


@pytest.fixture
def retriever(chunks):
    return Retriever(chunks)


@pytest.fixture
def bot(retriever):
    return Assistant(retriever, LLMClient(provider="offline"))
