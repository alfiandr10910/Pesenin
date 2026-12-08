import os
import secrets
import time

import jwt

from .errors import TokenError


class TokenService:
    def __init__(self, secret: str | None = None, ttl_seconds: int = 3600):
        secret = secret or os.environ.get("PESENIN_SECRET")
        self._secret = secret or secrets.token_hex(32)
        self.ttl_seconds = ttl_seconds

    def create(self, user_id: str, role: str) -> str:
        """Bikin token (gelang tiket) setelah user berhasil login."""
        sekarang = int(time.time())
        isi = {
            "sub": user_id,
            "role": role,
            "iat": sekarang,
            "exp": sekarang + self.ttl_seconds,
        }
        return jwt.encode(isi, self._secret, algorithm="HS256")

    def verify(self, token: str) -> dict:
        """Periksa token. Kalau valid, kembalikan isinya. Kalau tidak, TokenError."""
        try:
            return jwt.decode(token, self._secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise TokenError("Token sudah kedaluwarsa, silakan login lagi")
        except jwt.InvalidTokenError:
            raise TokenError("Token tidak valid")
