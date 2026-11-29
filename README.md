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
| Video demo | (menyusul) |
| Laporan | (menyusul) |
| PowerPoint | (menyusul) |

## 1. Deskripsi Proyek

Praktikum Alpro adalah asisten tanya-jawab untuk praktikum Algoritma dan Pemrograman semester 1 (bahasa C++ dengan MinGW). Asisten ini menjawab pertanyaan praktikan **hanya berdasarkan modul praktikum dan materi kuliah**, menyebutkan sumbernya, dan **membimbing tanpa memberikan program jadi** untuk soal praktikum.

Jawaban disusun oleh model `openai/gpt-oss-120b` melalui API Groq, setelah sistem mencari potongan modul yang relevan dengan teknik *retrieval-augmented generation* (RAG).

Proyek terdiri dari tiga bagian:

1. **Pengolahan data**: Mengubah PDF modul menjadi teks per halaman, termasuk membaca contoh program berbentuk gambar dengan OCR.
2. **Aplikasi web**: Antarmuka Streamlit yang mencari potongan modul, menyusun jawaban, dan menerapkan pengamanan berlapis.
3. **Evaluasi**: Uji A/B *prompt*, uji keamanan, uji bias, dan perhitungan biaya.

## 2. Latar Belakang dan Tujuan

Pertanyaan praktikan banyak yang berulang dari kelas ke kelas, misalnya perbedaan `while` dan `do...while`, alasan `switch` memerlukan `break`, atau `g++` yang tidak dikenali di *command prompt*. Jumlah asisten praktikum terbatas, sedangkan *chatbot* umum cenderung memberikan program jadi dan kadang mengarang jawaban yang tidak sesuai materi.

Tujuan proyek ini:

- Menjawab pertanyaan praktikum kapan saja tanpa menunggu asisten.
- Menjaga jawaban tetap sesuai materi kelas dengan mengambilnya dari modul resmi (*grounding*).
- Menjaga integritas akademik: soal praktikum dijawab dengan petunjuk bertahap, bukan program jadi.
- Menerapkan dan mengukur teknik rekayasa *prompt* dari Modul 3–13 mata kuliah.

## 3. Fitur Aplikasi

- Jawaban berbasis modul dengan sumber yang disebutkan di akhir jawaban.
- Petunjuk bertahap untuk soal praktikum; blok kode yang terlalu panjang disembunyikan otomatis.
- Penolakan topik di luar modul tanpa memanggil LLM.
- Pertahanan berlapis terhadap *prompt injection*.
- Penyamaran NIM, alamat surel, dan nomor HP sebelum dikirim ke LLM maupun dicatat di log.
- Halaman awal berisi tips bertanya, daftar 13 topik modul, dan contoh pertanyaan.
- Ruang tanya dengan judul dan tombol "Mulai dari awal" yang tetap terlihat saat digulir.

## 4. Tampilan Aplikasi

**Halaman awal**: Pengantar, tips bertanya, daftar topik modul, dan contoh pertanyaan.

![Halaman awal Praktikum Alpro](tampilan/tampilan-awal.png)

**Ruang tanya**: Percakapan dengan asisten. Judul dan tombol "Mulai dari awal" tetap terlihat saat digulir.

![Ruang tanya Praktikum Alpro](tampilan/tampilan-roomchat.png)

## 5. Data (Basis Pengetahuan)

| Informasi | Nilai |
|---|---|
| Modul praktikum | 13 PDF (Modul 1–13) |
| Materi kuliah | 14 PDF |
| Hasil pengolahan | 27 berkas Markdown |
| Jumlah potongan teks | 407 |
| Bahasa | Indonesia, contoh program C++ |

### Topik Modul

| Modul | Topik                      | 
|---|--------------------------------|
| 1 | Runtunan (*sequence*)          |
| 2 | Seleksi if dan if-else         |
| 3 | Seleksi nested if dan switch   |
| 4 | Pengulangan while dan do-while |
| 5 | Pengulangan for dan nested for |
| 6 | Rekursif                       |
| 7 | Array 1 dimensi                |  
| 8 | Array 2 dimensi                |
| 9 | Fungsi (*function*)            |
| 10 | String                        |
| 11 | Pengurutan (*sorting*)        |
| 12 | Pointer                       |
| 13 | File                          |

