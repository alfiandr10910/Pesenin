try:
    from . import service
except ImportError:
    import service


def _input_int(pesan: str):
    try:
        return int(input(pesan).strip())
    except ValueError:
        return None


def show_menus(menus: list[dict]):
    print("\n=== DAFTAR MENU ===")
    if not menus:
        print("(kosong)")
        return
    for m in menus:
        mid = m.get("id_menu", m.get("id", "-"))
        nama = m.get("nama_menu", m.get("nama", "-"))
        status = "Tersedia" if m.get("tersedia", True) and int(m.get("stok", 0)) > 0 else "Habis"
        print(f"[{mid}] {nama} Rp{int(m.get('harga',0))} | {status}")


def show_orders():
    orders = service.list_orders()
    print("\n=== DAFTAR ORDER ===")
    if not orders:
        print("Belum ada order.")
        return
    for o in orders:
        print(
            f"{o.get('nomor_pesanan', o.get('id_pesanan','-'))} | tenant:{o.get('id_tenant','-')} "
            f"| nim:{o.get('nim','-')} | menu:{o.get('menu_id','-')} {o.get('nama_menu','')} "
            f"x{o.get('qty',0)} | {o.get('status_pesanan','-')} | Rp{o.get('total_harga',0)}"
        )


def buat_order(menus, tenants, mahasiswas):
    show_menus(menus)
    id_tenant = input("ID tenant: ").strip()
    nim = input("NIM: ").strip()
    menu_id = _input_int("Menu ID: ")
    qty = _input_int("Qty: ")
    if menu_id is None or qty is None:
        print("Input angka tidak valid.")
        return
    try:
        record = service.create_order(
            {"id_tenant": id_tenant, "nim": nim, "menu_id": menu_id, "qty": qty},
            menus=menus,
            tenants=tenants,
            mahasiswas=mahasiswas,
        )
        print(
            f"Order dibuat: {record['nomor_pesanan']} (tenant {record['id_tenant']}) "
            f"total Rp{record['total_harga']}"
        )
    except Exception as e:
        print(f"Gagal: {e}")


def run(menus=None, tenants=None, mahasiswas=None):
    # data referensi (tenant/menu/mahasiswa) datang dari service lain via parameter.
    menus = menus or []
    tenants = tenants or []
    mahasiswas = mahasiswas or []
    while True:
        print("\n=== ORDER SERVICE ===")
        print("1. Lihat menu")
        print("2. Buat order")
        print("3. Lihat order")
        print("0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "1":
            show_menus(menus)
        elif pilih == "2":
            buat_order(menus, tenants, mahasiswas)
        elif pilih == "3":
            show_orders()
        elif pilih == "0":
            break
        else:
            print("Pilihan tidak dikenali.")


if __name__ == "__main__":
    # contoh standalone (data referensi dikirim sebagai parameter, bukan file)
    run(
        menus=[{"id_menu": 1, "nama_menu": "Nasi Goreng", "harga": 15000, "stok": 10}],
        tenants=[{"id_tenant": "T01"}],
        mahasiswas=[{"nim": "123"}],
    )
