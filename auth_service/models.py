"""Model kredensial autentikasi. Validasi input ditangani user_service."""
import uuid

from pydantic import BaseModel


class Credential(BaseModel):
    id: str
    email: str
    password_hash: str

    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    def to_dict(self) -> dict:
        return self.model_dump(mode="json")

    def to_public(self) -> dict:
        return {"id": self.id, "email": self.email}

    @classmethod
    def from_dict(cls, data: dict) -> "Credential":
        return cls(**data)
