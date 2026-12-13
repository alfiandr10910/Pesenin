import tui
from akses import butuh_login
from . import service

JUDUL = "Keranjang"

AKSI_MAHASISWA = ["Lihat keranjang", "Tambah ke keranjang", "Kirim ke pesanan", "Kembali"]


# Menanyakan teks ke pengguna dan membersihkan spasi
def _tanya_teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Menampilkan daftar menu dikelompokkan per tenant beserta stok
def show_menus():
    from menu_service.service import baca_menu
    grup = service.menu_per_tenant()
    tui.judul("Daftar Menu per Tenant")
    if not grup:
        tui.info("Belum ada menu.")
        return
    for g in grup:
        tui.info(f"{g['nama_toko']} ({g['id_tenant']})")
        for m in g["menu"]:
            stok = int(m.get("stok", 0))
            status = f"stok {stok}" if m.get("tersedia", stok > 0) and stok > 0 else "habis"
            tui.info(f"  [{m['id']}] {m['nama']} · Rp{m['harga']:,} · {status}")


# Menambah menu ke keranjang belanja (hanya untuk mahasiswa)
def tambah_ke_keranjang(actor: dict) -> None:
    from cart_service.service import buat_keranjang, butuh_role
    from menu_service.service import baca_menu

    butuh_role(actor, "mahasiswa")
    menus = baca_menu()

    fields = [("menu_id", "Menu ID", "teks"), ("qty", "Qty", "teks")]
    data = tui.form(fields, lambda isi: True)
    if data is None:
        return

    menu = service.cari_menu(int(data["menu_id"]))
    if menu is None:
        tui.gagal("Menu tidak ditemukan")
        return

    qty = int(data["qty"])
    if qty <= 0:
        tui.gagal("Qty harus lebih dari 0")
        return

    # Cek apakah sudah ada keranjang untuk NIM ini
    keranjang = service.tampilkan_keranjang(actor)
    if keranjang:
        # Tambah item ke keranjang yang sudah ada
        sudah_ada = False
        for item in keranjang[0].get("items", []):
            if item["menu_id"] == menu["id"]:
                item["qty"] += qty
                sudah_ada = True
                break
        if not sudah_ada:
            # Cari item terakhir dan tambah
            keranjang[0].setdefault("items", []).append({
                "menu_id": menu["id"],
                "nama_menu": str(menu.get("nama_menu", menu.get("nama", ""))),
                "harga": int(menu.get("harga", 0)),
                "qty": qty,
            })
        # Simpan kembali
        service.buat_keranjang({"items": keranjang[0]["items"]}, actor)
    else:
        # Buat keranjang baru
        try:
            record = buat_keranjang({"items": [{"menu_id": menu["id"], "qty": qty}]}, actor)
            tui.ok(f"Ditambahkan ke keranjang: {record['id_keranjang']}")
        except ValueError as e:
            tui.gagal(str(e))


# Memproses pengiriman keranjang menjadi pesanan
def kirim_ke_pesanan(actor: dict) -> None:
    from cart_service.service import kirim_ke_pesanan
    try:
        record = kirim_ke_pesanan(str(actor.get("profile", {}).get("nim", "")), actor)
        tui.ok(f"Pesanan {record['nomor_pesanan']} dibuat! Total Rp{record['total_harga']:,}")
    except ValueError as e:
        tui.gagal(str(e))


# Jalankan menu utama keranjang belanja
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Buat dan pantau keranjang belanja")
    aksi = AKSI_MAHASISWA
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", aksi)
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat keranjang":
                keranjang = service.tampilkan_keranjang(actor)
                if not keranjang:
                    tui.info("Keranjang kosong.")
                    continue
                tui.judul("Isi Keranjang")
                for item in keranjang[0].get("items", []):
                    tui.info(
                        f"  {item.get('nama_menu', '-')} x{item.get('qty', 0)} · Rp{item.get('harga', 0):,}"
                    )
                tui.info(f"Total: Rp{keranjang[0].get('total_harga', 0):,}")
            elif pilih == "Tambah ke keranjang":
                tambah_ke_keranjang(actor)
            elif pilih == "Kirim ke pesanan":
                kirim_ke_pesanan(actor)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()