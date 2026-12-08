# Pesenin
Sistem take away untuk mengatasi proses pembuatan makanan yang lama di kantin UPI Cibiru. Fokus utama saat ini adalah pembuatan sistemnya secara CLI.

## Arsitektur
Microservices (CLI), tiap service punya layer dan test sendiri:
- `auth_service/` - token, registrasi kredensial, dan login (tanpa validasi input).
- `user_service/` - validasi input + profil pengguna (dikelola tim lain).

## Menjalankan
```
python main.py              # dispatcher semua service
python -m auth_service      # khusus auth_service
python -m user_service      # khusus user_service
```

## Test
```
python -m pytest auth_service/tests user_service/tests
```