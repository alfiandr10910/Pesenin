"""Isi data dummy untuk mencoba aplikasi.

Jalankan dari root project:

    python migrate.py            # tambah data yang belum ada
    python migrate.py --reset    # hapus data lalu isi ulang dari nol
"""

import argparse
from pathlib import Path

import menu_service.service as menu_service
from auth_service.service import auth_service_default
from user_service.service import user_service_default

ROOT = Path(__file__).resolve().parent
PASSWORD = "rahasia123"

TENANTS = [
    {"nama_toko": "Kantin Bu Ani", "nama_pemilik": "Ani",
     "nomor_kontak": "081200000001", "deskripsi_toko": "Masakan rumahan",
     "email": "ani@kantin.com", "password": PASSWORD},
    {"nama_toko": "Warung Pak Budi", "nama_pemilik": "Budi",
     "nomor_kontak": "081200000002", "deskripsi_toko": "Makanan cepat saji",
     "email": "budi@kantin.com", "password": PASSWORD},
]

MAHASISWA = [
    {"nim": "2613001", "nama_lengkap": "Budi Santoso",
     "nomor_telepon": "081300000001", "email": "budi@mhs.com",
     "password": PASSWORD},
    {"nim": "2613002", "nama_lengkap": "Siti Aminah",
     "nomor_telepon": "081300000002", "email": "siti@mhs.com",
     "password": PASSWORD},
]

MENU = {
    "Kantin Bu Ani": [
        {"nama": "Nasi Goreng", "kategori": "Makanan", "deskripsi": "Nasi goreng telur",
         "harga": 15000, "stok": 20},
        {"nama": "Mie Ayam", "kategori": "Makanan", "deskripsi": "Mie ayam pangsit",
         "harga": 13000, "stok": 15},
        {"nama": "Es Teh", "kategori": "Minuman", "deskripsi": "Teh manis dingin",
         "harga": 4000, "stok": 30},
        {"nama": "Air Mineral", "kategori": "Minuman", "deskripsi": "Botol 600 ml",
         "harga": 3000, "stok": 50},
    ],
    "Warung Pak Budi": [
        {"nama": "Ayam Geprek", "kategori": "Makanan", "deskripsi": "Ayam geprek sambal",
         "harga": 17000, "stok": 20},
        {"nama": "Bakso", "kategori": "Makanan", "deskripsi": "Bakso sapi kuah",
         "harga": 12000, "stok": 25},
        {"nama": "Es Jeruk", "kategori": "Minuman", "deskripsi": "Jeruk peras dingin",
         "harga": 5000, "stok": 20},
    ],
}

DATA_FILES = [
    ROOT / "data" / "users.json",
    ROOT / "data" / "menus.json",
    ROOT / "data" / "credentials.json",
    ROOT / "data" / "orders_data.json",
    ROOT / "data" / "keranjang.json",
    ROOT / "data" / "rating.json",
    ROOT / "data" / "ulasan.json",
]


# Terbitkan token untuk user dummy agar lolos penjagaan service
def _sesi(user: dict) -> dict:
    token = auth_service_default().set(
        {"user_id": user["id"], "role": user["role"]})["access_token"]
    return {**user, "token": token}


# Hapus file data supaya bisa mulai dari kosong
def reset() -> None:
    for path in DATA_FILES:
        if path.exists():
            path.unlink()
            print(f"hapus {path.relative_to(ROOT)}")


# Daftarkan user jika emailnya belum ada
def _pastikan_user(service, role: str, data: dict) -> dict:
    email = data["email"].lower()
    for user in service.list_users(role):
        if user["email"] == email:
            return user
    if role == "mahasiswa":
        return service.register_mahasiswa(data)
    return service.register_tenant(data)


# Isi menu tenant jika tenant itu belum punya menu
def _isi_menu(tenant: dict) -> int:
    if menu_service.daftar_menu(tenant["id"]):
        print(f"  menu {tenant['id']} sudah ada, dilewati")
        return 0
    sesi = _sesi(tenant)
    daftar = MENU.get(tenant["profile"]["nama_toko"], [])
    for item in daftar:
        menu_service.tambah_menu(dict(item), sesi)
    return len(daftar)


# Jalankan pengisian data dummy
def main() -> None:
    parser = argparse.ArgumentParser(description="Isi data dummy Pesenin")
    parser.add_argument("--reset", action="store_true",
                        help="hapus data lama lalu isi ulang")
    args = parser.parse_args()

    if args.reset:
        reset()

    service = user_service_default()
    print("akun:")
    for data in MAHASISWA:
        user = _pastikan_user(service, "mahasiswa", data)
        print(f"  mahasiswa {user['email']} (nim {user['profile']['nim']})")
    tenants = []
    for data in TENANTS:
        user = _pastikan_user(service, "tenant", data)
        tenants.append(user)
        print(f"  tenant {user['email']} (kode {user['id']})")

    print("menu:")
    for tenant in tenants:
        jumlah = _isi_menu(tenant)
        print(f"  {tenant['profile']['nama_toko']}: {jumlah} menu")

    print(f"\nselesai. login pakai password: {PASSWORD}")


if __name__ == "__main__":
    main()
