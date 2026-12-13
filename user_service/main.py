import tui
from akses import butuh_login
from .errors import UserError, ValidationError
from .models import LABELS, ROLE_FIELDS, Role
from .service import user_service_default

JUDUL = "Profil Saya"
KATEGORI = "Profil & Akun"
PERAN = ("mahasiswa", "tenant")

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


# Tampilkan detail satu user
def tampilkan_user(user: dict) -> None:
    tui.judul(f"Profil - {user['role']}")
    tui.info(f"Email : {user['email']}")
    for key, value in user["profile"].items():
        tui.info(f"{key.replace('_', ' ').title():<14}: {value}")


# Tampilkan profil milik aktor
def lihat_profil(service, actor: dict) -> None:
    try:
        tampilkan_user(service.get_user(actor["id"], actor))
    except (UserError, PermissionError) as exc:
        tui.gagal(getattr(exc, "message", str(exc)))


# Ubah profil milik aktor
def ubah_profil(service, actor: dict) -> None:
    try:
        user = service.get_user(actor["id"], actor)
    except (UserError, PermissionError) as exc:
        tui.gagal(getattr(exc, "message", str(exc)))
        return

    role = Role(user["role"])
    fields = [(field, LABELS[role][field], "teks") for field in ROLE_FIELDS[role]]
    fields += [("email", "Email", "teks"),
               ("password", "Password baru (kosongkan jika tetap)", "sandi")]
    awal = {**user["profile"], "email": user["email"], "password": ""}
    data = tui.form(fields, lambda isi: service.periksa_update(actor["id"], isi, actor), awal)
    if data is None:
        return

    try:
        updated = service.update_user(actor["id"], data, actor)
    except ValidationError as exc:
        tui.gagal("Data belum valid:")
        for pesan in exc.errors.values():
            tui.info(pesan)
        return
    except (UserError, PermissionError) as exc:
        tui.gagal(getattr(exc, "message", str(exc)))
        return
    tui.ok("Profil berhasil diperbarui.")
    tampilkan_user(updated)


# Tampilkan menu profil lalu jalankan pilihan
def menu(service, actor: dict) -> bool:
    pilih = tui.pilih("Profil - pilih aksi:", [
        tui.opsi("Lihat profil saya", "data akunmu"),
        tui.opsi("Ubah profil saya", "perbarui data akun"),
        tui.opsi("Kembali"),
    ])
    if pilih is None or pilih == "Kembali":
        return False
    if pilih == "Lihat profil saya":
        lihat_profil(service, actor)
    elif pilih == "Ubah profil saya":
        ubah_profil(service, actor)
    return True


# Jalankan menu profil untuk aktor yang login
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    service = user_service_default()
    tui.banner(JUDUL, "Lihat dan ubah profil sendiri")
    try:
        while menu(service, actor):
            pass
    except (KeyboardInterrupt, EOFError):
        pass
