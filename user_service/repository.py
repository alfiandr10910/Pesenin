import json
import os

from .errors import DuplicateError
from .models import Role, User


class UserRepository:
    def __init__(self, path: str | None = "data/users.json"):
        self.path = path
        self._users: dict[str, User] = {}
        self._load()

    def _load(self) -> None:
        if self.path and os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for item in json.load(f):
                    user = User.from_record(item)
                    self._users[user.id] = user

    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([u.model_dump(mode="json") for u in self._users.values()],
                      f, indent=2, ensure_ascii=False)

    def _cek_duplikat(self, user: User) -> None:
        email_lain = self.get_by_email(user.email)
        if email_lain and email_lain.id != user.id:
            raise DuplicateError("Email sudah terdaftar")
        nim = user.profile.get("nim")
        if nim:
            nim_lain = self.get_by_nim(nim)
            if nim_lain and nim_lain.id != user.id:
                raise DuplicateError("NIM sudah terdaftar")

    def add(self, user: User) -> None:
        self._cek_duplikat(user)
        self._users[user.id] = user
        self._save()

    def update(self, user: User) -> None:
        self._cek_duplikat(user)
        self._users[user.id] = user
        self._save()

    def delete(self, user_id: str) -> User | None:
        user = self._users.pop(user_id, None)
        if user is not None:
            self._save()
        return user

    def get_by_id(self, user_id: str) -> User | None:
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email), None)

    def get_by_nim(self, nim: str) -> User | None:
        return next((u for u in self._users.values()
                     if u.profile.get("nim") == nim), None)

    def list_all(self, role: Role | None = None) -> list[User]:
        users = list(self._users.values())
        if role is not None:
            users = [u for u in users if u.role == role]
        return sorted(users, key=lambda u: u.email)
