import json
import os

from .errors import DuplicateError
from .models import User


class UserRepository:
    def __init__(self, path: str = "data/users.json"):
        self.path = path 
        self._users: dict[str, User] = {}
        self._load()

    def _load(self) -> None:
        if self.path and os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for item in json.load(f):
                    user = User.from_dict(item)
                    self._users[user.id] = user

    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([u.to_dict() for u in self._users.values()], f, indent=2, ensure_ascii=False)

    def add(self, user: User) -> None:
        if self.get_by_email(user.email):
            raise DuplicateError("Email sudah terdaftar")
        nim = user.profile.get("nim")
        if nim and self.get_by_nim(nim):
            raise DuplicateError("NIM sudah terdaftar")
        self._users[user.id] = user
        self._save()

    def get_by_id(self, user_id: str) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email), None)

    def get_by_nim(self, nim: str) -> User | None:
        return next((u for u in self._users.values() if u.profile.get("nim") == nim), None)
