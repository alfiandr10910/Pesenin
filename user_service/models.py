"""Bentuk data profil pengguna. Satu model untuk dua peran, beda di `profile`."""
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
class UserProfile:
    id: str
    role: Role
    profile: dict

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    def to_dict(self) -> dict:
        return asdict(self)

    def to_public(self) -> dict:
        return {
            "id": self.id,
            "role": self.role.value,
            "profile": self.profile,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "UserProfile":
        return cls(
            id=data["id"],
            role=Role(data["role"]),
            profile=data["profile"],
        )
