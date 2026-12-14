import json
import os
from .models import Ulasan

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
ULASAN_FILE = os.path.join(DATA_DIR, "ulasan.json")


# Memuat daftar ulasan dari file data
def load_ulasan() -> list[dict]:
    if not os.path.exists(ULASAN_FILE):
        return []
    try:
        with open(ULASAN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, dict):
        data = [data]
    return data if isinstance(data, list) else []


# Menyimpan daftar ulasan ke file data
def save_ulasan(ulasan: list) -> None:
    # Convert Pydantic model objects to dicts
    ulasan_dicts = [item.model_dump() if hasattr(item, 'model_dump') else item for item in ulasan]
    with open(ULASAN_FILE, "w", encoding="utf-8") as f:
        json.dump(ulasan_dicts, f, indent=2, ensure_ascii=False)