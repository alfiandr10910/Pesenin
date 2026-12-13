from datetime import datetime

from akses import butuh_login, butuh_role
from .models import Order
from . import repository

STATUS_VALID = ("Dibuat", "Diterima", "Ditolak", "Selesai")


# Ambil service user untuk validasi tenant dan mahasiswa
def _users():
    from user_service.service import user_service_default
    return user_service_default()


# Ambil daftar menu dari service menu
def _menus() -> list[dict]:
    from menu_service.service import baca_menu
    return baca_menu()


# Ambil menu untuk ditampilkan
def list_menu() -> list[dict]:
    return _menus()


# Ambil referensi menu, tenant, dan mahasiswa dari service lain
def _referensi():
    menus = _menus()
    users = [{**u, **u.get("profile", {})} for u in _users().list_users()]
    tenants = [u for u in users if u["role"] == "tenant"]
    mahasiswas = [u for u in users if u["role"] == "mahasiswa"]
    return menus, tenants, mahasiswas


# Ambil pesanan yang boleh dilihat aktor
def list_orders(actor: dict | None = None) -> list[dict]:
    butuh_login(actor)
    orders = repository.load_orders()
    if actor["role"] == "tenant":
        return [o for o in orders if o.get("id_tenant") == actor["id"]]
    nim = str(actor.get("profile", {}).get("nim", ""))
    return [o for o in orders if o.get("nim") == nim]


# Ambil id dari dict dengan beberapa nama kunci
def _ambil_id(item, *keys):
    if isinstance(item, dict):
        for k in keys:
            if k in item:
                return item[k]
    return item


# Kunci unik antrian: id, nomor, nim, dan tenant
def _kunci_unik(order: dict) -> tuple:
    return (order.get("id_pesanan"), order.get("nomor_pesanan"),
            order.get("nim"), order.get("id_tenant"))


# Periksa isian pesanan tanpa menyimpan
def periksa_pesanan(data: dict, actor: dict | None = None, menus=None,
                    tenants=None, mahasiswas=None) -> dict:
    butuh_role(actor, "mahasiswa")
    errors = {}
    try:
        menu_id = int(data.get("menu_id"))
    except (TypeError, ValueError):
        errors["menu_id"] = "Menu ID harus angka"
        menu_id = None
    try:
        qty = int(data.get("qty"))
        if qty <= 0:
            errors["qty"] = "Jumlah pesanan harus lebih dari 0"
    except (TypeError, ValueError):
        errors["qty"] = "Jumlah pesanan harus angka"

    if menus is None or tenants is None or mahasiswas is None:
        menus, tenants, mahasiswas = _referensi()
    if menu_id is not None:
        menu = next((m for m in (menus or [])
                     if str(m.get("id_menu", m.get("id"))) == str(menu_id)), None)
        if menu is None:
            errors["menu_id"] = "Menu tidak ditemukan"
        else:
            id_tenant = str(menu.get("id_tenant", "")).strip()
            tenant_ids = {str(_ambil_id(t, "id_tenant", "id")) for t in (tenants or [])}
            if not id_tenant or id_tenant not in tenant_ids:
                errors["menu_id"] = "Tenant menu tidak ditemukan"
    return errors


# Validasi data lalu simpan pesanan baru
# Nomor antrian unik per tenant: kode tenant + urutan pesanan tenant itu
def create_order(data: dict, actor: dict | None = None, menus=None,
                 tenants=None, mahasiswas=None) -> dict:
    butuh_role(actor, "mahasiswa")
    if menus is None or tenants is None or mahasiswas is None:
        menus, tenants, mahasiswas = _referensi()

    menu_id = int(data.get("menu_id", 0))
    qty = int(data.get("qty", 0))
    if qty <= 0:
        raise ValueError("Jumlah pesanan harus lebih dari 0")

    menu = next((m for m in (menus or [])
                 if str(m.get("id_menu", m.get("id"))) == str(menu_id)), None)
    if menu is None:
        raise ValueError(f"menu_id {menu_id} tidak ditemukan")

    id_tenant = str(menu.get("id_tenant", "")).strip()
    tenant_ids = {str(_ambil_id(t, "id_tenant", "id")) for t in (tenants or [])}
    if not id_tenant or id_tenant not in tenant_ids:
        raise ValueError("Tenant menu tidak ditemukan")

    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    nims = {str(_ambil_id(m, "nim", "id")) for m in (mahasiswas or [])}
    if not nim or nim not in nims:
        raise ValueError("NIM mahasiswa tidak ditemukan")

    orders = repository.load_orders()
    nomor = repository.next_queue_id(orders, id_tenant)
    if any(_kunci_unik(o) == (nomor, nomor, nim, id_tenant) for o in orders):
        raise ValueError("Nomor antrian sudah dipakai")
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


# Ubah status pesanan milik tenant yang login
def ubah_status(nomor: str, status: str, actor: dict | None = None) -> dict:
    butuh_role(actor, "tenant")
    nomor = str(nomor).strip()
    if status not in STATUS_VALID:
        raise ValueError(f"Status harus salah satu: {', '.join(STATUS_VALID)}")
    orders = repository.load_orders()
    for order in orders:
        if nomor in (order.get("nomor_pesanan"), order.get("id_pesanan")):
            if order.get("id_tenant") != actor["id"]:
                raise PermissionError("Pesanan ini bukan milik tenant Anda")
            order["status_pesanan"] = status
            repository.save_orders(orders)
            return order
    raise ValueError("Pesanan tidak ditemukan")


# Terima pesanan milik tenant yang login
def terima_pesanan(nomor: str, actor: dict | None = None) -> dict:
    return ubah_status(nomor, "Diterima", actor)


# Tolak pesanan milik tenant yang login
def tolak_pesanan(nomor: str, actor: dict | None = None) -> dict:
    return ubah_status(nomor, "Ditolak", actor)
