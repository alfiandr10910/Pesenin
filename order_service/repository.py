import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ORDERS_FILE = os.path.join(BASE_DIR, "orders_data.json")


# Baca daftar pesanan dari file
def load_orders() -> list[dict]:
    if not os.path.exists(ORDERS_FILE):
        return []
    try:
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(data, dict):
        data = data.get("orders", [])
    return data if isinstance(data, list) else []


# Simpan daftar pesanan ke file
def save_orders(orders: list[dict]) -> None:
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, indent=2, ensure_ascii=False)


# Ubah nomor antrian menjadi angka urut
def _parse_queue(nomor: str) -> int:
    nomor = str(nomor or "")
    if len(nomor) == 4 and nomor[1] == "-" and nomor[0].isalpha() and nomor[2:].isdigit():
        return (ord(nomor[0].upper()) - ord("A")) * 99 + int(nomor[2:])
    return 0


# Buat nomor antrian berikutnya
def next_queue_id(orders: list[dict]) -> str:
    """Antrian Huruf-Angka2digit: A-01..A-99, B-01.."""
    max_n = 0
    for o in orders:
        n = _parse_queue(o.get("nomor_pesanan") or o.get("id_pesanan") or o.get("id"))
        if n > max_n:
            max_n = n
    n = max_n + 1
    letter = chr(ord("A") + (n - 1) // 99)
    num = (n - 1) % 99 + 1
    return f"{letter}-{num:02d}"
