from .models import Rating
from . import repository
from akses import butuh_login, butuh_role


# Memberikan rating (skor 1-5) untuk makanan dalam pesanan yang status Selesai
def berikan_rating(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    id_pesanan = str(data.get("id_pesanan", "")).strip()
    id_menu = int(data.get("id_menu", 0))
    skor = int(data.get("skor_rating", 0))

    if not id_pesanan:
        raise ValueError("id_pesanan wajib diisi")
    if id_menu <= 0:
        raise ValueError("id_menu harus angka positif")
    if skor < 1 or skor > 5:
        raise ValueError("Skor rating harus 1-5")

    # Cek order milik mahasiswa ini
    from order_service.service import list_orders
    orders = list_orders(actor)
    order_terdapat = False
    for o in orders:
        if o.get("id_pesanan") == id_pesanan and o.get("nim") == nim:
            order_terdapat = True
            break

    if not order_terdapat:
        raise ValueError("Pesanan ini bukan milik NIM ini")

    # Cek rating sudah ada untuk order & menu ini
    sudah_ada = repository.find_rating_by_order_menu(id_pesanan, nim, id_menu)
    if sudah_ada:
        raise ValueError("Sudah memberikan rating untuk makanan ini di pesanan ini")

    # Cek pesanan status selesai (lihat semua order, filter by status)
    from order_service.service import list_orders
    all_orders = list_orders(actor)
    order_selesai_terdapat = False
    for o in all_orders:
        if o.get("id_pesanan") == id_pesanan and o.get("status_pesanan") == "selesai":
            order_selesai_terdapat = True
            break

    if not order_selesai_terdapat:
        raise ValueError("Hanya pesanan berstatus Selesai yang bisa dinilai")

    rating = Rating(
        id_pesanan=id_pesanan,
        nim=nim,
        id_menu=id_menu,
        skor_rating=skor,
    )
    record = rating.model_dump()

    ratings = repository.load_rating()
    ratings.append(record)
    repository.save_rating(ratings)

    return record