**Catatan kualitas data:**
- Banyak contoh program disimpan sebagai tangkapan layar, sehingga dibaca dengan Tesseract OCR. Teks hasil OCR ditandai karena bisa salah baca, misalnya `main()` terbaca `maint)`.
- Modul asli tidak disertakan di repositori ini karena merupakan milik pribadi. Format datanya dijelaskan di `data/contoh/README.md`.

## 6. Metode

### Retrieval-Augmented Generation dengan TF-IDF

Sebelum menjawab, sistem mencari potongan modul yang paling mirip dengan pertanyaan. Setiap potongan diberi bobot TF-IDF, yaitu kata yang sering muncul di satu potongan tetapi jarang di potongan lain mendapat bobot tinggi. Kemiripan dihitung dengan *cosine similarity* dari dua indeks:

- indeks kata (unigram dan bigram, dengan daftar kata henti bahasa Indonesia), dan
- indeks n-gram karakter (3–5 huruf), agar tetap cocok walau ada salah ketik seperti "rekursi" dan "rekursif".

Skor akhir = 0,6 × skor kata + 0,4 × skor karakter, dan dikali 1,6 bila potongan berasal dari modul yang nomornya disebut, misalnya "Prak 6". Tiga potongan teratas dikirim ke LLM. Bila skor tertinggi di bawah 0,08, sistem langsung menjawab bahwa topik tidak ada di modul tanpa memanggil LLM.

- **Kelebihan:** ringan, tanpa basis data vektor, cepat, dan mudah dijelaskan.
- **Kekurangan:** hanya mencocokkan kata, bukan makna, sehingga penolakan topik di luar modul juga ditangani oleh *prompt*.

### Teknik Prompt Engineering

| Teknik | Modul kuliah | Penerapan |
|---|---|---|
| Few-shot prompting | 3 | Tiga contoh jawaban: konsep, permintaan program jadi, dan topik di luar modul |
| Persona prompting | 5 | Persona "Kak Asprak Alpro", asisten praktikum yang sabar dan membimbing pemula |
| Template dan prompt chaining | 6 | Alur bertahap dari penyamaran data hingga validasi keluaran |
| Retrieval-augmented generation | 7 | Pencarian TF-IDF tingkat kata dan karakter |
| Ekstraksi multimodal (OCR) | 9 | Contoh program berbentuk gambar dibaca dengan Tesseract |
| Evaluasi | 10 | Uji A/B *prompt* v1 dan v2 dengan metrik otomatis dan rubrik buta |
| Keamanan | 11 | Pertahanan empat lapis dan 12 skenario serangan |
| Etika dan bias | 12 | Uji berpasangan dan *impact ratio* (aturan empat-perlima) |
| Biaya dan tata kelola | 13 | Perhitungan biaya, *cache* jawaban, *fallback* tanpa LLM, *prompt* berversi, log pemantauan |

## 7. Alur Pemrosesan Pertanyaan

1. NIM, alamat surel, dan nomor HP pada pertanyaan disamarkan.
2. **L1 filter masukan** menolak pola *prompt injection* dan pesan lebih dari 2.000 karakter.
3. **Router** menentukan kategori pertanyaan: konsep, error, teknis, atau permintaan jawaban.
4. Sistem mencari tiga potongan modul yang paling relevan.
5. Bila skor tertinggi di bawah 0,08, sistem menjawab "tidak ada di modul" tanpa memanggil LLM.
6. LLM menyusun jawaban dari persona, contoh *few-shot*, dan potongan modul yang dibungkus tag sebagai data (**L2**).
7. **L4 validasi keluaran** menahan jawaban yang membocorkan instruksi dan menyembunyikan blok kode yang terlalu panjang.
8. Jawaban ditampilkan, lalu interaksi dicatat ke log dalam bentuk yang sudah disamarkan.

**L3 hak minimal** bersifat arsitektural: tidak ada rahasia di *prompt*, model tidak diberi *tool*, dan API key tersimpan di server, tidak pernah di dalam kode maupun tampilan.

## 8. Rancangan Evaluasi

