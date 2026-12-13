import json
import os

from akses import butuh_login, butuh_role

# Lokasi file JSON
DATA_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "menus.json"
)


# Baca data menu dari file
def baca_menu() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Simpan data menu ke file
def simpan_menu(data: list[dict]) -> None:
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# Ambil daftar menu, bisa disaring per tenant
def daftar_menu(id_tenant: str | None = None) -> list[dict]:
    menus = baca_menu()
    if id_tenant is not None:
        menus = [m for m in menus if m.get("id_tenant") == id_tenant]
    return menus


# Cari menu berdasarkan nama, bisa disaring per tenant
def cari_menu(nama: str, id_tenant: str | None = None) -> list[dict]:
    return [
        m for m in daftar_menu(id_tenant)
        if nama.lower() in str(m.get("nama", "")).lower()
    ]


# Ambil menu dalam satu kategori, bisa disaring per tenant
def filter_kategori(kategori: str, id_tenant: str | None = None) -> list[dict]:
    return [
        m for m in daftar_menu(id_tenant)
        if str(m.get("kategori", "")).lower() == kategori.lower()
    ]


# Ambil detail satu menu
def detail_menu(id_menu: int) -> dict:
    for menu in baca_menu():
        if menu["id"] == id_menu:
            return menu
    raise ValueError("Menu tidak ditemukan")


# Periksa isian menu, kembalikan error per field
def periksa_menu(data: dict, lama: dict | None = None) -> dict:
    isi = {**(lama or {}), **data}
    errors = {}
    for key, label in (("nama", "Nama"), ("kategori", "Kategori"),
                       ("deskripsi", "Deskripsi")):
        if not str(isi.get(key, "")).strip():
            errors[key] = f"{label} tidak boleh kosong"
    try:
        if int(isi.get("harga")) <= 0:
            errors["harga"] = "Harga harus lebih dari 0"
    except (TypeError, ValueError):
        errors["harga"] = "Harga harus angka"
    try:
        if int(isi.get("stok")) < 0:
            errors["stok"] = "Stok tidak boleh negatif"
    except (TypeError, ValueError):
        errors["stok"] = "Stok harus angka"
    return errors


# Validasi isian menu lalu kembalikan data bersih
def _validasi(data: dict, lama: dict | None = None) -> dict:
    errors = periksa_menu(data, lama)
    if errors:
        raise ValueError(next(iter(errors.values())))
    isi = {**(lama or {}), **data}
    nama = str(isi.get("nama", "")).strip()
    kategori = str(isi.get("kategori", "")).strip()
    deskripsi = str(isi.get("deskripsi", "")).strip()
    harga = int(isi.get("harga", 0))
    stok = int(isi.get("stok", 0))

    return {
        "nama": nama,
        "kategori": kategori,
        "deskripsi": deskripsi,
        "harga": harga,
        "stok": stok,
        "tersedia": bool(isi.get("tersedia", stok > 0)) and stok > 0,
    }


# Ambil menu milik tenant, tolak jika bukan pemiliknya
def _milik_tenant(id_menu: int, actor: dict) -> tuple[list[dict], dict]:
    menus = baca_menu()
    for menu in menus:
        if menu["id"] == id_menu:
            if menu.get("id_tenant") != actor["id"]:
                raise PermissionError("Menu ini bukan milik tenant Anda")
            return menus, menu
    raise ValueError("Menu tidak ditemukan")


# Tambahkan menu baru milik tenant yang login
def tambah_menu(data: dict, actor: dict) -> dict:
    butuh_role(actor, "tenant")
    isi = _validasi(data)
    menus = baca_menu()
    menu = {
        "id": max([m["id"] for m in menus], default=0) + 1,
        "id_tenant": actor["id"],
        **isi,
    }
    menus.append(menu)
    simpan_menu(menus)
    return menu


# Ubah menu milik tenant yang login
def edit_menu(id_menu: int, data: dict, actor: dict) -> dict:
    butuh_role(actor, "tenant")
    menus, menu = _milik_tenant(id_menu, actor)
    menu.update(_validasi(data, menu))
    simpan_menu(menus)
    return menu


# Hapus menu milik tenant yang login
def hapus_menu(id_menu: int, actor: dict) -> dict:
    butuh_role(actor, "tenant")
    menus, menu = _milik_tenant(id_menu, actor)
    menus.remove(menu)
    simpan_menu(menus)
    return menu


# Kurangi stok beberapa menu sekaligus; gagal total jika ada yang tidak cukup
def kurangi_stok(items: list[dict]) -> None:
    menus = baca_menu()
    by_id = {m["id"]: m for m in menus}
    perlu: dict[int, int] = {}
    for item in items:
        menu_id = int(item["menu_id"])
        perlu[menu_id] = perlu.get(menu_id, 0) + int(item["qty"])
    for menu_id, qty in perlu.items():
        menu = by_id.get(menu_id)
        if menu is None:
            raise ValueError(f"Menu {menu_id} tidak ditemukan")
        stok = int(menu.get("stok", 0))
        if not menu.get("tersedia", stok > 0) or stok <= 0:
            raise ValueError(f"{menu['nama']} tidak tersedia (stok kosong)")
        if qty > stok:
            raise ValueError(f"Stok {menu['nama']} kurang (sisa {stok})")
    for menu_id, qty in perlu.items():
        menu = by_id[menu_id]
        menu["stok"] = int(menu.get("stok", 0)) - qty
        menu["tersedia"] = menu["stok"] > 0
    simpan_menu(menus)


# Kembalikan stok menu saat pesanan ditolak atau dibatalkan
def tambah_stok(items: list[dict]) -> None:
    menus = baca_menu()
    by_id = {m["id"]: m for m in menus}
    perlu: dict[int, int] = {}
    for item in items:
        menu_id = int(item["menu_id"])
        perlu[menu_id] = perlu.get(menu_id, 0) + int(item["qty"])
    for menu_id, qty in perlu.items():
        menu = by_id.get(menu_id)
        if menu is None:
            continue
        menu["stok"] = int(menu.get("stok", 0)) + qty
        menu["tersedia"] = menu["stok"] > 0
    simpan_menu(menus)


# Menu yang boleh dilihat sesuai role aktor
def menu_untuk(actor: dict | None, id_tenant: str | None = None) -> list[dict]:
    butuh_login(actor)
    if actor["role"] == "tenant":
        return daftar_menu(actor["id"])
    return daftar_menu(id_tenant)
