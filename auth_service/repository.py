import json
import os

from .models import Token

DEFAULT_PATH = "data/credentials.json"
HEADER_KEY = "token"


class TokenRepository:
    # Siapkan repository dan muat token tersimpan
    def __init__(self, path: str | None = DEFAULT_PATH):
        self.path = path
        self._token: str | None = None
        self._load()

    # Baca token dari file (format JSON {"token": "..."} atau teks "token: ...")
    def _load(self) -> None:
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and HEADER_KEY in data and data[HEADER_KEY]:
                self._token = Token(token=data[HEADER_KEY]).token
                return
        except (json.JSONDecodeError, ValueError):
            pass
        # Fallback: format teks "token: ..."
        with open(self.path, encoding="utf-8") as f:
            for line in f:
                key, sep, value = line.partition(":")
                if sep and key.strip() == HEADER_KEY and value.strip():
                    self._token = Token(token=value).token
                    break

    # Tulis token aktif ke file
    def _save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            if self._token is not None:
                json.dump({HEADER_KEY: self._token}, f, indent=2, ensure_ascii=False)
                f.write("\n")

    # Simpan token baru menggantikan yang lama
    def set(self, token: str) -> None:
        self._token = Token(token=token).token
        self._save()

    # Ambil token aktif
    def get(self) -> str | None:
        return self._token
