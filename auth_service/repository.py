import os

from .models import Token

DEFAULT_PATH = "data/credentials.json"
HEADER_KEY = "token"


class TokenRepository:
    def __init__(self, path: str | None = DEFAULT_PATH):
        self.path = path
        self._token: str | None = None
        self._load()

    def _load(self) -> None:
        if not self.path or not os.path.exists(self.path):
            return
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                key, sep, value = line.partition(":")
                if sep and key.strip() == HEADER_KEY and value.strip():
                    self._token = Token(token=value).token

    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            if self._token is not None:
                f.write(f"{HEADER_KEY}: {self._token}\n")

    def set(self, token: str) -> None:
        self._token = Token(token=token).token
        self._save()

    def get(self) -> str | None:
        return self._token
