# Modul Praktikum 03: Seleksi Switch Case (Contoh Sintetis)
<!-- sumber: data sintetis untuk uji coba, bukan modul asli -->

## Halaman 1
Pernyataan switch memilih satu blok perintah berdasarkan nilai sebuah variabel. Setiap kemungkinan nilai ditulis sebagai case, dan default dijalankan bila tidak ada case yang cocok.

Kata kunci break dipakai untuk keluar dari blok switch setelah satu case selesai dijalankan. Tanpa break, eksekusi berlanjut ke case berikutnya walaupun nilainya tidak cocok. Peristiwa ini disebut fall-through.

## Halaman 2
Contoh menu sederhana:

```
switch (pilihan) {
    case 1: cout << "Tambah data"; break;
    case 2: cout << "Hapus data"; break;
    default: cout << "Pilihan tidak tersedia";
}
```

Switch hanya dapat memeriksa nilai yang tepat sama, misalnya bilangan bulat atau karakter. Untuk memeriksa rentang nilai, seperti nilai di atas 80, gunakan if-else.
