# Modul Praktikum 07: Array Satu Dimensi (Contoh Sintetis)
<!-- sumber: data sintetis untuk uji coba, bukan modul asli -->

## Halaman 1
Array adalah kumpulan data bertipe sama yang disimpan berurutan dan diakses dengan indeks. Indeks array di C++ dimulai dari 0. Array berukuran 10 memiliki indeks 0 sampai 9, sehingga indeks 10 sudah berada di luar array.

Mengakses indeks di luar batas tidak selalu menimbulkan pesan kesalahan. Program bisa tetap berjalan tetapi membaca nilai acak dari memori, sehingga hasilnya terlihat aneh.

## Halaman 2
Contoh mengisi dan menampilkan array dengan perulangan for:

```
int nilai[5];
for (int i = 0; i < 5; i++) {
    nilai[i] = i * 2;
}
```

Perhatikan kondisi i < 5, bukan i <= 5. Kesalahan memakai <= menyebabkan akses ke indeks 5 yang berada di luar array. Kesalahan ini dikenal sebagai off-by-one atau kelebihan satu.
