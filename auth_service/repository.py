import json
import os

from .errors import DuplicateError
from .models import Credential


class CredentialRepository:
    def __init__(self, path: str | None = "data/credentials.json"):
        self.path = path
        self._credentials: dict[str, Credential] = {}
        self._load()

    def _load(self) -> None:
        if self.path and os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for item in json.load(f):
                    credential = Credential.from_dict(item)
                    self._credentials[credential.id] = credential

    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(
                [c.to_dict() for c in self._credentials.values()],
                f,
                indent=2,
                ensure_ascii=False,
            )

    def add(self, credential: Credential) -> None:
        if self.get_by_email(credential.email):
            raise DuplicateError("Email sudah terdaftar")
        self._credentials[credential.id] = credential
        self._save()

    def get_by_id(self, user_id: str) -> Credential | None:
        return self._credentials.get(user_id)

    def get_by_email(self, email: str) -> Credential | None:
        return next(
            (c for c in self._credentials.values() if c.email == email),
            None,
        )
