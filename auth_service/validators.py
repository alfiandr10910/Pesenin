import re

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^(\+62|62|0)8\d{7,12}$")
NIM_RE = re.compile(r"^\d{7}$")


def _wajib(data: dict, field: str, errors: dict, label: str) -> str:
    value = str(data.get(field, "")).strip()
    if not value:
        errors[field] = f"{label} wajib diisi"
    return value


def _cek_umum(data: dict, errors: dict) -> None:
    email = _wajib(data, "email", errors, "Email")
    if email and not EMAIL_RE.match(email):
        errors["email"] = "Format email tidak valid"

    password = str(data.get("password", ""))
    if not password:
        errors["password"] = "Password wajib diisi"
    elif len(password) < 8:
        errors["password"] = "Password minimal 8 karakter"
    elif not (any(c.isalpha() for c in password) and any(c.isdigit() for c in password)):
        errors["password"] = "Password harus mengandung huruf dan angka"


def validate_mahasiswa(data: dict) -> dict:
    errors: dict = {}
    nim = _wajib(data, "nim", errors, "NIM")
    if nim and not NIM_RE.match(nim):
        errors["nim"] = "NIM harus 7 digit angka"
    _wajib(data, "nama_lengkap", errors, "Nama lengkap")
    telp = _wajib(data, "nomor_telepon", errors, "Nomor telepon")
    if telp and not PHONE_RE.match(telp):
        errors["nomor_telepon"] = "Nomor telepon tidak valid (contoh: 081234567890)"
    _cek_umum(data, errors)
    return errors


def validate_tenant(data: dict) -> dict:
    errors: dict = {}
    _wajib(data, "nama_toko", errors, "Nama toko/kantin")
    _wajib(data, "nama_pemilik", errors, "Nama pemilik")
    kontak = _wajib(data, "nomor_kontak", errors, "Nomor kontak")
    if kontak and not PHONE_RE.match(kontak):
        errors["nomor_kontak"] = "Nomor kontak tidak valid (contoh: 081234567890)"
    _wajib(data, "deskripsi_toko", errors, "Deskripsi toko")
    _cek_umum(data, errors)
    return errors
