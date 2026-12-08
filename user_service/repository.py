import json
import os

from .errors import DuplicateError
from .models import UserProfile


class UserProfileRepository:
    def __init__(self, path: str | None = "data/users.json"):
        self.path = path
        self._profiles: dict[str, UserProfile] = {}
        self._load()

    def _load(self) -> None:
        if self.path and os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                for item in json.load(f):
                    user = UserProfile.from_dict(item)
                    self._profiles[user.id] = user

    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(
                [u.to_dict() for u in self._profiles.values()],
                f,
                indent=2,
                ensure_ascii=False,
            )

    def add(self, user: UserProfile) -> None:
        if user.id in self._profiles:
            raise DuplicateError("ID pengguna sudah terdaftar")
        nim = user.profile.get("nim")
        if nim and self.get_by_nim(nim):
            raise DuplicateError("NIM sudah terdaftar")
        self._profiles[user.id] = user
        self._save()

    def get_by_id(self, user_id: str) -> UserProfile | None:
        return self._profiles.get(user_id)

    def get_by_nim(self, nim: str) -> UserProfile | None:
        return next(
            (u for u in self._profiles.values() if u.profile.get("nim") == nim),
            None,
        )
