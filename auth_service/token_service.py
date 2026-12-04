import base64
import hashlib
import hmac
import json
import os
import secrets
import time

from .errors import TokenError


def _b64e(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def _b64d(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


class TokenService:
    def __init__(self, secret: str | None = None, ttl_seconds: int = 3600):
        secret = secret or os.environ.get("PESENIN_SECRET")
        self._secret = secret.encode() if secret else secrets.token_bytes(32)
        self.ttl_seconds = ttl_seconds

    def _sign(self, payload_b64: str) -> str:
        sig = hmac.new(self._secret, payload_b64.encode(), hashlib.sha256).digest()
        return _b64e(sig)

    def create(self, user_id: str, role: str) -> str:
        now = int(time.time())
        payload = {"sub": user_id, "role": role, "iat": now, "exp": now + self.ttl_seconds}
        payload_b64 = _b64e(json.dumps(payload, separators=(",", ":")).encode())
        return f"{payload_b64}.{self._sign(payload_b64)}"

    def verify(self, token: str) -> dict:
        try:
            payload_b64, signature = token.split(".")
        except (ValueError, AttributeError):
            raise TokenError("Format token tidak valid")

        if not hmac.compare_digest(self._sign(payload_b64), signature):
            raise TokenError("Token tidak valid")

        try:
            claims = json.loads(_b64d(payload_b64))
        except (ValueError, TypeError):
            raise TokenError("Isi token rusak")

        if claims.get("exp", 0) < time.time():
            raise TokenError("Token sudah kedaluwarsa, silakan login lagi")
        return claims
