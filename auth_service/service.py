import os
import secrets
import time

import jwt

from .models import Credential
from .repository import CredentialRepository
from .security import hash_password, verify_password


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
            raise jwt.ExpiredSignatureError("Token sudah kedaluwarsa, silakan login ulang")
        except jwt.InvalidTokenError:
            raise jwt.InvalidTokenError("Token tidak valid")
        except Exception as e:
            raise Exception(f"Terjadi kesalahan saat memverifikasi token: {str(e)}")


class AuthService:
    def __init__(
        self,
        repo: CredentialRepository,
        tokens: TokenService | None = None,
    ):
        self.repo = repo
        self.tokens = tokens or TokenService()

    def register(self, data: dict) -> dict:
        credential = Credential(
            id=Credential.new_id(),
            email=str(data["email"]).strip().lower(),
            password_hash=hash_password(data["password"]),
        )
        self.repo.add(credential)
        return credential.to_public()

    def login(self, data: dict) -> dict | None:
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        credential = self.repo.get_by_email(email)
        if credential is None or not verify_password(password, credential.password_hash):
            return None
        token = self.tokens.create(credential.id)
        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": self.tokens.ttl_seconds,
            "user": credential.to_public(),
        }

    def authenticate(self, token: str) -> dict:
        claims = self.tokens.verify(token)
        if self.repo.get_by_id(claims["sub"]) is None:
            raise jwt.InvalidTokenError("Akun untuk token ini sudah tidak ada")
        return claims

    def get_identity(self, token: str) -> dict:
        claims = self.authenticate(token)
        return self.repo.get_by_id(claims["sub"]).to_public()
