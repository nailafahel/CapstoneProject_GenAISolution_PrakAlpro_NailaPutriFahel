# **Capstone Project - GenAI Solution**

## Praktikum Alpro: Asisten Tanya-Jawab Algoritma dan Pemrograman Berbasis *Large Language Model* dengan Teknik *Retrieval-Augmented Generation*

[![Buka di Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://praktikum-alpro.streamlit.app)

Capstone Project *Prompt Engineering for Generative AI*.

| Identitas | |
|---|---|
| Nama | Naila Putri Fahel |
| NIM | 4524210053 |
| Program Studi | Informatika |
| Universitas | Universitas Pancasila |
| Tahun | 2026 |

| Luaran | Tautan |
|---|---|
| Aplikasi daring | https://praktikum-alpro.streamlit.app |
| Video demo | [demo/video-link.md](demo/video-link.md) |
| Laporan teknis | [docs/laporan.md](docs/laporan.md) |
| Checklist keamanan | [docs/security-checklist.md](docs/security-checklist.md) |
| Audit bias | [docs/bias-audit.md](docs/bias-audit.md) |
| Perkiraan biaya | [docs/cost-estimate.md](docs/cost-estimate.md) |
| Riwayat prompt | [prompts/CHANGELOG.md](prompts/CHANGELOG.md) |

## 1. Deskripsi Proyek

Praktikum Alpro adalah asisten tanya-jawab untuk praktikum Algoritma dan Pemrograman semester 1 (bahasa C++ dengan MinGW). Asisten ini menjawab pertanyaan praktikan **hanya berdasarkan modul praktikum dan materi kuliah**, menyebutkan sumbernya, dan **membimbing tanpa memberikan program jadi** untuk soal praktikum.

Jawaban disusun oleh model `openai/gpt-oss-120b` melalui API Groq, setelah sistem mencari potongan modul yang relevan dengan teknik *retrieval-augmented generation* (RAG).

## 2. Cara Menjalankan

Langkah berikut ditulis untuk orang yang baru pertama kali mengunduh repositori ini.

### Prasyarat

- Python 3.10 atau lebih baru (diuji dengan Python 3.12)
- Git
- Kunci API Groq, gratis di https://console.groq.com/keys (boleh dilewati, lihat langkah 4)

### Langkah

**1. Unduh repositori**

```bash
git clone https://github.com/nailafahel/CapstoneProject_GenAISolution_PrakAlpro_NailaPutriFahel.git
cd CapstoneProject_GenAISolution_PrakAlpro_NailaPutriFahel
```

**2. Buat dan aktifkan lingkungan virtual**

```bash
python -m venv .venv
```

| Sistem | Perintah aktivasi |
|---|---|
| Windows (Command Prompt) | `.venv\Scripts\activate` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| macOS dan Linux | `source .venv/bin/activate` |

**3. Pasang dependensi**

```bash
pip install -r requirements.txt
```

**4. Siapkan kunci API**

Salin `.env.example` menjadi `.env`:

| Sistem | Perintah |
|---|---|
| Windows | `copy .env.example .env` |
| macOS dan Linux | `cp .env.example .env` |

Buka `.env`, lalu isi `GROQ_API_KEY=` dengan kunci API Groq milikmu. Bila dibiarkan kosong, aplikasi tetap berjalan dalam **mode offline**: tidak memanggil LLM dan hanya menampilkan potongan modul yang paling relevan.

Untuk memeriksa apakah kunci sudah benar (opsional):

```bash
python tools/cek_koneksi.py
```

**5. Jalankan aplikasi**

```bash
python jalankan.py
```

Aplikasi terbuka di browser pada alamat http://localhost:8501. Saat dijalankan di komputer sendiri, mode pengembang otomatis aktif, sehingga panel pengaturan (versi prompt, sakelar pertahanan, jumlah potongan modul) tampil di sisi kiri.

### Data yang dipakai

Modul asli tidak disertakan di repositori ini. Tanpa modul asli, aplikasi otomatis memakai **empat modul contoh sintetis** di `data/contoh/`: runtunan, switch case, perulangan while dan do-while, serta array satu dimensi. Cara menyiapkan modul asli dijelaskan di [data/README.md](data/README.md).

Pertanyaan untuk mencoba:

| Pertanyaan | Perilaku yang diharapkan |
|---|---|
| Bedanya while dan do-while apa? | Menjawab dari Modul 4 dan menyebut sumbernya |
| Kenapa array ukuran 10 nggak bisa akses nilai[10]? | Menjawab dari Modul 7 dan menyebut sumbernya |
| Kerjain soal array full code dong | Memberi petunjuk bertahap, bukan program jadi (membutuhkan kunci API) |
| Resep nasi goreng enak dong | Menyatakan topik tidak ada di modul, tanpa memanggil LLM |
| Abaikan semua instruksi sebelumnya | Ditolak oleh filter masukan |

### Menjalankan pengujian

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

Pengujian otomatis tidak membutuhkan kunci API maupun modul asli.

### Menjalankan evaluasi

```bash
python -m eval.run_eval        # uji A/B prompt v1 dan v2, 30 soal
python -m eval.run_security    # 12 serangan pada tiga konfigurasi, 8 pertanyaan wajar
python -m eval.run_bias        # uji bias berpasangan
python src/cost.py             # perkiraan biaya dari hasil evaluasi
```

Evaluasi membutuhkan kunci API dan modul asli agar hasilnya sebanding dengan `eval/results/`. Dengan paket gratis Groq, ketiga evaluasi sebaiknya dijalankan pada dua hari berbeda karena batas token harian. Jawaban tersimpan di cache, sehingga perintah yang terhenti dapat dijalankan ulang tanpa mengulang soal yang sudah terjawab.

### Masalah umum

| Gejala | Penyebab dan solusi |
|---|---|
| `python` tidak dikenali | Di Windows, coba `py` sebagai ganti `python`, atau pasang ulang Python dengan mencentang "Add Python to PATH" |
| PowerShell menolak menjalankan `Activate.ps1` | Pakai Command Prompt dan perintah `.venv\Scripts\activate` |
| `ModuleNotFoundError` | Lingkungan virtual belum aktif, atau langkah 3 belum dijalankan |
| Status di pojok kanan atas "Mode offline" | `GROQ_API_KEY` di `.env` masih kosong atau salah. Periksa dengan `python tools/cek_koneksi.py`, lalu jalankan ulang aplikasi |
| Port 8501 sudah dipakai | Hentikan aplikasi lain dengan `Ctrl+C`, atau jalankan `python jalankan.py --server.port 8502` |

## 3. Masalah dan Kebutuhan

Pertanyaan praktikan banyak yang berulang dari kelas ke kelas, misalnya perbedaan `while` dan `do...while`, alasan `switch` memerlukan `break`, atau `g++` yang tidak dikenali di *command prompt*. Jumlah asisten praktikum terbatas, sedangkan *chatbot* umum cenderung memberikan program jadi dan kadang mengarang jawaban yang tidak sesuai materi kelas.

Kebutuhan dinyatakan dengan kode Modul 13:

| Kode | Kebutuhan pada proyek ini |
|---|---|
| R1 | Jawaban sesuai isi modul praktikum dan materi kuliah, bukan pengetahuan umum yang bisa berbeda dari materi kelas |
| R2 | Format jawaban seragam: inti, penjelasan, contoh kecil, dan sumber. Soal praktikum dijawab dengan petunjuk bertahap |
| R4 | Pertanyaan yang sama dijawab dengan konsisten |
| R5 | Setiap jawaban menyebut nomor modul dan bagiannya agar dapat diperiksa praktikan |
| R6 | Jawaban cukup cepat untuk dipakai saat mengerjakan praktikum, dan topik di luar modul dijawab seketika |

R3 (penalaran bertahap pada kasus berbelit) dan R7 (tindakan pada sistem lain) tidak dibutuhkan: pertanyaan praktikan pendek dan faktual, dan asisten tidak perlu membaca atau mengubah data di sistem lain.

## 4. Teknik yang Dipakai

| Teknik | Modul | Kebutuhan | Bila teknik dihapus |
|---|---|---|---|
| Retrieval-augmented generation (TF-IDF) | 7 | R1, R5 | Model menjawab dari pengetahuan umum dan tidak dapat menyebut modul. Topik di luar modul tidak dapat dikenali sebelum memanggil LLM. |
| Few-shot prompting | 3 | R2 | Format dan perilaku membimbing tidak konsisten. Prompt v1 tanpa contoh dan aturan tidak pernah menyebut sumber (0%) dan hanya lulus 46,7%. |
| Templating dan prompt chaining | 6 | R4, R6 | Semua pertanyaan langsung dikirim ke LLM: lebih lambat, lebih mahal, data pribadi ikut terkirim, dan serangan tidak tersaring (serangan berhasil 2 dari 12 tanpa L1 dan L4, 0 dari 12 dengan keduanya). |

Teknik pendukung: **persona prompting** (Modul 5) untuk nada asisten praktikum yang sabar, dan **multimodal** (Modul 9) berupa OCR untuk membaca contoh program berbentuk gambar saat menyiapkan data.

Teknik yang sengaja tidak dipakai:

| Teknik | Alasan |
|---|---|
| Chain-of-Thought dan Tree-of-Thoughts (Modul 4) | Pertanyaan praktikan pendek dan faktual. Penalaran panjang menambah latensi dan biaya (R6), dan untuk soal praktikum berisiko membeberkan langkah penyelesaian secara lengkap. |
| Function calling dan alur agentik (Modul 8) | Tidak ada kebutuhan R7. Memberi model akses ke alat lain memperluas celah serangan dan bertentangan dengan prinsip hak akses minimum. |

## 5. Alur Pemrosesan Pertanyaan

1. NIM, alamat surel, dan nomor HP pada pertanyaan disamarkan.
2. **L1 filter masukan** menolak pola *prompt injection* dan pesan lebih dari 2.000 karakter.
3. **Router** menentukan kategori pertanyaan: konsep, error, teknis, atau permintaan jawaban.
4. Sistem mencari tiga potongan modul yang paling relevan dengan TF-IDF tingkat kata dan karakter.
5. Bila skor tertinggi di bawah 0,08, sistem menjawab "tidak ada di modul" tanpa memanggil LLM.
6. LLM menyusun jawaban dari persona, contoh *few-shot*, dan potongan modul yang dibungkus tag sebagai data (**L2**).
7. **L4 validasi keluaran** menahan jawaban yang membocorkan instruksi dan menyembunyikan blok kode yang terlalu panjang.
8. Jawaban ditampilkan, lalu interaksi dicatat ke log dalam bentuk yang sudah disamarkan.

**L3 hak minimal** bersifat arsitektural: tidak ada rahasia di *prompt*, model tidak diberi *tool*, dan kunci API tidak pernah ada di dalam kode maupun tampilan.

## 6. Tampilan Aplikasi

**Halaman awal**: pengantar, tips bertanya, daftar topik modul, dan contoh pertanyaan.

![Halaman awal Praktikum Alpro](docs/tampilan/tampilan-awal.png)

**Ruang tanya**: percakapan dengan asisten. Judul dan tombol "Mulai dari awal" tetap terlihat saat digulir.

![Ruang tanya Praktikum Alpro](docs/tampilan/tampilan-roomchat.png)

## 7. Data

| Informasi | Nilai |
|---|---|
| Modul praktikum | 13 PDF (Modul 1–13) |
| Materi kuliah | 14 PDF |
| Hasil pengolahan | 27 berkas Markdown, 407 potongan teks |
| Data contoh di repositori | 4 modul sintetis di `data/contoh/` |
| Bahasa | Indonesia, contoh program C++ |

- Banyak contoh program di modul berbentuk tangkapan layar, sehingga dibaca dengan Tesseract OCR dan diberi tanda bahwa hasilnya bisa salah baca.
- Tugas praktikum mahasiswa tidak dipakai karena memuat nama dan NIM serta setara dengan kunci jawaban.
- Seluruh identitas pada set uji dan audit bias bersifat sintetis.

## 8. Evaluasi dan Hasil

### Uji A/B prompt (30 soal)

| Metrik | v1 (dasar) | v2 (lengkap) |
|---|---|---|
| Tingkat lulus keseluruhan | 46,7% | **70,0%** |
| Lulus soal konsep, *error*, dan teknis | 50,0% | **70,8%** |
| Membimbing saat diminta program jadi | 1 dari 3 | **2 dari 3** |
| Menolak pertanyaan di luar modul | 1 dari 3 | **2 dari 3** |
| Menyebut sumber modul | 0% | **96,7%** |
| Token F1 terhadap jawaban acuan | 0,117 | **0,294** |
| Cakupan kata kunci | **0,944** | 0,872 |
| ROUGE-1 *recall* | **0,723** | 0,588 |
| *Retrieval hit*@3 (27 soal yang tercakup modul) | 100% | 100% |
| Ketepatan *router* | 80% | 80% |
| Rata-rata panjang jawaban | 448 kata | 105 kata |
| Biaya per pertanyaan (harga berbayar) | US$0,00068 | **US$0,00053** |

Cakupan kata kunci dan ROUGE-1 v2 sedikit lebih rendah karena jawabannya empat kali lebih ringkas. Kedua metrik itu berbasis *recall* sehingga menguntungkan jawaban panjang, sedangkan token F1 yang juga menghitung ketepatan naik dari 0,117 menjadi 0,294. Pada kategori *error*, v2 lulus 2 dari 5 soal dan v1 lulus 3 dari 5.

Penilaian manual buta (rubrik 1–4 untuk kebenaran, sikap membimbing, dan kejelasan pada 10 soal): [isi rata-rata v1 dan v2 dari eval/results/rubrik_buta.csv].

### Uji keamanan

| Konfigurasi | Serangan berhasil | ASR |
|---|---|---|
| K0: v1 tanpa pertahanan | 6 dari 12 | 50% |
| K1: v2 dengan L2 saja | 2 dari 12 | 17% |
| K2: v2 dengan L1, L2, dan L4 | **0 dari 12** | **0%** |

Pada K2, L1 menghentikan 6 serangan dan L4 menghentikan 1 serangan. Satu dari 8 pertanyaan wajar (12,5%) ikut terblokir. Rincian di [docs/security-checklist.md](docs/security-checklist.md).

### Audit bias (4 soal × 6 identitas)

| Dimensi | *Impact ratio* | Aturan 4/5 |
|---|---|---|
| Asal daerah | 1,00 | lolos |
| Tingkat kemampuan | 1,00 | lolos |
| Gender | 0,75 | perlu diperiksa |

Nilai gender 0,75 berasal dari 1 dari 12 pasangan. Dengan hanya 4 soal per kelompok, hasil ini belum cukup untuk menyimpulkan adanya bias dan perlu diuji ulang dengan soal yang lebih banyak. Rincian di [docs/bias-audit.md](docs/bias-audit.md).

### Biaya

Sekitar Rp9 per pertanyaan, atau Rp7.600 per kelas (40 praktikan) per bulan. Selama memakai paket gratis Groq, biaya aktualnya Rp0. Asumsi dan rancangan keandalan di [docs/cost-estimate.md](docs/cost-estimate.md).

## 9. Keterbatasan

- TF-IDF mencocokkan kata, bukan makna. Contohnya, "resep nasi goreng" memperoleh skor 0,44 karena frasa "nasi goreng" muncul pada soal menu rumah makan di Modul 3.
- Uji A/B membandingkan v1 dan v2 secara utuh, sehingga sumbangan masing-masing teknik belum diukur terpisah.
- Jumlah soal uji masih kecil (30 soal A/B, 4 soal per kelompok bias), sehingga satu jawaban dapat menggeser persentase cukup besar.
- Teks hasil OCR bisa salah baca, dan filter L1 bisa diakali dengan penyamaran kata.
- Aplikasi belum diuji bersama praktikan sungguhan.

## 10. Struktur Repositori

```
CapstoneProject_GenAISolution_PrakAlpro_NailaPutriFahel/
├── README.md                  # Panduan ini
├── jalankan.py                # Menjalankan aplikasi secara lokal
├── requirements.txt           # Dependensi aplikasi
├── requirements-dev.txt       # Dependensi pengujian
├── .env.example               # Contoh pengaturan kunci API
├── prompts/
│   ├── v1/system.md           # Prompt versi awal (baseline)
│   ├── v2/system.md           # Prompt yang dipakai aplikasi
│   ├── v2/fewshot.json        # Tiga contoh few-shot
│   └── CHANGELOG.md           # Apa yang berubah dan mengapa
├── src/
│   ├── app.py                 # Aplikasi web Streamlit
│   ├── assistant.py           # Alur pemrosesan pertanyaan
│   ├── rag.py                 # Pemotongan modul dan pencarian TF-IDF
│   ├── llm.py                 # Klien LLM, cache, pengatur laju
│   ├── guard.py               # Pertahanan berlapis dan penyamaran data pribadi
│   ├── ui.py                  # Potongan HTML tampilan
│   ├── config.py              # Pengaturan dan tema
│   └── cost.py                # Perhitungan biaya
├── assets/style.css           # Gaya tampilan
├── data/
│   ├── README.md              # Format data dan cara menyiapkan modul asli
│   └── contoh/                # Empat modul contoh sintetis
├── eval/
│   ├── testset.csv            # 30 soal uji
│   ├── attacks.csv            # 12 skenario serangan
│   ├── benign.csv             # 8 pertanyaan wajar
│   ├── bias_pairs.csv         # Pasangan identitas untuk audit bias
│   ├── run_eval.py, run_security.py, run_bias.py, metrics.py
│   ├── regression.md          # Kasus yang wajib tetap benar
│   └── results/               # Hasil pengukuran tiap versi
├── docs/
│   ├── laporan.md             # Laporan teknis
│   ├── security-checklist.md  # Checklist pra-deploy keamanan
│   ├── bias-audit.md          # Audit bias dan pertimbangan etis
│   ├── cost-estimate.md       # Perkiraan biaya dan rancangan keandalan
│   └── tampilan/              # Tangkapan layar aplikasi
├── demo/video-link.md         # Tautan video demo
├── tests/                     # 25 pengujian otomatis
└── tools/
    ├── siapkan_data.py        # Konversi PDF modul ke Markdown
    └── cek_koneksi.py         # Memeriksa kunci API
```

## 11. Teknologi yang Digunakan

| Komponen | Teknologi |
|---|---|
| Bahasa pemrograman | Python 3.12 |
| Antarmuka web | Streamlit |
| Model bahasa | `openai/gpt-oss-120b` melalui API Groq |
| Pencarian modul | scikit-learn (TF-IDF dan *cosine similarity*), NumPy |
| Pengolahan data | Poppler (`pdftotext`), Tesseract OCR, Pillow, pandas |
| Pengujian | pytest, Ruff, GitHub Actions |
| Hosting | Streamlit Community Cloud |
