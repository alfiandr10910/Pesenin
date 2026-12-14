from akses import butuh_login, butuh_role
from .models import Keranjang, KeranjangItem
from . import repository


# Ambil NIM dari profil aktor mahasiswa
def _nim(actor: dict) -> str:
    return str(actor.get("profile", {}).get("nim", "")).strip()


# Ambil daftar menu dari service menu
def _menus() -> list[dict]:
    from menu_service.service import baca_menu
    return baca_menu()


# Periksa satu item tanpa efek samping; kembalikan (errors, menu, qty)
def _periksa_item(data: dict, menus: list[dict]):
    errors: dict[str, str] = {}
    menu = None
    qty = None

    try:
        menu_id = int(data.get("menu_id"))
        if menu_id <= 0:
            raise ValueError
    except (TypeError, ValueError):
        errors["menu_id"] = "Menu ID harus angka positif"
        menu_id = None

    try:
        qty = int(data.get("qty"))
        if qty <= 0:
            errors["qty"] = "Jumlah harus lebih dari 0"
            qty = None
    except (TypeError, ValueError):
        errors["qty"] = "Jumlah harus angka"

    menu = next((m for m in (menus or [])
                 if str(m.get("id")) == str(menu_id)), None) if menu_id else None
    if menu_id is not None and menu is None:
        errors["menu_id"] = "Menu tidak ditemukan"
    elif menu is not None and qty is not None:
        stok = int(menu.get("stok", 0))
        if stok <= 0:
            errors["menu_id"] = f"{menu.get('nama', 'Menu')} tidak tersedia (stok kosong)"
        elif qty > stok:
            errors["qty"] = f"Stok {menu.get('nama', 'menu')} kurang (sisa {stok})"

    return errors, menu, qty


# Periksa isian item untuk form TUI, kembalikan error per field
def periksa_item(data: dict, actor: dict | None = None, menus=None) -> dict:
    butuh_role(actor, "mahasiswa")
    menus = _menus() if menus is None else menus
    errors, _, _ = _periksa_item(data, menus)
    return errors


# Bangun KeranjangItem dari data mentah memakai data menu terkini
def _item_baru(raw: dict, menus: list[dict]) -> KeranjangItem:
    errors, menu, qty = _periksa_item(raw, menus)
    if errors:
        raise ValueError(next(iter(errors.values())))
    return KeranjangItem(
        menu_id=int(menu["id"]),
        nama_menu=str(menu.get("nama", "")),
        harga=int(menu.get("harga", 0)),
        qty=qty,
    )


# Tulis ulang keranjang lalu simpan; total & jumlah_item dihitung model
def _simpan(keranjangs: list[dict], keranjang: dict, nim: str, items: list) -> dict:
    record = Keranjang(
        id_keranjang=keranjang.get("id_keranjang"), nim=nim, items=items,
    ).model_dump()
    keranjang.clear()
    keranjang.update(record)
    repository.save_keranjang(keranjangs)
    return keranjang


# Ambil keranjang aktif milik aktor; gagal bila belum ada
def _keranjang_aktif(actor: dict) -> tuple[list[dict], dict, str]:
    nim = _nim(actor)
    keranjangs = repository.load_keranjang()
    keranjang = next((k for k in keranjangs if k.get("nim") == nim), None)
    if keranjang is None:
        raise ValueError("Keranjang belum ada")
    return keranjangs, keranjang, nim


# Tambah item ke keranjang: buat baru atau gabung menu yang sama
def buat_keranjang(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = _nim(actor)
    if not nim:
        raise ValueError("NIM mahasiswa tidak ditemukan")

    items = data.get("items") or [data]
    if not items:
        raise ValueError("Keranjang harus memiliki setidaknya 1 item")

    menus = _menus()
    baru = [_item_baru(raw, menus) for raw in items]

    keranjangs = repository.load_keranjang()
    existing = next((k for k in keranjangs if k.get("nim") == nim), None)
    if existing is None:
        record = Keranjang(nim=nim, items=baru).model_dump()
        keranjangs.append(record)
        repository.save_keranjang(keranjangs)
        return record

    gabung = {int(i["menu_id"]): dict(i) for i in existing.get("items", [])}
    for i in baru:
        cur = gabung.get(i.menu_id)
        if cur is None:
            gabung[i.menu_id] = i.model_dump()
        else:
            cur["nama_menu"] = i.nama_menu
            cur["harga"] = i.harga
            cur["qty"] += i.qty
    return _simpan(keranjangs, existing, nim, list(gabung.values()))


# Keranjang milik aktor mahasiswa, None bila belum ada
def keranjang_saya(actor: dict) -> dict | None:
    butuh_login(actor)
    return repository.find_keranjang(_nim(actor))


# Periksa isian edit (menu harus ada di keranjang + qty valid) untuk form TUI
def periksa_ubah(data: dict, actor: dict | None = None, menus=None) -> dict:
    butuh_role(actor, "mahasiswa")
    menus = _menus() if menus is None else menus
    errors, _, _ = _periksa_item(data, menus)

    keranjang = repository.find_keranjang(_nim(actor))
    ids = {int(i["menu_id"]) for i in (keranjang or {}).get("items", [])}
    try:
        menu_id = int(data.get("menu_id"))
    except (TypeError, ValueError):
        menu_id = None
    if menu_id is not None and menu_id not in ids:
        errors["menu_id"] = "Menu tidak ada di keranjang"
    return errors


# Ubah qty satu item di keranjang
def ubah_qty(menu_id: int, qty: int, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    keranjangs, keranjang, nim = _keranjang_aktif(actor)
    menu_id = int(menu_id)
    items = keranjang.get("items", [])
    item = next((i for i in items if int(i["menu_id"]) == menu_id), None)
    if item is None:
        raise ValueError("Menu tidak ada di keranjang")

    errors, _, qty = _periksa_item({"menu_id": menu_id, "qty": qty}, _menus())
    if errors:
        raise ValueError(next(iter(errors.values())))
    item["qty"] = qty
    return _simpan(keranjangs, keranjang, nim, items)


# Batalkan (hapus) satu item dari keranjang
def hapus_item(menu_id: int, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    keranjangs, keranjang, nim = _keranjang_aktif(actor)
    menu_id = int(menu_id)
    items = keranjang.get("items", [])
    sisa = [i for i in items if int(i["menu_id"]) != menu_id]
    if len(sisa) == len(items):
        raise ValueError("Menu tidak ada di keranjang")
    return _simpan(keranjangs, keranjang, nim, sisa)


# Kosongkan isi keranjang milik NIM setelah dipakai
def _kosongkan(nim: str) -> None:
    keranjangs = repository.load_keranjang()
    for k in keranjangs:
        if k.get("nim") == nim:
            k["items"] = []
            k["jumlah_item"] = 0
            k["total_harga"] = 0
    repository.save_keranjang(keranjangs)


# Kirim isi keranjang menjadi pesanan; stok dikurangi oleh order_service
def kirim_ke_pesanan(actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = _nim(actor)
    keranjang = repository.find_keranjang(nim)
    if not keranjang or not keranjang.get("items"):
        raise ValueError("Keranjang kosong, tambah menu dulu")

    items = [{"menu_id": int(i["menu_id"]), "qty": int(i["qty"])}
             for i in keranjang["items"]]
    from order_service.service import create_order
    record = create_order({"items": items}, actor)

    _kosongkan(nim)
    return record
