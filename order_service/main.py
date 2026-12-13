try:
    from . import service
except ImportError:
    import service

import tui

JUDUL = "Pesanan"


# Minta input teks lalu rapikan spasinya
def _tanya_teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Minta input lalu ubah ke angka
def _input_int(prompt: str):
    nilai = _tanya_teks(prompt)
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return None


# Tampilkan daftar menu
def show_menus(menus: list[dict]):
    tui.judul("Daftar Menu")
    if not menus:
        tui.info("Belum ada menu.")
        return
    for m in menus:
        mid = m.get("id_menu", m.get("id", "-"))
        nama = m.get("nama_menu", m.get("nama", "-"))
        tersedia = m.get("tersedia", True) and int(m.get("stok", 0)) > 0
        status = "Tersedia" if tersedia else "Habis"
        tui.info(f"[{mid}] {nama} · Rp{int(m.get('harga', 0)):,} · {status}")


# Tampilkan daftar pesanan
def show_orders():
    orders = service.list_orders()
    tui.judul("Daftar Order")
    if not orders:
        tui.info("Belum ada order.")
        return
    for o in orders:
        nomor = o.get("nomor_pesanan", o.get("id_pesanan", "-"))
        tui.info(
            f"{nomor} · tenant {o.get('id_tenant', '-')} · nim {o.get('nim', '-')} "
            f"· {o.get('nama_menu', '')} x{o.get('qty', 0)} "
            f"· {o.get('status_pesanan', '-')} · Rp{o.get('total_harga', 0):,}"
        )


# Minta data lalu buat pesanan baru
def buat_order(menus, tenants, mahasiswas):
    show_menus(menus)
    id_tenant = _tanya_teks("ID tenant:")
    nim = _tanya_teks("NIM:")
    if id_tenant is None or nim is None:
        return
    menu_id = _input_int("Menu ID:")
    qty = _input_int("Qty:")
    if menu_id is None or qty is None:
        tui.gagal("Input angka tidak valid.")
        return
    try:
        record = service.create_order(
            {"id_tenant": id_tenant, "nim": nim, "menu_id": menu_id, "qty": qty},
            menus=menus,
            tenants=tenants,
            mahasiswas=mahasiswas,
        )
        tui.ok(
            f"Order {record['nomor_pesanan']} dibuat untuk tenant "
            f"{record['id_tenant']} · total Rp{record['total_harga']:,}"
        )
    except Exception as e:
        tui.gagal(f"Gagal: {e}")


# Tampilkan menu pesanan
def run(menus=None, tenants=None, mahasiswas=None):
    # data referensi (tenant/menu/mahasiswa) datang dari service lain via parameter.
    menus = menus or []
    tenants = tenants or []
    mahasiswas = mahasiswas or []
    tui.banner(JUDUL, "Buat dan pantau pesanan")
    aksi = ["Lihat menu", "Buat order", "Lihat order", "Kembali"]
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", aksi)
            if pilih is None or pilih == "Kembali":
                break
            if pilih == "Lihat menu":
                show_menus(menus)
            elif pilih == "Buat order":
                buat_order(menus, tenants, mahasiswas)
            elif pilih == "Lihat order":
                show_orders()
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    # contoh standalone (data referensi dikirim sebagai parameter, bukan file)
    run(
        menus=[{"id_menu": 1, "nama_menu": "Nasi Goreng", "harga": 15000, "stok": 10}],
        tenants=[{"id_tenant": "T01"}],
        mahasiswas=[{"nim": "123"}],
    )
