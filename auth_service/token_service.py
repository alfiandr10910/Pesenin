import os
import secrets
import time

import jwt
from jwt import InvalidTokenError, ExpiredSignatureError

class TokenService:
    def __init__(self, secret: str | None = None, ttl_seconds: int = 3600):
        secret = secret or os.environ.get("PESENIN_SECRET")
        self._secret = secret or secrets.token_hex(32)
        self.ttl_seconds = ttl_seconds

    def create(self, user_id: str) -> str:
        sekarang = int(time.time())
        isi = {
            "sub": user_id,
            "iat": sekarang,
            "exp": sekarang + self.ttl_seconds,
        }
        return jwt.encode(isi, self._secret, algorithm="HS256")

    def verify(self, token: str) -> dict:
        try:
            return jwt.decode(token, self._secret, algorithms=["HS256"])
        except jwt.ExpiredSignatureError:
            raise ExpiredSignatureError("Token sudah kedaluwarsa, silakan login ulang")
        except jwt.InvalidTokenError:
            raise InvalidTokenError("Token tidak valid")
        except Exception as e:
            raise Exception(f"Terjadi kesalahan saat memverifikasi token: {str(e)}")
