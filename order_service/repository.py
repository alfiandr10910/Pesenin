import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
ORDERS_FILE = os.path.join(DATA_DIR, "orders_data.json")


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


# Buat nomor antrian berikutnya untuk satu tenant
def next_queue_id(orders: list[dict], id_tenant: str) -> str:
    # Nomor antrian = kode tenant + urutan pesanan tenant itu
    pola = re.compile(rf"^{re.escape(id_tenant)}-(\d+)$")
    max_n = 0
    for o in orders:
        nomor = o.get("nomor_pesanan") or o.get("id_pesanan") or ""
        cocok = pola.match(str(nomor))
        if cocok:
            max_n = max(max_n, int(cocok.group(1)))
    return f"{id_tenant}-{max_n + 1:02d}"