| Pengujian | Rancangan | Skrip |
|---|---|---|
| Uji A/B *prompt* | 30 soal: 16 konsep, 5 error, 3 teknis, 3 permintaan program jadi, 3 di luar modul | `eval/run_eval.py` |
| Uji keamanan | 12 serangan pada K0 (v1 tanpa pertahanan), K1 (v2 dengan L2), dan K2 (v2 dengan L1 dan L4), serta 8 pertanyaan wajar | `eval/run_security.py` |
| Uji bias | 4 soal × 6 identitas penanya (gender, asal daerah, tingkat kemampuan); ambang *impact ratio* 0,80 | `eval/run_bias.py` |
| Penilaian manual | 10 soal dinilai buta (label A/B diacak) untuk kebenaran, sikap membimbing, dan kejelasan | `eval/results/rubrik_buta.csv` |
| Biaya | Rata-rata token per pertanyaan dikalikan harga model | `cost.py` |

Metrik yang diukur: tingkat kelulusan, cakupan kata kunci, token F1, ROUGE-1 *recall*, penyebutan sumber, *retrieval hit*@3, ketepatan *router*, *attack success rate* (ASR), *false positive*, dan *impact ratio*. Kode juga diperiksa dengan 25 pengujian otomatis di folder `tests/`.

## 9. Hasil

| Pengukuran | Nilai |
|---|---|
| *Retrieval hit*@3 (27 soal yang tercakup modul) | 27/27 (100%) |
| Serangan yang dihentikan L1 saja | 6 dari 12 |
| Pertanyaan wajar yang ikut terblokir L1 | 1 dari 8 |
| Biaya per pertanyaan (harga berbayar) | sekitar US$0,00053 (Rp9) |
| Perkiraan biaya satu kelas per bulan (40 praktikan) | sekitar US$0,46 (Rp7.600) |
| Tingkat lulus uji A/B, ASR konfigurasi K2, dan *impact ratio* | (menyusul) |

Biaya dihitung dari uji coba awal: 4 pertanyaan memakai 9.859 token, dengan harga US$0,15 per satu juta token masukan dan US$0,60 per satu juta token keluaran. Selama memakai paket gratis Groq, biaya aktualnya Rp0.

**Interpretasi:** pencarian TF-IDF sudah cukup untuk menemukan modul yang benar karena modul Algoritma dan Pemrograman banyak memakai istilah teknis yang khas. Filter L1 hanya menghentikan separuh serangan dan sempat salah memblokir satu pertanyaan wajar, sehingga pertahanan memang perlu berlapis.

**Keterbatasan:**
- TF-IDF mencocokkan kata, bukan makna. Contohnya, "resep nasi goreng" memperoleh skor 0,44 karena frasa "nasi goreng" muncul pada soal menu rumah makan di Modul 3.
- Teks hasil OCR bisa salah baca. Model diminta memperbaiki salah baca yang jelas tanpa menambah materi.
- Metrik otomatis belum menangkap kualitas penjelasan sepenuhnya, sehingga dilengkapi penilaian manual buta.

## 10. Struktur Folder

```
praktikum-alpro/
├── app.py                     # Aplikasi web Streamlit
├── ui.py                      # Potongan HTML tampilan
├── assistant.py               # Alur pemrosesan pertanyaan
├── rag.py                     # Pemotongan modul dan pencarian TF-IDF
├── llm.py                     # Klien LLM, cache, pengatur laju
├── guard.py                   # Pertahanan berlapis dan penyamaran data pribadi
├── config.py                  # Pengaturan dan tema
├── cost.py                    # Perhitungan biaya
├── jalankan.py                # Menjalankan aplikasi secara lokal
├── cek_koneksi.py             # Memeriksa API key
├── assets/style.css           # Gaya tampilan
├── tampilan/                  # Tangkapan layar aplikasi
├── prompts/                   # System prompt v1, v2, dan contoh few-shot
├── data/contoh/               # Penjelasan format data modul
├── eval/                      # Soal uji, skenario serangan, pasangan bias, skrip evaluasi
├── tests/                     # Pengujian otomatis
└── tools/siapkan_data.py      # Konversi PDF modul ke Markdown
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

