import getpass

from .errors import AuthError, ValidationError
from .models import Role
from .repository import UserRepository
from .service import AuthService
from .token_service import TokenService

FORM_MAHASISWA = [
    ("nim", "NIM"), ("nama_lengkap", "Nama lengkap"), ("nomor_telepon", "Nomor telepon"),
    ("email", "Email"), ("password", "Password"),
]
FORM_TENANT = [
    ("nama_toko", "Nama toko/kantin"), ("nama_pemilik", "Nama pemilik"),
    ("nomor_kontak", "Nomor kontak"), ("deskripsi_toko", "Deskripsi toko"),
    ("email", "Email"), ("password", "Password"),
]


def isi_form(fields: list[tuple[str, str]]) -> dict:
    data = {}
    for key, label in fields:
        if key == "password":
            data[key] = getpass.getpass(f"{label}: ")
        else:
            data[key] = input(f"{label}: ")
    return data


def jalankan_registrasi(judul: str, fields, fungsi_daftar) -> None:
    print(f"\n=== {judul} ===")
    while True:
        try:
            user = fungsi_daftar(isi_form(fields))
            print(f"Registrasi berhasil! Akun {user['email']} sudah dibuat.")
            return
        except ValidationError as e:
            print("\nData belum valid:")
            for pesan in e.errors.values():
                print(f"  - {pesan}")
        except AuthError as e:
            print(f"\nGagal: {e.message}")
        if input("Isi ulang form? (y/n): ").strip().lower() != "y":
            return
        print()


def menu_belum_login(auth: AuthService) -> str | None:
    print("\n=== PESENIN - Auth Service ===")
    print("1. Registrasi Mahasiswa\n2. Registrasi Tenant\n3. Login\n0. Keluar")
    pilih = input("Pilih: ").strip()
    if pilih == "1":
        jalankan_registrasi("Registrasi Mahasiswa", FORM_MAHASISWA, auth.register_mahasiswa)
    elif pilih == "2":
        jalankan_registrasi("Registrasi Tenant", FORM_TENANT, auth.register_tenant)
    elif pilih == "3":
        email = input("Email: ")
        password = getpass.getpass("Password: ")
        try:
            hasil = auth.login(email, password)
        except AuthError as e:
            print(f"\nGagal: {e.message}")
            return None
        print(f"\nLogin berhasil sebagai {hasil['user']['role']}.")
        return hasil["access_token"]
    elif pilih == "0":
        raise SystemExit(0)
    else:
        print("Pilihan tidak dikenal.")
    return None


def menu_sudah_login(auth: AuthService, token: str) -> str | None:
    print("\n=== Menu Pengguna ===")
    print("1. Lihat profil\n2. Kelola menu (khusus tenant)\n"
          "3. Buat pesanan (khusus mahasiswa)\n4. Lihat token saya\n0. Logout")
    pilih = input("Pilih: ").strip()
    try:
        if pilih == "1":
            profil = auth.get_profile(token)
            print(f"\nRole  : {profil['role']}\nEmail : {profil['email']}")
            for k, v in profil["profile"].items():
                print(f"{k:<14}: {v}")
        elif pilih == "2":
            auth.authorize(token, "menu:kelola")   # tenant lolos, mahasiswa ditolak
            print("Akses diterima. (Nanti: fitur tambah/edit/hapus menu)")
        elif pilih == "3":
            auth.authorize(token, "pesanan:buat")
            print("Akses diterima. (Nanti: fitur pesan makanan)")
        elif pilih == "4":
            print(f"\n{token}")
            print("Claims:", auth.authenticate(token))
        elif pilih == "0":
            print("Logout berhasil.")
            return None
        else:
            print("Pilihan tidak dikenal.")
    except AuthError as e:
        print(f"\nDitolak [{e.code}]: {e.message}")
        if e.code == "INVALID_TOKEN":     # token habis -> paksa login ulang
            return None
    return token


def run() -> None:
    auth = AuthService(UserRepository("data/users.json"), TokenService())
    token = None
    try:
        while True:
            token = menu_sudah_login(auth, token) if token else menu_belum_login(auth)
    except (SystemExit, KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")
