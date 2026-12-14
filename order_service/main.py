import tui
from akses import butuh_login
from . import service

JUDUL = "Pesanan"
KATEGORI = "Pesanan"
PERAN = ("mahasiswa", "tenant")

STATUS = ["disiapkan", "dimasak", "siap diambil", "ditolak", "selesai"]


# Susun pilihan aksi pesanan; aksi ubah status butuh pesanan berstatus disiapkan
def _aksi(tenant: bool, bisa_aksi: bool):
    if tenant:
        return [
            tui.opsi("Pesanan masuk", "daftar pesanan untukmu"),
            tui.opsi("Ubah status", "ubah status pesanan", aktif=bisa_aksi,
                     alasan="tidak ada pesanan disiapkan"),
            tui.opsi("Terima pesanan", "tandai sedang dimasak", aktif=bisa_aksi,
                     alasan="tidak ada pesanan disiapkan"),
            tui.opsi("Tolak pesanan", "tolak pesanan masuk", aktif=bisa_aksi,
                     alasan="tidak ada pesanan disiapkan"),
            tui.opsi("Kembali"),
        ]
    return [
        tui.opsi("Lihat menu", "daftar menu per tenant"),
        tui.opsi("Pesan makanan", "buat pesanan baru"),
        tui.opsi("Pesanan saya", "status pesananmu"),
        tui.opsi("Batalkan pesanan", "batalkan pesanan disiapkan", aktif=bisa_aksi,
                 alasan="tidak ada pesanan disiapkan"),
        tui.opsi("Kembali"),
    ]


# Minta input teks lalu rapikan spasinya
def _tanya_teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Ringkas item pesanan menjadi teks
def _ringkas_items(order: dict) -> str:
    items = order.get("items", [])
    if not items:
        return f"{order.get('nama_menu', '')} x{order.get('qty', 0)}"
    return ", ".join(f"{i.get('nama_menu', '')} x{i.get('qty', 0)}" for i in items)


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
            f"{nomor} - tenant {o.get('id_tenant', '-')} - nim {o.get('nim', '-')} "
            f"- {_ringkas_items(o)} "
            f"- {o.get('status_pesanan', '-')} - Rp{o.get('total_harga', 0):,}"
        )


# Pesan beberapa menu dari satu tenant sebagai satu nomor pesanan
def buat_order(actor: dict) -> None:
    items = []
    id_tenant = None
    while True:
        tui.daftar_menu(service.menu_per_tenant())
        fields = [("menu_id", "Menu ID", "teks"), ("qty", "Qty", "teks")]
        data = tui.form(fields, lambda isi: service.periksa_pesanan(isi, actor))
        if data is None:
            return
        menu = service.cari_menu(int(data["menu_id"]))
        if menu is None:
            tui.gagal("Menu tidak ditemukan")
            continue
        tenant = str(menu.get("id_tenant", ""))
        if id_tenant is None:
            id_tenant = tenant
        elif tenant != id_tenant:
            tui.gagal("Semua menu dalam satu pesanan harus dari tenant yang sama")
            continue
        items.append({"menu_id": int(data["menu_id"]), "qty": int(data["qty"])})
        if not tui.konfirmasi("Tambah menu lain dari tenant ini?", default=False):
            break

    try:
        record = service.create_order({"items": items}, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(
        f"Pesanan {record['nomor_pesanan']} dibuat untuk tenant "
        f"{record['id_tenant']} - total Rp{record['total_harga']:,}"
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


# Batalkan pesanan milik mahasiswa
def batalkan_order(actor: dict) -> None:
    nomor = _tanya_teks("Nomor pesanan yang dibatalkan:")
    if nomor is None:
        return
    try:
        order = service.batalkan_pesanan(nomor, actor)
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))
        return
    tui.ok(f"Pesanan {order['nomor_pesanan']} dibatalkan, stok dikembalikan")


# Tampilkan menu pesanan sesuai role
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Buat dan pantau pesanan")
    tenant = actor["role"] == "tenant"
    try:
        while True:
            orders = service.list_orders(actor)
            bisa_aksi = any(o.get("status_pesanan") == "disiapkan" for o in orders)
            pilih = tui.pilih("Pesanan - pilih aksi:", _aksi(tenant, bisa_aksi))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat menu":
                tui.daftar_menu(service.menu_per_tenant())
            elif pilih == "Pesan makanan":
                buat_order(actor)
            elif pilih == "Pesanan saya" or pilih == "Pesanan masuk":
                show_orders(actor)
            elif pilih == "Batalkan pesanan":
                batalkan_order(actor)
            elif pilih == "Ubah status":
                ubah_status(actor)
            elif pilih == "Terima pesanan":
                ubah_status(actor, "dimasak")
            elif pilih == "Tolak pesanan":
                ubah_status(actor, "ditolak")
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()
