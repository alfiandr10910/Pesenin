import json
import os
from .models import Rating

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
RATING_FILE = os.path.join(DATA_DIR, "rating.json")


# Memuat daftar rating dari file data
def load_rating() -> list[dict]:
    if not os.path.exists(RATING_FILE):
        return []
    try:
        with open(RATING_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, dict):
        data = [data]
    return data if isinstance(data, list) else []


# Menyimpan daftar rating ke file data
def save_rating(rating: list[dict]) -> None:
    with open(RATING_FILE, "w", encoding="utf-8") as f:
        json.dump(rating, f, indent=2, ensure_ascii=False)


# Mencari rating berdasarkan id_pesanan, nim, dan id_menu
def find_rating_by_order_menu(id_pesanan: str, nim: str, id_menu: int) -> dict | None:
    ratings = load_rating()
    for r in ratings:
        if r.get("id_pesanan") == id_pesanan and r.get("nim") == nim and r.get("id_menu") == id_menu:
            return r
    return None