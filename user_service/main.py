from .errors import UserError, ValidationError
from .models import LABELS, ROLE_FIELDS, Role
from .repository import UserRepository
from .service import UserService

FORM_MAHASISWA = [
    ("nim", "NIM"),
    ("nama_lengkap", "Nama lengkap"),
    ("nomor_telepon", "Nomor telepon"),
    ("email", "Email"),
]
FORM_TENANT = [
    ("nama_toko", "Nama toko/kantin"),
    ("nama_pemilik", "Nama pemilik"),
    ("nomor_kontak", "Nomor kontak"),
    ("deskripsi_toko", "Deskripsi toko"),
    ("email", "Email"),
]


def isi_form(fields: list[tuple[str, str]]) -> dict:
    return {key: input(f"{label}: ") for key, label in fields}


def jalankan_registrasi(judul: str, fields, fungsi_daftar) -> None:
    print(f"\n=== {judul} ===")
    while True:
        try:
            user = fungsi_daftar(isi_form(fields))
            print(f"Registrasi berhasil! Akun {user['email']} sudah dibuat.")
            return
        except ValidationError as exc:
            print("\nData belum valid:")
            for pesan in exc.errors.values():
                print(f"  - {pesan}")
        except UserError as exc:
            print(f"\nGagal: {exc.message}")

        if input("Isi ulang form? (y/n): ").strip().lower() != "y":
            return
        print()


def tampilkan_user(user: dict) -> None:
    print(f"\nID    : {user['id']}")
    print(f"Role  : {user['role']}")
    print(f"Email : {user['email']}")
    for key, value in user["profile"].items():
        print(f"{key:<14}: {value}")


def menu_daftar_user(service: UserService) -> None:
    users = service.list_users()
    if not users:
        print("\nBelum ada user terdaftar.")
        return

    print(f"\n{'ID':<34}{'Role':<12}Email")
    print("-" * 70)
    for user in users:
        print(f"{user['id']:<34}{user['role']:<12}{user['email']}")
    print(f"Total: {len(users)} user")


def menu_lihat_user(service: UserService) -> None:
    user_id = input("ID user: ").strip()
    try:
        tampilkan_user(service.get_user(user_id))
    except UserError as exc:
        print(f"\nGagal: {exc.message}")


def menu_ubah_user(service: UserService) -> None:
    user_id = input("ID user: ").strip()
    try:
        user = service.get_user(user_id)
    except UserError as exc:
        print(f"\nGagal: {exc.message}")
        return

    role = Role(user["role"])
    print("\nKosongkan input jika tidak ingin mengubah data.")
    data = {}
    for field in ROLE_FIELDS[role]:
        lama = user["profile"][field]
        baru = input(f"{LABELS[role][field]} [{lama}]: ").strip()
        if baru:
            data[field] = baru
    email = input(f"Email [{user['email']}]: ").strip()
    if email:
        data["email"] = email

    if not data:
        print("Tidak ada perubahan.")
        return

    try:
        updated = service.update_user(user_id, data)
    except UserError as exc:
        print(f"\nGagal: {exc.message}")
        return
    print("Data user berhasil diperbarui.")
    tampilkan_user(updated)


def menu_hapus_user(service: UserService) -> None:
    user_id = input("ID user: ").strip()
    try:
        user = service.get_user(user_id)
    except UserError as exc:
        print(f"\nGagal: {exc.message}")
        return

    print(f"\nUser yang akan dihapus: {user['email']} ({user['role']})")
    if input("Yakin hapus? (y/n): ").strip().lower() != "y":
        print("Penghapusan dibatalkan.")
        return

    try:
        service.delete_user(user_id)
    except UserError as exc:
        print(f"\nGagal: {exc.message}")
        return
    print("User berhasil dihapus.")


def menu(service: UserService) -> bool:
    print("\n=== PESENIN - User Service ===")
    print("1. Registrasi Mahasiswa")
    print("2. Registrasi Tenant")
    print("3. Lihat semua user")
    print("4. Lihat detail user")
    print("5. Ubah data user")
    print("6. Hapus user")
    print("0. Keluar")

    pilih = input("Pilih: ").strip()
    if pilih == "1":
        jalankan_registrasi("Registrasi Mahasiswa", FORM_MAHASISWA,
                            service.register_mahasiswa)
    elif pilih == "2":
        jalankan_registrasi("Registrasi Tenant", FORM_TENANT,
                            service.register_tenant)
    elif pilih == "3":
        try:
            menu_daftar_user(service)
        except UserError as exc:
            print(f"\nGagal: {exc.message}")
    elif pilih == "4":
        menu_lihat_user(service)
    elif pilih == "5":
        menu_ubah_user(service)
    elif pilih == "6":
        menu_hapus_user(service)
    elif pilih == "0":
        return False
    else:
        print("Pilihan tidak dikenal.")
    return True


def run() -> None:
    service = UserService(UserRepository("data/users.json"))
    try:
        while menu(service):
            pass
    except (SystemExit, KeyboardInterrupt, EOFError):
        pass
    print("\nSampai jumpa!")
