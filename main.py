import importlib
import re
from pathlib import Path

import questionary
import tui
from akses import AuthError
from auth_service.service import auth_service_default
from user_service.errors import UserError, ValidationError
from user_service.service import user_service_default

BASE_DIR = Path(__file__).parent
services_pattern = re.compile(r"^.+_service$")

SERVIS = ("menu_service", "order_service", "user_service", "cart_service", "rating_service", "ulasan_service")
FORM = {
    "mahasiswa": [("nim", "NIM"), ("nama_lengkap", "Nama lengkap"),
                  ("nomor_telepon", "Nomor telepon")],
    "tenant": [("nama_toko", "Nama toko/kantin"), ("nama_pemilik", "Nama pemilik"),
               ("nomor_kontak", "Nomor kontak"), ("deskripsi_toko", "Deskripsi toko")],
}


# Ambil nama service yang boleh dibuka pengguna
def daftar_service() -> list[str]:
    return sorted(
        item.name
        for item in BASE_DIR.iterdir()
        if item.is_dir() and services_pattern.match(item.name)
        and item.name in SERVIS
    )


# Metadata tampilan service dari modulnya; fallback bila tidak dideklarasikan
def metadata(service: str) -> dict:
    module = None
    try:
        module = importlib.import_module(f"{service}.main")
    except Exception:
        pass
    default = service.removesuffix("_service").replace("_", " ").title()
    return {
        "judul": getattr(module, "JUDUL", None) or default,
        "kategori": getattr(module, "KATEGORI", "Lainnya"),
        "peran": getattr(module, "PERAN", None),
    }


# Ambil judul tampilan dari service
def nama_tampil(service: str) -> str:
    return metadata(service)["judul"]


# Susun pilihan layanan: disaring sesuai role, dikelompokkan per kategori
def pilihan_service(role: str) -> list:
    meta = [(s, metadata(s)) for s in daftar_service()]
    boleh = [(s, m) for s, m in meta if m["peran"] is None or role in m["peran"]]
    pilihan = []
    for kategori in sorted({m["kategori"] for _, m in boleh}):
        pilihan.append(questionary.Separator(f"{kategori}"))
        pilihan += [questionary.Choice(m["judul"], value=s)
                    for s, m in boleh if m["kategori"] == kategori]
    return pilihan


# Daftarkan akun mahasiswa atau tenant
def daftar(service) -> None:
    role = tui.pilih("Daftar sebagai:", [
        tui.opsi("Mahasiswa", "pembeli, pakai NIM"),
        tui.opsi("Tenant", "penjual, punya toko"),
    ])
    if role is None:
        return
    role = role.lower()
    fields = [(field, label, "teks") for field, label in FORM[role]]
    fields += [("email", "Email", "teks"),
               ("password", "Password (minimal 6 karakter)", "sandi")]
    data = tui.form(fields, lambda isi: service.periksa_registrasi(role, isi))
    if data is None:
        return
    try:
        if role == "mahasiswa":
            user = service.register_mahasiswa(data)
        else:
            user = service.register_tenant(data)
    except UserError as exc:
        tui.gagal(exc.message)
        return
    tui.ok(f"Akun {user['email']} berhasil dibuat. Silakan login.")


# Minta email dan password lalu cocokkan, terbitkan token sesi
def login(service):
    email = tui.tanya("Email:")
    if email is None:
        return None
    password = tui.sandi("Password:")
    if password is None:
        return None
    try:
        actor = service.authenticate({"email": email.strip(), "password": password})
    except ValidationError as exc:
        tui.gagal(exc.errors.get("login", "Email atau password salah"))
        return None
    except UserError as exc:
        tui.gagal(exc.message)
        return None
    token = auth_service_default().set(
        {"user_id": actor["id"], "role": actor["role"]})
    return {**actor, "token": token["access_token"]}


# Jalankan service yang dipilih dengan sesi bertoken
def buka(service: str, sesi: dict) -> None:
    try:
        module = importlib.import_module(f"{service}.main")
        module.run(sesi)
    except AuthError:
        raise
    except (KeyboardInterrupt, EOFError):
        pass
    except Exception as exc:
        tui.gagal(f"{nama_tampil(service)} berhenti: {exc}")


# Tampilkan menu service setelah login
def sesi(sesi: dict) -> None:
    pilihan = pilihan_service(sesi.get("role", ""))
    if not pilihan:
        tui.gagal("Tidak ada menu yang tersedia untuk akun ini.")
        return
    pilihan += [questionary.Separator(), "Logout"]
    try:
        while True:
            service = tui.pilih("Pilih layanan:", pilihan)
            if service in (None, "Logout"):
                return
            try:
                buka(service, sesi)
            except AuthError as exc:
                tui.gagal(str(exc))
                return
    except (KeyboardInterrupt, EOFError):
        pass


# Alur utama login, daftar, dan pilih service
def main() -> None:
    service = user_service_default()
    tui.banner("P E S E N I N", "Sistem pemesanan take away kantin")
    pilihan = [tui.opsi("Login", "masuk ke akun", value="login"),
               tui.opsi("Daftar", "buat akun baru", value="daftar"),
               questionary.Separator(), "Keluar"]
    try:
        while True:
            aksi = tui.pilih("Selamat datang - pilih aksi:", pilihan)
            if aksi in (None, "Keluar"):
                break
            if aksi == "daftar":
                daftar(service)
                continue
            actor = login(service)
            if actor:
                nama = actor["profile"].get("nama_lengkap") or actor["profile"].get("nama_toko", "")
                tui.ok(f"Selamat datang, {nama}")
                sesi(actor)
    except (KeyboardInterrupt, EOFError):
        pass
    tui.info("Sampai jumpa!")


if __name__ == "__main__":
    main()
