import tui
from akses import butuh_login, butuh_role
from . import service

JUDUL = "Rating"
KATEGORI = "Ulasan & Rating"
PERAN = ("mahasiswa",)


# Susun pilihan aksi rating; beri rating butuh pesanan yang sudah selesai
def _aksi(ada_pesanan: bool):
    return [
        tui.opsi("Beri rating", "nilai makanan pesanan selesai", aktif=ada_pesanan,
                 alasan="belum ada pesanan selesai"),
        tui.opsi("Lihat rating", "rating yang sudah kamu beri"),
        tui.opsi("Kembali"),
    ]


# Pesanan milik mahasiswa yang sudah Selesai
def _pesanan_selesai(actor: dict) -> list[dict]:
    from order_service.service import list_orders
    return [o for o in list_orders(actor) if o.get("status_pesanan") == "selesai"]


# Tampilkan rating yang sudah diberikan mahasiswa ini
def lihat_rating(actor: dict) -> None:
    from .repository import load_rating
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    ratings = [r for r in load_rating() if r.get("nim") == nim]
    tui.judul("Rating Saya")
    if not ratings:
        tui.info("Belum ada rating.")
        return
    for r in ratings:
        tui.info(f"{r.get('id_pesanan')} - menu {r.get('id_menu')} - {r.get('skor_rating')}/5")


# Beri rating satu makanan pada pesanan yang sudah selesai
def beri_rating(actor: dict) -> None:
    pesanan = _pesanan_selesai(actor)
    tui.judul("Pesanan Selesai")
    if not pesanan:
        tui.info("Belum ada pesanan selesai untuk dinilai.")
        return
    for o in pesanan:
        items = ", ".join(f"{i.get('nama_menu')} ({i.get('menu_id')})" for i in o.get("items", []))
        tui.info(f"{o.get('nomor_pesanan')} - {items}")

    nomor = tui.tanya("Nomor pesanan:")
    if nomor is None:
        return
    nomor = nomor.strip()
    order = next((o for o in pesanan
                  if nomor in (o.get("nomor_pesanan"), o.get("id_pesanan"))), None)
    if order is None:
        tui.gagal("Pesanan tidak ditemukan atau belum selesai")
        return

    for i in order.get("items", []):
        tui.info(f"  menu {i.get('menu_id')} - {i.get('nama_menu')}")
    menu_id = tui.tanya("Menu ID yang dinilai:")
    if menu_id is None:
        return
    skor = tui.tanya("Skor (1-5):")
    if skor is None:
        return
    try:
        record = service.berikan_rating(
            {"id_pesanan": order["id_pesanan"], "id_menu": int(menu_id), "skor_rating": int(skor)},
            actor,
        )
        tui.ok(f"Rating tersimpan: menu {record['id_menu']} = {record['skor_rating']}/5")
    except (ValueError, PermissionError) as exc:
        tui.gagal(str(exc))


# Jalankan menu rating untuk mahasiswa
def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    butuh_role(actor, "mahasiswa")
    tui.banner(JUDUL, "Beri rating makanan setelah pesanan selesai")
    try:
        while True:
            pilih = tui.pilih("Rating - pilih aksi:",
                              _aksi(bool(_pesanan_selesai(actor))))
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Beri rating":
                beri_rating(actor)
            elif pilih == "Lihat rating":
                lihat_rating(actor)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()