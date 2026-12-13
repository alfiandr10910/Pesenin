import hashlib
import hmac
import secrets

ITERASI = 100_000


# Buat hash password dengan salt acak
def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERASI
    )
    return f"{salt}${digest.hex()}"


# Cocokkan password dengan hash tersimpan
def cek_password(password: str, tersimpan: str) -> bool:
    try:
        salt, digest = tersimpan.split("$", 1)
        hasil = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt), ITERASI
        )
        return hmac.compare_digest(hasil.hex(), digest)
    except (AttributeError, ValueError):
        return False


# Pastikan password memenuhi syarat minimal
def validasi_password(password: str) -> None:
    if not password or len(password) < 6:
        raise ValueError("Password minimal 6 karakter")
