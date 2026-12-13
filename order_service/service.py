from datetime import datetime
from .models import Order
from . import repository


# Ambil semua pesanan
def list_orders() -> list[dict]:
    return repository.load_orders()


# Ambil id dari dict dengan beberapa nama kunci
def _ambil_id(item, *keys):
    if isinstance(item, dict):
        for k in keys:
            if k in item:
                return item[k]
    return item


# Validasi data lalu simpan pesanan baru
def create_order(data: dict, menus: list[dict], tenants: list, mahasiswas: list) -> dict:
    """Buat order.

    data: dict {id_tenant, nim, menu_id, qty}
    menus/tenants/mahasiswas: data referensi (list dict/str) untuk validasi keberadaan.
    """
    menu_id = int(data.get("menu_id", 0))
    qty = int(data.get("qty", 0))
    id_tenant = str(data.get("id_tenant", "")).strip()
    nim = str(data.get("nim", "")).strip()

    tenant_ids = {str(_ambil_id(t, "id_tenant", "id")) for t in (tenants or [])}
    if id_tenant not in tenant_ids:
        raise ValueError(f"id_tenant '{id_tenant}' tidak ditemukan")

    nims = {str(_ambil_id(m, "nim", "id")) for m in (mahasiswas or [])}
    if nim not in nims:
        raise ValueError(f"nim '{nim}' tidak ditemukan")

    menu = next((m for m in (menus or []) if str(m.get("id_menu", m.get("id"))) == str(menu_id)), None)
    if menu is None:
        raise ValueError(f"menu_id {menu_id} tidak ditemukan")

    orders = repository.load_orders()
    nomor = repository.next_queue_id(orders)
    order = Order(
        id_pesanan=nomor,
        nomor_pesanan=nomor,
        id_tenant=id_tenant,
        nim=nim,
        menu_id=menu_id,
        qty=qty,
        status_pesanan="Dibuat",
        total_harga=int(menu.get("harga", 0)) * qty,
    )
    record = order.model_dump()
    record["waktu"] = datetime.now().isoformat(timespec="seconds")
    record["nama_menu"] = str(menu.get("nama_menu", menu.get("nama", "")))
    orders.append(record)
    repository.save_orders(orders)
    return record
