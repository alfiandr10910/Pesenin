# Pesenin

Sistem take away untuk mengurangi antrean lama di kantin kampus. Bentuknya
aplikasi CLI dengan tampilan TUI, jadi semua navigasi pakai panah.

## Isi repo

Semua service jalan dalam satu proses Python, tanpa server dan tanpa database;
data disimpan sebagai JSON. Service yang butuh data service lain memanggil
kontrak `service.py` miliknya.

- `main.py` - login, daftar, dan menu utama.
- `tui.py` - komponen tampilan bersama (banner, warna, prompt).
- `akses.py` - penjaga login dan role.
- `user_service/` - akun, login, dan profil mahasiswa/tenant.
- `menu_service/` - kelola daftar menu kantin.
- `order_service/` - pesan makanan dan kelola status pesanan.
- `auth_service/` - infrastruktur token, tidak tampil di menu utama.
- `architecture.md` - catatan teknis untuk pengembang.

## Menyiapkan

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Menjalankan

```bash
python main.py
```

Pilih `Login` atau `Daftar`. Setelah login, menu yang muncul tergantung role:
mahasiswa bisa memesan makanan, tenant bisa mengelola menu dan pesanan masuk.

## Cara pakai

### Akun

- Daftar sebagai mahasiswa: NIM (7 digit), nama lengkap, nomor telepon, email,
  dan password minimal 6 karakter.
- Daftar sebagai tenant: nama toko, nama pemilik, nomor kontak, deskripsi toko,
  email, dan password.
- Login memakai email dan password.
- Kalau ada isian yang salah, hanya kolom itu yang ditanya ulang; tidak perlu
  mengisi ulang semuanya. Membatalkan pengisian akan dikonfirmasi dulu.
- `Profil Saya` hanya menampilkan dan mengubah profil akun yang sedang login.

### Kode tenant

Setiap tenant mendapat kode 3 huruf yang diambil dari nama tokonya, misalnya
`Kantin Bu Ani` menjadi `KBA`. Kode ini dipakai sebagai identitas tenant pada
menu dan pesanan.

### Menu Makanan

- Tenant hanya melihat, menambah, dan mengubah menu miliknya sendiri.
- Mahasiswa bisa melihat, mencari, dan memfilter menu semua tenant.

### Pesanan

- Mahasiswa memilih menu lalu menentukan jumlah porsi. Pesanannya hanya bisa
  dilihat oleh mahasiswa itu sendiri.
- Tenant melihat pesanan yang masuk ke tokonya, lalu bisa menerima, menolak,
  atau mengubah statusnya.
- Nomor antrian memakai kode tenant, misalnya `KBA-01`, `KBA-02`. Urutan antrian
  dihitung terpisah untuk setiap tenant.

## Data yang dibuat

File data dibuat otomatis saat dipakai:

- `data/users.json` - akun dan profil user.
- `data/menus.json` - daftar menu.
- `order_service/orders_data.json` - daftar pesanan.

Hapus file tersebut kalau ingin mulai dari data kosong.

## Test

```bash
python -m pytest
```

Atau per service:

```bash
python -m pytest user_service/tests
python -m pytest order_service/tests
python -m pytest auth_service/tests
```
