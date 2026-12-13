import tui
from akses import butuh_login
from . import service

JUDUL = "Ulasan"
KATEGORI = "Ulasan & Rating"
PERAN = ("mahasiswa", "tenant")


# Susun pilihan aksi ulasan; buat ulasan hanya untuk mahasiswa yang pernah order
def _aksi(mahasiswa: bool, bisa_buat: bool):
    aksi = [tui.opsi("Lihat ulasan", "ulasan tenant")]
    if mahasiswa:
        aksi.append(tui.opsi("Buat ulasan", "tulis ulasan tenant", aktif=bisa_buat,
                             alasan="belum pernah order"))
    aksi.append(tui.opsi("Kembali"))
    return aksi


# Tampilkan ulasan; tenant hanya melihat ulasan tokonya sendiri
def lihat_ulasan(actor: dict) -> None:
    id_tenant = actor["id"] if actor.get("role") == "tenant" else None
    ulasans = service.daftar_ulasan(id_tenant)
    tui.judul("Ulasan")
    if not ulasans:
        tui.info("Belum ada ulasan.")
        return
    for u in ulasans:
        tui.info(f"{u.get('id_tenant')} - {u.get('nim')} - {u.get('komentar', '')[:80]}")


# Buat ulasan; pilih hanya dari tenant yang pernah diorder
def buat_ulasan(actor: dict) -> None:
    pilihan = service.tenant_pernah_order(actor)
    if not pilihan:
        tui.info("Belum ada tenant yang pernah kamu order. Pesan dulu sebelum memberi ulasan.")
        return
    id_tenant = tui.pilih("Pilih tenant:", pilihan + ["Batal"])
    if id_tenant in (None, "Batal"):
        return
    komentar = tui.tanya("Komentar ulasan:")
    if komentar is None:
        return
    try:
        record = service.buat_ulasan(
            {"id_tenant": id_tenant, "komentar": komentar.strip()}, actor)
        tui.ok(f"Ulasan berhasil dibuat: {record['id_ulasan']}")
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))


# Jalankan menu ulasan
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Beri dan lihat ulasan restoran")
    mahasiswa = actor.get("role") != "tenant"
    try:
        while True:
            bisa_buat = bool(service.tenant_pernah_order(actor)) if mahasiswa else False
            pilih = tui.pilih("Ulasan - pilih aksi:", _aksi(mahasiswa, bisa_buat))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat ulasan":
                lihat_ulasan(actor)
            elif pilih == "Buat ulasan":
                buat_ulasan(actor)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()