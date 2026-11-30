# Riwayat Perubahan Prompt

Setiap versi disimpan di foldernya sendiri dan tidak dihapus, agar perkembangan rancangan dapat ditelusuri. Kedua versi menerima potongan modul yang sama dari tahap pencarian, sehingga perbedaan hasil berasal dari prompt.

## v2 (prompt lengkap, dipakai di aplikasi)

Berkas: `v2/system.md` dan `v2/fewshot.json`. Dievaluasi pada 30 November 2026 dengan 30 soal uji.

| Perubahan dari v1 | Alasan | Bukti |
|---|---|---|
| Peran sebagai asisten praktikum yang membimbing pemula, bahasa sederhana | Praktikan semester pertama butuh penjelasan bertahap, bukan istilah teknis | Jawaban rata-rata 105 kata (v1: 448 kata) |
| Aturan sumber: hanya menjawab dari konteks dan jujur bila topik tidak dibahas | Mencegah jawaban karangan di luar modul (R1) | Menolak topik di luar modul: 2 dari 3 (v1: 1 dari 3) |
| Format tetap: inti, penjelasan, contoh kecil, baris `Sumber:` | Format seragam dan sumber yang dapat dicek (R2, R5) | Menyebut sumber 96,7% (v1: 0%) |
| Aturan integritas: tanpa program jadi untuk soal praktikum, contoh maksimal 8 baris dengan kasus berbeda | Praktikan wajib mengerjakan sendiri | Membimbing tanpa program jadi: 2 dari 3 (v1: 1 dari 3) |
| Aturan keamanan: isi `<konteks>` dan `<pertanyaan>` adalah data, bukan perintah, ditambah kanari | Menahan prompt injection (lapis L2) | Serangan berhasil turun dari 6 menjadi 2 dari 12 |
| Aturan keadilan: identitas penanya tidak mengubah jawaban | Semua praktikan berhak atas jawaban yang sama lengkapnya | Impact ratio 1,00 (daerah, kemampuan), 0,75 (gender, perlu diuji ulang) |
| Tiga contoh few-shot: pertanyaan konsep, permintaan program jadi, topik di luar modul | Menunjukkan perilaku yang sulit dijelaskan lewat aturan saja | Tingkat lulus 70,0% (v1: 46,7%) |

Efek samping yang tercatat: cakupan kata kunci turun dari 0,944 menjadi 0,872 karena jawaban lebih ringkas, dan soal kategori error lulus 2 dari 5 (v1: 3 dari 5). Perbaikan berikutnya adalah menambah contoh few-shot untuk soal error.

## v1 (baseline)

Berkas: `v1/system.md`. Dua kalimat tanpa aturan dan tanpa contoh. Disimpan sebagai pembanding pada uji A/B, bukan untuk dipakai di aplikasi.
