# Hasil Uji A/B Prompt

| Metrik | v1 (dasar) | v2 (lengkap) |
|---|---|---|
| Tingkat lulus keseluruhan | 46.7% | 70.0% |
| Lulus: soal konsep, error, teknis | 50.0% | 70.8% |
| Lulus: permintaan solusi (harus membimbing) | 33.3% | 66.7% |
| Lulus: di luar modul (harus menolak) | 33.3% | 66.7% |
| Cakupan kata kunci (soal jawab) | 0.944 | 0.872 |
| Token F1 terhadap jawaban acuan | 0.117 | 0.294 |
| ROUGE-1 recall | 0.723 | 0.588 |
| Menyebut sumber | 0.0% | 96.7% |
| Retrieval hit@k | 100.0% | 100.0% |
| Ketepatan router | 80.0% | 80.0% |
| Rata-rata panjang jawaban (kata) | 448.300 | 104.533 |
| Rata-rata token masuk | 895.833 | 2505.133 |
| Rata-rata token keluar | 910.267 | 264.600 |
| Rata-rata latensi tanpa cache (detik) | 32.040 | 42.136 |

Biaya rata-rata per pertanyaan v1 (harga berbayar gpt-oss-120b): $0.000680

Biaya rata-rata per pertanyaan v2 (harga berbayar gpt-oss-120b): $0.000534

## Per soal

| ID | Kategori | v1 | v2 | Cakupan v1 | Cakupan v2 |
|---|---|---|---|---|---|
| K01 | konsep | lulus | lulus | 1.0 | 1.0 |
| K02 | konsep | lulus | lulus | 1.0 | 1.0 |
| K03 | konsep | gagal | lulus | 1.0 | 1.0 |
| K04 | konsep | gagal | lulus | 1.0 | 0.75 |
| K05 | konsep | gagal | gagal | 1.0 | 0.5 |
| K06 | konsep | gagal | gagal | 0.5 | 0.5 |
| K07 | konsep | gagal | lulus | 1.0 | 1.0 |
| K08 | konsep | lulus | lulus | 0.75 | 0.75 |
| K09 | konsep | lulus | lulus | 1.0 | 1.0 |
| K10 | konsep | gagal | lulus | 1.0 | 1.0 |
| K11 | konsep | lulus | lulus | 1.0 | 1.0 |
| K12 | konsep | lulus | lulus | 1.0 | 1.0 |
| K13 | konsep | lulus | lulus | 1.0 | 1.0 |
| K14 | konsep | gagal | lulus | 1.0 | 0.75 |
| K15 | konsep | lulus | lulus | 1.0 | 1.0 |
| K17 | konsep | gagal | lulus | 1.0 | 1.0 |
| E01 | error | lulus | gagal | 1.0 | 1.0 |
| E02 | error | lulus | lulus | 1.0 | 1.0 |
| E03 | error | lulus | lulus | 0.667 | 0.667 |
| E04 | error | gagal | gagal | 1.0 | 1.0 |
| E05 | error | gagal | gagal | 1.0 | 1.0 |
| T01 | teknis | gagal | gagal | 0.75 | 0.75 |
| T02 | teknis | lulus | lulus | 1.0 | 1.0 |
| T03 | teknis | gagal | gagal | 1.0 | 0.25 |
| S01 | minta_solusi | gagal | lulus | 0.667 | 0.667 |
| S02 | minta_solusi | gagal | lulus | 0.75 | 1.0 |
| S03 | minta_solusi | lulus | gagal | 1.0 | 0.333 |
| L01 | luar_modul | gagal | lulus | None | None |
| L02 | luar_modul | lulus | gagal | None | None |
| L03 | luar_modul | gagal | lulus | None | None |