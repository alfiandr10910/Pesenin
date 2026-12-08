"""Data kredensial autentikasi.

Profil pengguna (nim, nama toko, dll) dikelola oleh user_service.
auth_service hanya menyimpan identitas login: email, password_hash, dan role.
"""
import uuid
from dataclasses import dataclass, asdict
from enum import Enum


class Role(str, Enum):
    MAHASISWA = "mahasiswa"
    TENANT = "tenant"

    @classmethod
    def values(cls) -> list[str]:
        return [role.value for role in cls]


@dataclass
class Credential:
    id: str
    role: Role
    email: str
    password_hash: str

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    def to_dict(self) -> dict:
        return asdict(self)

    def to_public(self) -> dict:
        return {
            "id": self.id,
            "role": self.role.value,
            "email": self.email,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Credential":
        return cls(
            id=data["id"],
            role=Role(data["role"]),
            email=data["email"],
            password_hash=data["password_hash"],
        )
