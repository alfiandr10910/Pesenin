import tui
from akses import butuh_login
from . import service

JUDUL = "Keranjang"
KATEGORI = "Pesanan"
PERAN = ("mahasiswa",)


# Susun pilihan aksi keranjang; kirim hanya bisa saat keranjang berisi
def _aksi(ada_isi: bool):
    return [
        tui.opsi("Lihat keranjang", "lihat isi keranjang"),
        tui.opsi("Tambah ke keranjang", "pilih menu lalu jumlah"),
        tui.opsi("Edit keranjang", "ubah qty atau batalkan item", aktif=ada_isi,
                 alasan="keranjang kosong"),
        tui.opsi("Kirim ke pesanan", "jadikan pesanan", aktif=ada_isi,
                 alasan="keranjang kosong"),
        tui.opsi("Kembali"),
    ]


# Tampilkan isi keranjang
def lihat_keranjang(keranjang: dict | None) -> None:
    if not keranjang or not keranjang.get("items"):
        tui.info("Keranjang kosong.")
        return
    tui.judul("Isi Keranjang")
    for item in keranjang["items"]:
        tui.info(f"  [{item.get('menu_id')}] {item.get('nama_menu', '-')} "
                 f"x{item.get('qty', 0)} - Rp{item.get('harga', 0):,}")
    tui.info(f"Total: Rp{keranjang.get('total_harga', 0):,} "
             f"({keranjang.get('jumlah_item', 0)} item)")


# Tambah menu ke keranjang belanja
def tambah_ke_keranjang(actor: dict) -> None:
    from order_service.service import menu_per_tenant
    tui.daftar_menu(menu_per_tenant())
    data = tui.form([("menu_id", "Menu ID", "teks"), ("qty", "Qty", "teks")],
                    lambda isi: service.periksa_item(isi, actor))
    if data is None:
        return
    try:
        record = service.buat_keranjang(
            {"items": [{"menu_id": int(data["menu_id"]), "qty": int(data["qty"])}]},
            actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Ditambahkan ke keranjang {record['id_keranjang']}")


# Edit keranjang: ubah qty atau batalkan satu item
def edit_keranjang(actor: dict) -> None:
    keranjang = service.keranjang_saya(actor)
    lihat_keranjang(keranjang)
    if not keranjang or not keranjang.get("items"):
        return

    menu_id = tui.tanya("Menu ID yang diedit:")
    if menu_id is None:
        return
    menu_id = menu_id.strip()
    if menu_id not in {str(i["menu_id"]) for i in keranjang["items"]}:
        tui.gagal("Menu tidak ada di keranjang")
        return

    aksi = tui.pilih("Aksi untuk menu ini:", ["Ubah qty", "Batalkan item", "Batal"])
    if aksi in (None, "Batal"):
        return
    try:
        if aksi == "Ubah qty":
            data = tui.form(
                [("qty", "Qty baru", "teks")],
                lambda isi: service.periksa_ubah({"menu_id": menu_id, **isi}, actor))
            if data is None:
                return
            record = service.ubah_qty(int(menu_id), int(data["qty"]), actor)
            tui.ok(f"Qty diperbarui, total Rp{record['total_harga']:,}")
        elif tui.konfirmasi(f"Batalkan item menu {menu_id}?", default=False):
            record = service.hapus_item(int(menu_id), actor)
            tui.ok(f"Item dibatalkan, total Rp{record['total_harga']:,}")
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))


# Kirim isi keranjang menjadi pesanan
def kirim_ke_pesanan(actor: dict) -> None:
    try:
        record = service.kirim_ke_pesanan(actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Pesanan {record['nomor_pesanan']} dibuat! Total Rp{record['total_harga']:,}")


# Jalankan menu keranjang
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Buat dan pantau keranjang belanja")
    try:
        while True:
            keranjang = service.keranjang_saya(actor)
            ada_isi = bool(keranjang and keranjang.get("items"))
            pilih = tui.pilih("Keranjang - pilih aksi:", _aksi(ada_isi))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat keranjang":
                lihat_keranjang(keranjang)
            elif pilih == "Tambah ke keranjang":
                tambah_ke_keranjang(actor)
            elif pilih == "Edit keranjang":
                edit_keranjang(actor)
            elif pilih == "Kirim ke pesanan":
                kirim_ke_pesanan(actor)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()
