import os
import secrets
import time
from pathlib import Path

import jwt

from .repository import TokenRepository


class AuthService:
    # Siapkan service dengan repository dan secret
    def __init__(
        self,
        repo: TokenRepository,
        secret: str | None = None,
        ttl_seconds: int = 3600,
    ):
        self.repo = repo
        self._secret = secret or os.environ.get("PESENIN_SECRET") or secrets.token_hex(32)
        self.ttl_seconds = ttl_seconds

    # Terbitkan token untuk user lalu simpan
    def set(self, data: dict) -> dict:
        user_id = str(data.get("user_id", "")).strip()
        if not user_id:
            raise ValueError("User ID wajib diisi")
        role = str(data.get("role", "")).strip()
        token = self._create(user_id, role)
        self.repo.set(token)
        return {
            "access_token": token,
            "expires_in": self.ttl_seconds,
            "user_id": user_id,
            "role": role,
        }

    # Ambil token aktif
    def get(self) -> str | None:
        return self.repo.get()

    # Validasi token dan pastikan masih terdaftar
    def verify(self, token: str) -> dict:
        token = token.strip()
        claims = self._decode(token)
        if self.repo.get() != token:
            raise jwt.InvalidTokenError("Token tidak terdaftar")
        return claims

    # Buat token JWT baru
    def _create(self, user_id: str, role: str = "") -> str:
        sekarang = int(time.time())
        isi = {
            "sub": user_id,
            "role": role,
            "iat": sekarang,
            "exp": sekarang + self.ttl_seconds,
        }
        return jwt.encode(isi, self._secret, algorithm="HS256")

    # Baca isi token dan ubah pesan error
    def _decode(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise jwt.ExpiredSignatureError("Token sudah kedaluwarsa, silakan login ulang")
        except jwt.InvalidTokenError:
            raise jwt.InvalidTokenError("Token tidak valid")


# Ambil atau buat secret tetap agar token tetap valid antar proses
def _secret(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    path.parent.mkdir(parents=True, exist_ok=True)
    value = secrets.token_hex(32)
    path.write_text(value, encoding="utf-8")
    return value


# Buat auth service dengan penyimpanan token bawaan
def auth_service_default(ttl_seconds: int | None = None) -> AuthService:
    root = Path(__file__).resolve().parent.parent
    secret = os.environ.get("PESENIN_SECRET") or _secret(root / "data" / "auth_secret.txt")
    ttl = ttl_seconds or int(os.environ.get("PESENIN_TOKEN_TTL", "3600"))
    return AuthService(TokenRepository(str(root / "data" / "credentials.json")),
                       secret=secret, ttl_seconds=ttl)
