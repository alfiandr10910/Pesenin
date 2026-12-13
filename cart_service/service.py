from .models import Keranjang, KeranjangItem
from . import repository


# Membuat keranjang belanja baru untuk mahasiswa
def buat_keranjang(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    if not nim:
        raise ValueError("NIM mahasiswa tidak ditemukan")

    existing = repository.find_keranjang(nim)
    if existing:
        raise ValueError("Sudah ada keranjang untuk NIM ini")

    items = data.get("items", [])
    if not items:
        raise ValueError("Keranjang harus memiliki setidaknya 1 item")

    try:
        parsed_items = [KeranjangItem(**item) for item in items]
    except Exception as e:
        raise ValueError(f"Format item keranjang salah: {e}")

    total = sum(item.harga * item.qty for item in parsed_items)
    keranjang = Keranjang(nim=nim, items=parsed_items, total_harga=total)
    record = keranjang.model_dump()

    keranjangs = repository.load_keranjang()
    keranjangs.append(record)
    repository.save_keranjang(keranjangs)

    return record


# Menampilkan isi keranjang berdasarkan NIM aktor
def tampilkan_keranjang(actor: dict) -> list[dict]:
    butuh_login(actor)
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    keranjang = repository.find_keranjang(nim)
    if keranjang is None:
        return []
    return [keranjang]


# Mengirim item keranjang ke pesanan (tidak mengurangi stok)
def kirim_ke_pesanan(nim: str, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    keranjang = repository.find_keranjang(nim)
    if keranjang is None:
        raise ValueError("Keranjang kosong, tambah menu dulu")

    from order_service.service import ubah_status, STATUS_VALID
    from order_service.models import Order, OrderItem

    menus, tenants, mahasiswas = [], [], []
    try:
        from menu_service.service import baca_menu
        menus = baca_menu()
    except Exception:
        pass
    try:
        from user_service.service import user_service_default
        users = user_service_default().list_users()
        mahasiswas = [u for u in users if u.get("role") == "mahasiswa"]
        tenants = [u for u in users if u.get("role") == "tenant"]
    except Exception:
        pass

    from order_service.service import _kurangi_stok, _kembalikan_stok, _gabung_items

    items, id_tenant = _gabung_items(
        {"items": [{"menu_id": i.menu_id, "qty": i.qty} for i in keranjang["items"]]},
        menus,
        tenants,
    )

    # Catatan: keranjang tidak mengurangi stok, hanya transfer ke pesanan
    # stok tetap dikurangi saat create_order di order_service

    order = Order(
        id_pesanan="",
        nomor_pesanan="",
        id_tenant=id_tenant,
        nim=nim,
        items=items,
        status_pesanan="disiapkan",
        total_harga=keranjang["total_harga"],
    )
    record = order.model_dump()
    record["waktu"] = __import__('datetime').datetime.now().isoformat(timespec="seconds")

    orders_repo = __import__('order_service.repository')
    orders = orders_repo.load_orders()
    orders.append(record)
    orders_repo.save_orders(orders)

    # Kosongkan keranjang setelah dikirim
    keranjangs = repository.load_keranjang()
    keranjang_baru = {**keranjang, "items": [], "total_harga": 0}
    for k in keranjangs:
        if k.get("nim") == nim:
            k["items"] = []
            k["total_harga"] = 0
    repository.save_keranjang(keranjangs)

    return record


# Memverifikasi login aktor
def butuh_login(actor: dict):
    from akses import butuh_login
    butuh_login(actor)


# Memverifikasi role aktor
def butuh_role(actor: dict, role: str):
    from akses import butuh_role
    butuh_role(actor, role)