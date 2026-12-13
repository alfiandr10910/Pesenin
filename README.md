# Pesenin

Sistem take away untuk mengurangi antrean lama di kantin kampus. Saat ini
bentuknya aplikasi CLI dengan tampilan TUI, jadi semua navigasi pakai panah.

## Isi repo

- `main.py` - menu utama untuk membuka service.
- `tui.py` - komponen tampilan bersama (banner, warna, prompt).
- `auth_service/` - terbitkan dan verifikasi token JWT.
- `user_service/` - registrasi, lihat, ubah, dan hapus profil mahasiswa/tenant.
- `order_service/` - lihat menu dan buat pesanan.
- `architecture.md` - penjelasan lengkap pembagian layer dan batas tiap service.

## Menyiapkan

Butuh Python 3.10 atau lebih baru.

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Kalau `venv/` sudah ada, cukup aktifkan saja.

## Menjalankan

Dari folder root proyek:

```bash
python main.py
```

Menu utama akan menampilkan daftar service yang ditemukan otomatis dari folder
`*_service`. Pilih dengan panah atas/bawah lalu Enter. Pilih `Keluar` atau tekan
Ctrl+C untuk berhenti.

Service juga bisa dijalankan sendiri lewat modul, misalnya:

```bash
python -m auth_service.main
python -m user_service.main
python -m order_service.main
```

## Cara pakai tiap service

### Auth Service

- `Terbitkan token` - masukkan user ID, token JWT akan dibuat dan disimpan.
- `Verifikasi token` - tempel token untuk mengecek apakah masih valid.

Hanya satu token yang aktif. Menerbitkan token baru akan menimpa token lama.

### User Service

- Registrasi Mahasiswa - butuh NIM (7 digit), nama, nomor telepon, email.
- Registrasi Tenant - butuh nama toko, pemilik, kontak, deskripsi, email.
- Lihat semua user / detail user - menampilkan profil yang tersimpan.
- Ubah data user - kosongkan atau ubah kolom yang perlu saja.
- Hapus user - akan minta konfirmasi dulu.

Email dan NIM tidak boleh dobel. Kalau input tidak lolos validasi, kesalahannya
ditampilkan per kolom dan form bisa diisi ulang.

### Order Service

- Lihat menu - daftar menu beserta harga dan status stok.
- Buat order - isi ID tenant, NIM, menu ID, dan jumlah (qty).
- Lihat order - daftar pesanan yang sudah dibuat.

Service ini menerima data menu/tenant/mahasiswa dari pemanggil, jadi saat
dijalankan sendiri datanya memakai contoh bawaan. Menjalankan lewat `main.py`
akan memakai data dari service terkait.

## Data yang dibuat

File data dibuat otomatis saat dipakai:

- `data/users.json` - profil user.
- `data/credentials.json` - token aktif.
- `order_service/orders_data.json` - daftar pesanan.

Hapus file tersebut kalau ingin mulai dari data kosong.

## Test

```bash
python -m pytest
```

Atau per service:

```bash
python -m pytest auth_service/tests
python -m pytest user_service/tests
python -m pytest order_service/tests
```
