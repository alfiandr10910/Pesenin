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
        tui.opsi("Kirim ke pesanan", "jadikan pesanan", aktif=ada_isi,
                 alasan="keranjang kosong"),
        tui.opsi("Kembali"),
    ]


# Tambah menu ke keranjang belanja
def tambah_ke_keranjang(actor: dict) -> None:
    from order_service.service import cari_menu, menu_per_tenant
    tui.daftar_menu(menu_per_tenant())
    data = tui.form([("menu_id", "Menu ID", "teks"), ("qty", "Qty", "teks")],
                    lambda isi: True)
    if data is None:
        return
    menu = cari_menu(int(data["menu_id"]))
    if menu is None:
        tui.gagal("Menu tidak ditemukan")
        return
    qty = int(data["qty"])
    if qty <= 0:
        tui.gagal("Qty harus lebih dari 0")
        return
    try:
        record = service.buat_keranjang({"items": [{
            "menu_id": menu["id"],
            "nama_menu": str(menu.get("nama", "")),
            "harga": int(menu.get("harga", 0)),
            "qty": qty,
        }]}, actor)
        tui.ok(f"Ditambahkan ke keranjang {record['id_keranjang']}")
    except ValueError as exc:
        tui.gagal(str(exc))


# Kirim isi keranjang menjadi pesanan
def kirim_ke_pesanan(actor: dict) -> None:
    try:
        record = service.kirim_ke_pesanan(actor)
        tui.ok(f"Pesanan {record['nomor_pesanan']} dibuat! Total Rp{record['total_harga']:,}")
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))


# Jalankan menu keranjang
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Buat dan pantau keranjang belanja")
    try:
        while True:
            keranjang = service.tampilkan_keranjang(actor)
            ada_isi = bool(keranjang and keranjang[0].get("items"))
            pilih = tui.pilih("Keranjang - pilih aksi:", _aksi(ada_isi))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat keranjang":
                if not ada_isi:
                    tui.info("Keranjang kosong.")
                    continue
                tui.judul("Isi Keranjang")
                for item in keranjang[0].get("items", []):
                    tui.info(f"  {item.get('nama_menu', '-')} x{item.get('qty', 0)} "
                             f"- Rp{item.get('harga', 0):,}")
                tui.info(f"Total: Rp{keranjang[0].get('total_harga', 0):,}")
            elif pilih == "Tambah ke keranjang":
                tambah_ke_keranjang(actor)
            elif pilih == "Kirim ke pesanan":
                kirim_ke_pesanan(actor)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()