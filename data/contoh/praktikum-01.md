# Modul Praktikum 01: Runtunan dan Input Output (Contoh Sintetis)
<!-- sumber: data sintetis untuk uji coba, bukan modul asli -->

## Halaman 1
Runtunan adalah struktur algoritma paling dasar. Instruksi dijalankan satu per satu dari atas ke bawah, dan setiap instruksi dijalankan tepat satu kali. Urutan instruksi menentukan hasil akhir, sehingga menukar dua baris dapat menghasilkan keluaran yang berbeda.

Langkah menyusun program runtunan:
1. Tentukan data masukan.
2. Tentukan proses yang mengolah masukan.
3. Tentukan keluaran yang ditampilkan.

## Halaman 2
Pada C++, masukan dibaca dengan cin dan keluaran ditampilkan dengan cout. Pustaka iostream wajib disertakan di awal program.

```
#include <iostream>
using namespace std;

int main() {
    int panjang, lebar;
    cin >> panjang >> lebar;
    cout << "Luas = " << panjang * lebar << endl;
    return 0;
}
```

Program dikompilasi dengan perintah g++ luas.cpp -o luas. Bila muncul pesan bahwa g++ tidak dikenali, berarti folder bin dari MinGW belum ditambahkan ke variabel PATH.
