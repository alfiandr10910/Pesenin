import json
import os
from .models import Keranjang

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
KERANJANG_FILE = os.path.join(DATA_DIR, "keranjang.json")


# Memuat daftar keranjang dari file data
def load_keranjang() -> list[dict]:
    if not os.path.exists(KERANJANG_FILE):
        return []
    try:
        with open(KERANJANG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, dict):
        data = [data]
    return data if isinstance(data, list) else []


# Menyimpan daftar keranjang ke file data
def save_keranjang(keranjang: list[dict]) -> None:
    with open(KERANJANG_FILE, "w", encoding="utf-8") as f:
        json.dump(keranjang, f, indent=2, ensure_ascii=False)


# Mencari keranjang berdasarkan NIM
def find_keranjang(nim: str) -> dict | None:
    keranjangs = load_keranjang()
    for k in keranjangs:
        if k.get("nim") == nim:
            return k
    return None