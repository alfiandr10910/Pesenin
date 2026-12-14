from datetime import datetime

from akses import butuh_login, butuh_role
from .models import Order, OrderItem
from . import repository

STATUS_VALID = ("disiapkan", "dimasak", "siap diambil", "ditolak", "selesai")

# Alur status yang diizinkan (state machine); di luar ini dianggap status akhir
TRANSISI = {
    "disiapkan": ("dimasak", "ditolak"),
    "dimasak": ("siap diambil", "ditolak"),
    "siap diambil": ("selesai", "ditolak"),
}


# Apakah pesanan masih bisa diubah statusnya
def bisa_ubah(order: dict) -> bool:
    return order.get("status_pesanan") in TRANSISI


# Status yang boleh dituju dari status pesanan saat ini
def status_berikutnya(nomor: str, actor: dict | None = None) -> list[str]:
    butuh_role(actor, "tenant")
    nomor = str(nomor).strip()
    for order in repository.load_orders():
        if nomor in (order.get("nomor_pesanan"), order.get("id_pesanan")):
            if order.get("id_tenant") != actor["id"]:
                raise PermissionError("Pesanan ini bukan milik tenant Anda")
            return list(TRANSISI.get(order.get("status_pesanan"), ()))
    raise ValueError("Pesanan tidak ditemukan")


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


# Cari menu dari daftar berdasarkan ID
def _menu_by_id(menus, menu_id) -> dict | None:
    return next((m for m in (menus or [])
                 if str(m.get("id_menu", m.get("id"))) == str(menu_id)), None)


# Ambil detail satu menu
def cari_menu(menu_id: int) -> dict | None:
    return _menu_by_id(_menus(), menu_id)


# Cek tenant pemilik menu ada di daftar tenant
def _tenant_valid(menu: dict, tenants) -> str | None:
    id_tenant = str(menu.get("id_tenant", "")).strip()
    tenant_ids = {str(_ambil_id(t, "id_tenant", "id")) for t in (tenants or [])}
    return id_tenant if id_tenant and id_tenant in tenant_ids else None


# Validasi satu baris pesanan; kembalikan (menu, qty) atau None
def _validasi_item(item: dict, menus, errors: dict, prefix: str = ""):
    menu_id = None
    try:
        menu_id = int(item.get("menu_id"))
    except (TypeError, ValueError):
        errors[prefix + "menu_id"] = "Menu ID harus angka"

    qty = None
    try:
        qty = int(item.get("qty"))
        if qty <= 0:
            errors[prefix + "qty"] = "Jumlah pesanan harus lebih dari 0"
            qty = None
    except (TypeError, ValueError):
        errors[prefix + "qty"] = "Jumlah pesanan harus angka"

    menu = _menu_by_id(menus, menu_id) if menu_id is not None else None
    if menu_id is not None and menu is None:
        errors[prefix + "menu_id"] = "Menu tidak ditemukan"
    elif menu is not None and qty is not None:
        stok = int(menu.get("stok", 0))
        if stok <= 0:
            errors[prefix + "menu_id"] = f"{menu.get('nama', 'Menu')} tidak tersedia (stok kosong)"
        elif qty > stok:
            errors[prefix + "qty"] = f"Stok {menu.get('nama', 'menu')} kurang (sisa {stok})"

    if (menu is None or qty is None or prefix + "menu_id" in errors
            or prefix + "qty" in errors):
        return None
    return menu, qty


# Periksa satu baris isian pesanan tanpa menyimpan
def periksa_pesanan(data: dict, actor: dict | None = None, menus=None,
                    tenants=None, mahasiswas=None) -> dict:
    butuh_role(actor, "mahasiswa")
    if menus is None or tenants is None or mahasiswas is None:
        menus, tenants, mahasiswas = _referensi()
    errors: dict[str, str] = {}
    hasil = _validasi_item(data, menus, errors)
    if hasil and not _tenant_valid(hasil[0], tenants):
        errors["menu_id"] = "Tenant menu tidak ditemukan"
    return errors


# Ubah data pesanan menjadi daftar item, gabungkan menu yang sama
def _gabung_items(data: dict, menus, tenants) -> tuple[list[OrderItem], str]:
    raw_items = data.get("items")
    if not raw_items:
        raw_items = [{"menu_id": data.get("menu_id"), "qty": data.get("qty")}]

    gabungan: dict[int, dict] = {}
    id_tenant = None
    for raw in raw_items:
        errors: dict[str, str] = {}
        hasil = _validasi_item(raw, menus, errors)
        if not hasil:
            raise ValueError(next(iter(errors.values())))
        menu, qty = hasil
        tenant = _tenant_valid(menu, tenants)
        if not tenant:
            raise ValueError("Tenant menu tidak ditemukan")
        if id_tenant is None:
            id_tenant = tenant
        elif tenant != id_tenant:
            raise ValueError("Semua menu harus dari tenant yang sama")

        menu_id = int(menu.get("id_menu", menu.get("id")))
        if menu_id in gabungan:
            gabungan[menu_id]["qty"] += qty
        else:
            gabungan[menu_id] = {
                "menu_id": menu_id,
                "nama_menu": str(menu.get("nama_menu", menu.get("nama", ""))),
                "harga": int(menu.get("harga", 0)),
                "qty": qty,
            }
    return [OrderItem(**item) for item in gabungan.values()], id_tenant


