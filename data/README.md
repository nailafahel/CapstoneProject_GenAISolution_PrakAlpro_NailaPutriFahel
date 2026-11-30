# Data Modul

Modul praktikum dan materi kuliah Algoritma dan Pemrograman tidak disertakan di repositori publik.

## Data contoh (sintetis)

Folder `data/contoh/` berisi empat modul sintetis yang ditulis khusus untuk uji coba: runtunan, switch case, perulangan while dan do-while, serta array satu dimensi. Isinya bukan salinan modul asli. Bila folder `data/modul/` kosong atau tidak ada, aplikasi otomatis memakai data contoh ini, sehingga repositori tetap dapat dijalankan oleh siapa pun.

Hasil evaluasi di `eval/results/` diperoleh dengan modul asli (27 dokumen, 407 potongan). Menjalankan evaluasi dengan data contoh akan memberi angka yang berbeda karena sebagian besar soal uji tidak tercakup.

## Menyiapkan modul asli

1. Letakkan berkas PDF di `data/sumber_pdf/` dengan pola nama berikut.
   - `praktikum - M3 - seleksi nested if, switch.pdf` untuk modul praktikum (nomor M sama dengan nomor modul).
   - `materi - M4 - SELECTION 2 - Nested IF.pdf` untuk materi kuliah (nomor M dikurangi satu karena
     materi M1 dan M2 sama-sama membahas runtunan).
2. Jalankan `python tools/siapkan_data.py`. Skrip ini membutuhkan poppler-utils dan tesseract-ocr.
3. Hasilnya tersimpan sebagai `data/modul/praktikum-03.md`, `data/modul/materi-03.md`, dan seterusnya.

## Format berkas hasil

````markdown
# Modul Praktikum 06: Rekursif
<!-- sumber: praktikum - M6 - rekursif.pdf -->

## Halaman 1
Rekursif berarti suatu proses yang memanggil dirinya sendiri. ...

[Teks dari gambar di halaman ini, hasil OCR, bisa ada salah baca]
```
// Faktorial - proses iterasi
#include <iostream>
using namespace std;
```

## Halaman 2
Soal praktikum / latihan mengimplementasikan Rekursif ...
````

Baris judul wajib berbentuk `# Modul Praktikum NN: Judul` atau `# Materi Kuliah NN: Judul`, dan setiap
halaman diawali `## Halaman N`.
