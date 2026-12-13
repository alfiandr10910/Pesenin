import tui
from . import service

JUDUL = "Pesanan"

AKSI_MAHASISWA = ["Lihat menu", "Pesan makanan", "Pesanan saya", "Kembali"]
AKSI_TENANT = ["Pesanan masuk", "Ubah status", "Terima pesanan", "Tolak pesanan", "Kembali"]
STATUS = ["Dibuat", "Diterima", "Ditolak", "Selesai"]


# Minta input teks lalu rapikan spasinya
def _tanya_teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Tampilkan daftar menu
def show_menus():
    menus = service.list_menu()
    tui.judul("Daftar Menu")
    if not menus:
        tui.info("Belum ada menu.")
        return
    for m in menus:
        status = "Tersedia" if m.get("tersedia") else "Habis"
        tui.info(f"[{m['id']}] {m['nama']} · Rp{m['harga']:,} · {status}")


# Tampilkan pesanan sesuai aktor
def show_orders(actor: dict):
    orders = service.list_orders(actor)
    tui.judul("Pesanan Masuk" if actor["role"] == "tenant" else "Pesanan Saya")
    if not orders:
        tui.info("Belum ada pesanan.")
        return
    for o in orders:
        nomor = o.get("nomor_pesanan", o.get("id_pesanan", "-"))
        tui.info(
            f"{nomor} · tenant {o.get('id_tenant', '-')} · nim {o.get('nim', '-')} "
            f"· {o.get('nama_menu', '')} x{o.get('qty', 0)} "
            f"· {o.get('status_pesanan', '-')} · Rp{o.get('total_harga', 0):,}"
        )


# Pesan makanan sebagai mahasiswa
def buat_order(actor: dict) -> None:
    show_menus()
    fields = [("menu_id", "Menu ID", "teks"), ("qty", "Qty", "teks")]
    data = tui.form(fields, lambda isi: service.periksa_pesanan(isi, actor))
    if data is None:
        return
    try:
        record = service.create_order(
            {"menu_id": int(data["menu_id"]), "qty": int(data["qty"])}, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(
        f"Pesanan {record['nomor_pesanan']} dibuat untuk tenant "
        f"{record['id_tenant']} · total Rp{record['total_harga']:,}"
    )


# Ubah status pesanan milik tenant
def ubah_status(actor: dict, status: str | None = None) -> None:
    nomor = _tanya_teks("Nomor pesanan:")
    if nomor is None:
        return
    if status is None:
        status = tui.pilih("Status baru:", STATUS)
        if status is None:
            return
    try:
        order = service.ubah_status(nomor, status, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Pesanan {order['nomor_pesanan']} kini {order['status_pesanan']}")


# Tampilkan menu pesanan sesuai role
def run(actor: dict | None = None) -> None:
    if not actor:
        tui.gagal("Harus login dulu.")
        return
    tui.banner(JUDUL, "Buat dan pantau pesanan")
    tenant = actor["role"] == "tenant"
    aksi = AKSI_TENANT if tenant else AKSI_MAHASISWA
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", aksi)
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat menu":
                show_menus()
            elif pilih == "Pesan makanan":
                buat_order(actor)
            elif pilih == "Pesanan saya" or pilih == "Pesanan masuk":
                show_orders(actor)
            elif pilih == "Ubah status":
                ubah_status(actor)
            elif pilih == "Terima pesanan":
                ubah_status(actor, "Diterima")
            elif pilih == "Tolak pesanan":
                ubah_status(actor, "Ditolak")
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()