# Kurangi stok lewat service menu
def _kurangi_stok(items: list[dict]) -> None:
    from menu_service.service import kurangi_stok
    kurangi_stok(items)


# Kembalikan stok lewat service menu
def _kembalikan_stok(items: list[dict]) -> None:
    from menu_service.service import tambah_stok
    tambah_stok(items)


# Validasi data lalu simpan pesanan baru
# Nomor antrian unik per tenant: kode tenant + urutan pesanan tenant itu
def create_order(data: dict, actor: dict | None = None, menus=None,
                 tenants=None, mahasiswas=None) -> dict:
    butuh_role(actor, "mahasiswa")
    if menus is None or tenants is None or mahasiswas is None:
        menus, tenants, mahasiswas = _referensi()

    items, id_tenant = _gabung_items(data, menus, tenants)

    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    nims = {str(_ambil_id(m, "nim", "id")) for m in (mahasiswas or [])}
    if not nim or nim not in nims:
        raise ValueError("NIM mahasiswa tidak ditemukan")

    orders = repository.load_orders()
    nomor = repository.next_queue_id(orders, id_tenant)
    if any(_kunci_unik(o) == (nomor, nomor, nim, id_tenant) for o in orders):
        raise ValueError("Nomor antrian sudah dipakai")

    item_dicts = [item.model_dump() for item in items]
    _kurangi_stok(item_dicts)

    order = Order(
        id_pesanan=nomor,
        nomor_pesanan=nomor,
        id_tenant=id_tenant,
        nim=nim,
        items=items,
        status_pesanan="disiapkan",
        total_harga=sum(item.harga * item.qty for item in items),
    )
    record = order.model_dump()
    record["waktu"] = datetime.now().isoformat(timespec="seconds")
    orders.append(record)
    repository.save_orders(orders)
    return record


# Ubah status pesanan milik tenant yang login mengikuti alur TRANSISI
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
            lama = order.get("status_pesanan")
            if lama == status:
                return order
            if status not in TRANSISI.get(lama, ()):
                raise ValueError(f"Tidak bisa mengubah status dari {lama} ke {status}")
            if status == "ditolak" and not order.get("stok_dikembalikan"):
                _kembalikan_stok(order.get("items", []))
                order["stok_dikembalikan"] = True
            order["status_pesanan"] = status
            repository.save_orders(orders)
            return order
    raise ValueError("Pesanan tidak ditemukan")


# Terima pesanan milik tenant yang login (status dimasak)
def terima_pesanan(nomor: str, actor: dict | None = None) -> dict:
    return ubah_status(nomor, "dimasak", actor)


# Tolak pesanan milik tenant yang login
def tolak_pesanan(nomor: str, actor: dict | None = None) -> dict:
    return ubah_status(nomor, "ditolak", actor)


# Batalkan pesanan milik mahasiswa selama masih berstatus disiapkan
def batalkan_pesanan(nomor: str, actor: dict | None = None) -> dict:
    butuh_role(actor, "mahasiswa")
    nomor = str(nomor).strip()
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    orders = repository.load_orders()
    for order in orders:
        if nomor in (order.get("nomor_pesanan"), order.get("id_pesanan")):
            if order.get("nim") != nim:
                raise PermissionError("Pesanan ini bukan milik Anda")
            if order.get("status_pesanan") != "disiapkan":
                raise ValueError("Hanya pesanan berstatus disiapkan yang bisa dibatalkan")
            order["status_pesanan"] = "ditolak"
            order["stok_dikembalikan"] = True
            _kembalikan_stok(order.get("items", []))
            repository.save_orders(orders)
            return order
    raise ValueError("Pesanan tidak ditemukan")


# Kelompokkan menu per tenant untuk ditampilkan saat memesan
def menu_per_tenant() -> list[dict]:
    menus, tenants, _ = _referensi()
    nama = {str(_ambil_id(t, "id_tenant", "id")): str(t.get("nama_toko", ""))
            for t in (tenants or [])}
    grup: dict[str, list[dict]] = {}
    for menu in menus:
        grup.setdefault(str(menu.get("id_tenant", "")).strip(), []).append(menu)
    return [
        {"id_tenant": id_tenant, "nama_toko": nama.get(id_tenant, id_tenant),
         "menu": daftar}
        for id_tenant, daftar in grup.items()
    ]
