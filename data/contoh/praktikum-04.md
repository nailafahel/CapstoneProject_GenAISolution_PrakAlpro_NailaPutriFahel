# Modul Praktikum 04: Pengulangan While dan Do-While (Contoh Sintetis)
<!-- sumber: data sintetis untuk uji coba, bukan modul asli -->

## Halaman 1
Pengulangan dipakai untuk menjalankan sekelompok perintah berkali-kali selama sebuah kondisi bernilai benar.

Perulangan while memeriksa kondisi di awal. Bila kondisi sudah salah sejak awal, isi perulangan tidak pernah dijalankan.

Perulangan do-while memeriksa kondisi di akhir. Karena itu, isi perulangan selalu dijalankan minimal satu kali, walaupun kondisinya salah sejak awal. Do-while cocok untuk menu yang harus tampil paling tidak sekali.

## Halaman 2
Contoh while untuk menghitung mundur:

```
int n = 3;
while (n > 0) {
    cout << n << endl;
    n--;
}
```

Pastikan variabel pengendali berubah di dalam perulangan. Bila tidak, kondisi tidak pernah menjadi salah dan program terjebak dalam perulangan tanpa akhir (infinite loop).
