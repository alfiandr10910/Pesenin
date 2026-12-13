from .errors import UserServiceError, ValidationError
from .models import Role
from .repository import UserProfileRepository
from .service import UserService

FORM_MAHASISWA = [
    ("nim", "NIM"), ("nama_lengkap", "Nama lengkap"), ("nomor_telepon", "Nomor telepon"),
]
FORM_TENANT = [
    ("nama_toko", "Nama toko/kantin"), ("nama_pemilik", "Nama pemilik"),
    ("nomor_kontak", "Nomor kontak"), ("deskripsi_toko", "Deskripsi toko"),
]


# Minta isian untuk setiap field form
def isi_form(fields: list[tuple[str, str]]) -> dict:
    return {key: input(f"{label}: ") for key, label in fields}


# Jalankan registrasi dan tampilkan error
def jalankan_registrasi(judul: str, fields, fungsi_daftar) -> None:
    print(f"\n=== {judul} ===")
    while True:
        try:
            user = fungsi_daftar(isi_form(fields))
            print(f"Profil berhasil dibuat! ID: {user['id']} ({user['role']})")
            return
        except ValidationError as e:
            print("\nData belum valid:")
            for pesan in e.errors.values():
                print(f"  - {pesan}")
        except UserServiceError as e:
            print(f"\nGagal: {e.message}")
        if input("Isi ulang form? (y/n): ").strip().lower() != "y":
            return
        print()


# Tampilkan detail profil
def tampilkan_profil(profil: dict) -> None:
    print(f"\nID    : {profil['id']}")
    print(f"Role  : {profil['role']}")
    for k, v in profil["profile"].items():
        print(f"{k:<14}: {v}")


# Tampilkan menu profil pengguna
def run() -> None:
    service = UserService(UserProfileRepository("data/users.json"))
    try:
        while True:
            print("\n=== PESENIN - User Service ===")
            print("1. Registrasi profil mahasiswa\n2. Registrasi profil tenant")
            print("3. Lihat profil (ID)\n4. Cari profil mahasiswa (NIM)\n0. Keluar")
            pilih = input("Pilih: ").strip()
            try:
                if pilih == "1":
                    jalankan_registrasi("Registrasi Mahasiswa", FORM_MAHASISWA,
                                        service.register_mahasiswa)
                elif pilih == "2":
                    jalankan_registrasi("Registrasi Tenant", FORM_TENANT,
                                        service.register_tenant)
                elif pilih == "3":
                    tampilkan_profil(service.get_profile(input("ID pengguna: ").strip()))
                elif pilih == "4":
                    tampilkan_profil(service.get_profile_by_nim(input("NIM: ").strip()))
                elif pilih == "0":
                    raise SystemExit(0)
                else:
                    print("Pilihan tidak dikenal.")
            except UserServiceError as e:
                print(f"\nGagal [{e.code}]: {e.message}")
    except (SystemExit, KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")
