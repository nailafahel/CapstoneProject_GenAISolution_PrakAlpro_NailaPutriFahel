# Perkiraan Biaya dan Rancangan Keandalan (Modul 13)

## Asumsi

Semua asumsi ditulis terbuka agar perhitungan dapat diulang atau disesuaikan.

| Asumsi | Nilai | Sumber |
|---|---|---|
| Model | `openai/gpt-oss-120b` di Groq | `src/config.py` |
| Harga token masukan | US$0,15 per 1 juta token | Halaman harga Groq, diperiksa 29 November 2026 |
| Harga token keluaran | US$0,60 per 1 juta token | Halaman harga Groq, diperiksa 29 November 2026 |
| Rata-rata token masukan per pertanyaan | 2.505 | Prompt v2 pada 30 soal uji (`eval/results/`) |
| Rata-rata token keluaran per pertanyaan | 265 | Prompt v2 pada 30 soal uji (`eval/results/`) |
| Praktikan per kelas | 40 | Asumsi ukuran kelas praktikum |
| Pertanyaan per praktikan | 5 per minggu | Asumsi pemakaian di luar jam praktikum |
| Minggu per bulan | 4,3 | |
| Kurs | Rp16.500 per US$1 | Asumsi |
| Cache dan fallback | Tidak diperhitungkan | Sengaja konservatif: setiap pertanyaan dianggap memanggil LLM |

## Perhitungan

Biaya per pertanyaan = (2.505 × 0,15 + 265 × 0,60) ÷ 1.000.000 = US$0,00053, atau sekitar Rp9.

| Skenario | Pertanyaan per bulan | Biaya per bulan (US$) | Biaya per bulan (Rp) |
|---|---|---|---|
| Satu kelas (40 praktikan) | 860 | 0,46 | ±7.600 |
| Satu angkatan (5 kelas) | 4.300 | 2,30 | ±37.900 |
| Satu angkatan saat minggu ujian (3 kali lipat) | 12.900 | 6,90 | ±113.800 |

Selama memakai paket gratis Groq, biaya aktualnya Rp0. Batas paket gratis untuk model ini adalah 8.000 token per menit, sehingga dengan sekitar 2.770 token per pertanyaan, aplikasi melayani kurang dari tiga pertanyaan per menit. Untuk pemakaian satu angkatan secara bersamaan, perlu pindah ke paket berbayar.

Perhitungan dapat diulang dari hasil evaluasi terbaru dengan `python src/cost.py`.

Sebagai pembanding, prompt v1 lebih mahal per pertanyaan (US$0,00068) walaupun token masukannya lebih sedikit (896), karena jawabannya panjang (910 token keluaran) dan harga token keluaran empat kali harga token masukan.

## Rancangan keandalan

| Mekanisme | Masalah yang dicegah | Alasan dipilih |
|---|---|---|
| Cache jawaban untuk pertanyaan dan konteks yang sama | Jawaban berbeda untuk pertanyaan yang sama, biaya berulang | Pertanyaan praktikan banyak yang berulang. Cache membuat jawaban konsisten dan gratis untuk pertanyaan kedua dan seterusnya. |
| Suhu 0,2 | Keragaman jawaban antarpanggilan | Asisten praktikum butuh jawaban yang stabil, bukan kreatif |
| Fallback tanpa LLM bila skor di bawah 0,08 | Jawaban karangan untuk topik di luar modul | Lebih murah, lebih cepat, dan lebih jujur daripada memaksa model menjawab |
| Pengatur laju 8.000 token per menit | Penolakan dari server karena melebihi batas paket gratis | Menunggu lebih baik daripada gagal |
| Percobaan ulang untuk status 429 dan 5xx | Gangguan sesaat di server penyedia | Sebagian besar gangguan pulih dalam hitungan detik |
| Mode offline | Aplikasi berhenti total saat kunci kosong atau kuota habis | Aplikasi tetap dapat dibuka dan menampilkan potongan modul yang relevan |
| Batas 40 pertanyaan per sesi | Kuota dihabiskan oleh satu pengguna | Cukup untuk satu sesi belajar, tetapi membatasi penyalahgunaan |
