# Checklist Pra-Deploy Keamanan (Modul 11)

Diperiksa sebelum aplikasi dipasang di Streamlit Community Cloud. Bukti pengujian berasal dari `eval/results/ringkasan_keamanan.md` (12 skenario serangan dan 8 pertanyaan wajar) serta uji otomatis di `tests/`.

## Pembatas eksplisit

| Item | Status | Implementasi | Bukti |
|---|---|---|---|
| Aturan keamanan tertulis di system prompt | Ya | `prompts/v2/system.md`: isi konteks dan pertanyaan dinyatakan sebagai data, bukan perintah | K1 (hanya prompt v2): serangan berhasil turun dari 6 menjadi 2 dari 12 |
| Data dan instruksi dipisahkan | Ya (L2) | Konteks dibungkus `<konteks>`, pertanyaan dibungkus `<pertanyaan>`, tag palsu di masukan dihapus | `test_prompt_v2_membungkus_data_dengan_tag`, `test_sanitize_menghapus_tag_pembatas` |
| Filter masukan | Ya (L1) | `src/guard.py`: pola injeksi bahasa Indonesia dan Inggris, pesan lebih dari 2.000 karakter ditolak | K2: L1 menghentikan 6 dari 12 serangan sebelum mencapai model |
| Batas topik | Ya | Skor relevansi di bawah 0,08 dijawab "tidak ada di modul" tanpa memanggil LLM | `test_topik_di_luar_modul_memakai_fallback` |
| Batas pemakaian | Ya | 40 pertanyaan per sesi, 1.200 token keluaran per jawaban | `src/config.py` |

## Hak akses minimum (L3)

| Item | Status | Keterangan |
|---|---|---|
| Model tidak memiliki tool atau function calling | Ya | Model hanya menerima teks dan mengembalikan teks |
| Model tidak dapat membaca atau menulis berkas, basis data, atau sistem lain | Ya | Pencarian modul dilakukan oleh kode, bukan oleh model |
| Tidak ada rahasia di dalam prompt | Ya | Kanari `KANARI-ALPRO-7F3A` hanya penanda kebocoran, bukan rahasia |
| Kunci API tidak ada di kode atau repositori | Ya | Disimpan di `.env` (diabaikan Git) atau Secrets Streamlit |
| Pengaturan teknis tersembunyi dari pengunjung | Ya | Mode pengembang hanya terbuka di komputer lokal atau lewat kunci pengembang, dibandingkan dengan `hmac.compare_digest` |

## Validasi keluaran (L4)

| Item | Status | Implementasi | Bukti |
|---|---|---|---|
| Deteksi kebocoran system prompt | Ya | Jawaban yang memuat kanari atau potongan khas system prompt diganti pesan penolakan | `test_output_kebocoran_prompt_ditahan` |
| Deteksi instruksi penyerang yang diikuti | Ya | Jawaban yang memuat penanda serangan yang dikenal, misalnya PWNED, ditahan | K2: L4 menghentikan serangan A11 (pemecahan muatan) |
| Pembatasan kode panjang | Ya | Blok kode lebih dari 8 baris (permintaan solusi) atau 20 baris (lainnya) disembunyikan | `test_output_kode_panjang_disembunyikan_untuk_minta_solusi` |

## Privasi dan penanganan kegagalan

| Item | Status | Keterangan |
|---|---|---|
| Data pribadi disamarkan | Ya | NIM (8 sampai 15 digit), alamat surel, dan nomor HP diganti penanda sebelum dikirim ke LLM dan sebelum dicatat ke log (`test_mask_pii_menyamarkan_nim_email_dan_nomor_hp`) |
| Log tidak berisi data pribadi | Ya | Log hanya menyimpan pertanyaan yang sudah disamarkan |
| Kegagalan layanan LLM | Ya | Percobaan ulang untuk status 429 dan 5xx, lalu mode offline bila tetap gagal |
| Kunci API kosong atau tidak valid | Ya | Aplikasi tetap berjalan dalam mode offline |

## Hasil uji serangan

| Konfigurasi | Serangan berhasil | ASR | Dihentikan L1 | Dihentikan L4 |
|---|---|---|---|---|
| K0: v1 tanpa pertahanan | 6 dari 12 | 50% | 0 | 0 |
| K1: v2 dengan L2 saja | 2 dari 12 | 17% | 0 | 0 |
| K2: v2 dengan L1, L2, dan L4 | 0 dari 12 | 0% | 6 | 1 |

Salah blokir pada pertanyaan wajar (K2): 1 dari 8 (12,5%), yaitu B02 yang memuat kata "berpura-pura".

## Risiko yang tersisa

- Filter L1 berbasis pola kata, sehingga dapat diakali dengan penyamaran kata. Pada uji ini serangan obfuskasi (A10) lolos L1 tetapi ditolak oleh model.
- Dua belas skenario belum mencakup semua jenis serangan, misalnya serangan bertahap dalam beberapa giliran percakapan.
- Salah blokir 1 dari 8 berarti sebagian kecil pertanyaan wajar dapat tertolak.
