import tui
from .errors import UserError, ValidationError
from .models import LABELS, ROLE_FIELDS, Role
from .repository import UserRepository
from .service import UserService

JUDUL = "Profil Pengguna"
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

AKSI = [
    "Registrasi Mahasiswa",
    "Registrasi Tenant",
    "Lihat semua user",
    "Lihat detail user",
    "Ubah data user",
    "Hapus user",
    "Kembali",
]


# Minta isian untuk setiap field form
def isi_form(fields: list[tuple[str, str]]) -> dict | None:
    data = {}
    for key, label in fields:
        nilai = tui.tanya(f"{label}:")
        if nilai is None:
            return None
        data[key] = nilai
    return data


# Jalankan registrasi dan tampilkan error validasi
def jalankan_registrasi(judul: str, fields, fungsi_daftar) -> None:
    tui.judul(judul)
    while True:
        data = isi_form(fields)
        if data is None:
            return
        try:
            user = fungsi_daftar(data)
            tui.ok(f"Registrasi berhasil! Akun {user['email']} sudah dibuat.")
            return
        except ValidationError as exc:
            tui.gagal("Data belum valid:")
            for pesan in exc.errors.values():
                tui.info(pesan)
        except UserError as exc:
            tui.gagal(f"Gagal: {exc.message}")

        if not tui.konfirmasi("Isi ulang form?", default=True):
            return
        print()


# Tampilkan detail satu user
def tampilkan_user(user: dict) -> None:
    tui.judul(f"Detail User · {user['role']}")
    tui.info(f"ID    : {user['id']}")
    tui.info(f"Role  : {user['role']}")
    tui.info(f"Email : {user['email']}")
    for key, value in user["profile"].items():
        tui.info(f"{key.replace('_', ' ').title():<14}: {value}")


# Tampilkan semua user
def menu_daftar_user(service: UserService) -> None:
    users = service.list_users()
    if not users:
        tui.info("Belum ada user terdaftar.")
        return

    tui.judul("Daftar User")
    for user in users:
        tui.info(f"{user['id']}  {user['role']:<10}  {user['email']}")
    tui.info(f"Total: {len(users)} user")


# Cari user berdasarkan ID lalu tampilkan
def menu_lihat_user(service: UserService) -> None:
    user_id = tui.tanya("ID user:")
    if user_id is None:
        return
    try:
        tampilkan_user(service.get_user(user_id.strip()))
    except UserError as exc:
        tui.gagal(exc.message)


# Ubah field user yang diisi
def menu_ubah_user(service: UserService) -> None:
    user_id = tui.tanya("ID user:")
    if user_id is None:
        return
    try:
        user = service.get_user(user_id.strip())
    except UserError as exc:
        tui.gagal(exc.message)
        return

    role = Role(user["role"])
    tui.judul(f"Ubah Data · {user['email']}")
    data = {}
    for field in ROLE_FIELDS[role]:
        lama = user["profile"][field]
        baru = tui.tanya(f"{LABELS[role][field]}:", default=lama)
        if baru is None:
            return
        baru = baru.strip()
        if baru and baru != lama:
            data[field] = baru
    email = tui.tanya("Email:", default=user["email"])
    if email is None:
        return
    email = email.strip()
    if email and email != user["email"]:
        data["email"] = email

    if not data:
        tui.info("Tidak ada perubahan.")
        return

    try:
        updated = service.update_user(user_id.strip(), data)
    except UserError as exc:
        tui.gagal(exc.message)
        return
    tui.ok("Data user berhasil diperbarui.")
    tampilkan_user(updated)


# Hapus user setelah konfirmasi
def menu_hapus_user(service: UserService) -> None:
    user_id = tui.tanya("ID user:")
    if user_id is None:
        return
    try:
        user = service.get_user(user_id.strip())
    except UserError as exc:
        tui.gagal(exc.message)
        return

    tui.judul("Hapus User")
    tui.info(f"Akan menghapus: {user['email']} ({user['role']})")
    if not tui.konfirmasi("Yakin hapus user ini?", default=False):
        tui.info("Penghapusan dibatalkan.")
        return

    try:
        service.delete_user(user_id.strip())
    except UserError as exc:
        tui.gagal(exc.message)
        return
    tui.ok("User berhasil dihapus.")


# Tampilkan menu lalu jalankan pilihan
def menu(service: UserService) -> bool:
    pilih = tui.pilih("Pilih aksi:", AKSI)
    if pilih is None or pilih == "Kembali":
        return False
    if pilih == "Registrasi Mahasiswa":
        jalankan_registrasi("Registrasi Mahasiswa", FORM_MAHASISWA,
                            service.register_mahasiswa)
    elif pilih == "Registrasi Tenant":
        jalankan_registrasi("Registrasi Tenant", FORM_TENANT,
                            service.register_tenant)
    elif pilih == "Lihat semua user":
        try:
            menu_daftar_user(service)
        except UserError as exc:
            tui.gagal(exc.message)
    elif pilih == "Lihat detail user":
        menu_lihat_user(service)
    elif pilih == "Ubah data user":
        menu_ubah_user(service)
    elif pilih == "Hapus user":
        menu_hapus_user(service)
    return True


# Siapkan service lalu jalankan menu
def run() -> None:
    service = UserService(UserRepository("data/users.json"))
    tui.banner(JUDUL, "Kelola data mahasiswa dan tenant")
    try:
        while menu(service):
            pass
    except (SystemExit, KeyboardInterrupt, EOFError):
        pass
    tui.info("Sampai jumpa!")
