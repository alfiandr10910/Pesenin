# Pesenin
Sistem take away untuk mengatasi proses pembuatan makanan yang lama di kantin UPI Cibiru. Fokus utama saat ini adalah pembuatan sistemnya secara CLI.

## Arsitektur
Microservices (CLI), satu proses; tiap service punya layer dan test sendiri:
- `auth_service/` - token JWT saja: terbitkan, verifikasi, cabut (tanpa identitas/password).
- `user_service/` - identitas, profil, role, dan validasi input.

Detail: lihat `architecture.md`.

## Menjalankan
```
python main.py              # dispatcher semua service
```

## Test
```
python -m pytest auth_service/tests user_service/tests
```
