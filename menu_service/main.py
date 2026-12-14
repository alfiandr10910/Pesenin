import tui
from akses import butuh_login
from . import service

JUDUL = "Menu Makanan"
KATEGORI = "Menu"
PERAN = ("mahasiswa", "tenant")


# Susun pilihan aksi menu sesuai role dan ketersediaan menu
def _aksi(tenant: bool, ada_menu: bool):
    if tenant:
        return [
            tui.opsi("Lihat menu saya", "menu milik tokomu"),
            tui.opsi("Tambah menu", "buat menu baru"),
            tui.opsi("Edit menu", "ubah menu sendiri", aktif=ada_menu,
                     alasan="belum ada menu"),
            tui.opsi("Detail menu", "lihat detail + rating", aktif=ada_menu,
                     alasan="belum ada menu"),
            tui.opsi("Kembali"),
        ]
    return [
        tui.opsi("Lihat semua menu", "semua tenant"),
        tui.opsi("Cari menu", "cari berdasarkan nama"),
        tui.opsi("Filter kategori", "saring per kategori"),
        tui.opsi("Detail menu", "lihat detail + rating", aktif=ada_menu,
                 alasan="belum ada menu"),
        tui.opsi("Kembali"),
    ]


# Minta input teks lalu rapikan spasinya
def _teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Minta input lalu ubah ke angka
def _angka(prompt: str):
    nilai = _teks(prompt)
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return None


# Tampilkan daftar menu
def tampilkan(menus: list[dict]) -> None:
    tui.judul("Daftar Menu")
    if not menus:
        tui.info("Belum ada menu.")
        return
    for m in menus:
        status = "Tersedia" if int(m.get("stok", 0)) > 0 else "Habis"
        tui.info(f"[{m['id']}] {m['nama']} - Rp{m['harga']:,} - {status}")


# Tampilkan detail satu menu
def tampilkan_detail(menu: dict) -> None:
    from rating_service.service import ringkasan_rating
    tui.judul("Detail Menu")
    tui.info(f"Nama      : {menu['nama']}")
    tui.info(f"Kategori  : {menu['kategori']}")
    tui.info(f"Harga     : Rp{menu['harga']:,}")
    tui.info(f"Stok      : {menu['stok']}")
    tui.info(f"Deskripsi : {menu['deskripsi']}")
    tui.info(f"Status    : {'Tersedia' if int(menu.get('stok', 0)) > 0 else 'Habis'}")
    r = ringkasan_rating(menu["id"])
    if r["total"]:
        c = r["count"]
        tui.info(f"Rating    : {r['rata_rata']}/5 dari {r['total']} rating "
                 f"(1:{c[1]} 2:{c[2]} 3:{c[3]} 4:{c[4]} 5:{c[5]})")
    else:
        tui.info("Rating    : belum ada")


# Cari menu miliknya untuk aktor tenant
def _menu_tenant(actor: dict, id_menu: int):
    return next((m for m in service.daftar_menu(actor["id"]) if m["id"] == id_menu), None)


# Tampilkan detail menu sesuai role
def detail(actor: dict) -> None:
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    try:
        if actor["role"] == "tenant":
            menu = _menu_tenant(actor, id_menu)
            if menu is None:
                raise ValueError("Menu tidak ditemukan pada tenant Anda")
        else:
            menu = service.detail_menu(id_menu)
    except ValueError as exc:
        tui.gagal(str(exc))
        return
    tampilkan_detail(menu)


# Tambah menu baru untuk tenant
def tambah(actor: dict) -> None:
    fields = [("nama", "Nama menu", "teks"), ("kategori", "Kategori", "teks"),
              ("deskripsi", "Deskripsi", "teks"), ("harga", "Harga", "teks"),
              ("stok", "Stok", "teks")]
    data = tui.form(fields, service.periksa_menu)
    if data is None:
        return
    try:
        menu = service.tambah_menu(data, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Menu {menu['nama']} berhasil ditambahkan")


# Edit menu milik tenant
def edit(actor: dict) -> None:
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    menu = _menu_tenant(actor, id_menu)
    if menu is None:
        tui.gagal("Menu tidak ditemukan pada tenant Anda")
        return

    fields = [("nama", "Nama menu", "teks"), ("kategori", "Kategori", "teks"),
              ("deskripsi", "Deskripsi", "teks"), ("harga", "Harga", "teks"),
              ("stok", "Stok", "teks")]
    awal = {key: menu[key] for key in
            ("nama", "kategori", "deskripsi", "harga", "stok")}
    data = tui.form(fields, lambda isi: service.periksa_menu(isi, menu), awal)
    if data is None:
        return

    try:
        hasil = service.edit_menu(id_menu, data, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Menu {hasil['nama']} berhasil diperbarui")


# Cari menu berdasarkan nama
def cari(actor: dict) -> None:
    nama = _teks("Nama menu:")
    if nama is None:
        return
    tampilkan(service.cari_menu(nama, _tenant_filter(actor)))


# Filter menu berdasarkan kategori
def filter_kategori(actor: dict) -> None:
    kategori = _teks("Kategori:")
    if kategori is None:
        return
    tampilkan(service.filter_kategori(kategori, _tenant_filter(actor)))


# Batasi filter menu untuk tenant
def _tenant_filter(actor: dict) -> str | None:
    return actor["id"] if actor["role"] == "tenant" else None


# Tampilkan menu sesuai role lalu jalankan pilihan
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Kelola dan lihat daftar menu")
    tenant = actor["role"] == "tenant"
    try:
        while True:
            menus = service.menu_untuk(actor)
            pilih = tui.pilih("Menu Makanan - pilih aksi:",
                              _aksi(tenant, bool(menus)))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat menu saya":
                tampilkan(service.menu_untuk(actor))
            elif pilih == "Lihat semua menu":
                tampilkan(service.menu_untuk(actor))
            elif pilih == "Tambah menu":
                tambah(actor)
            elif pilih == "Edit menu":
                edit(actor)
            elif pilih == "Cari menu":
                cari(actor)
            elif pilih == "Filter kategori":
                filter_kategori(actor)
            elif pilih == "Detail menu":
                detail(actor)
    except (KeyboardInterrupt, EOFError):
        pass
