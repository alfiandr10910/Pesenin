"""Bentuk data user. Satu model untuk dua peran, beda di `profile`."""
import uuid
from dataclasses import dataclass, asdict
from enum import Enum


class Role(str, Enum):
    MAHASISWA = "mahasiswa"
    TENANT = "tenant"


@dataclass
class User:
    id: str
    role: Role
    email: str
    password_hash: str
    profile: dict

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    def to_dict(self) -> dict:
        return asdict(self)

    def to_public(self) -> dict:
        data = asdict(self)
        data.pop("password_hash")
        data["role"] = self.role.value
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data["id"],
            role=Role(data["role"]),
            email=data["email"],
            password_hash=data["password_hash"],
            profile=data["profile"],
        )
