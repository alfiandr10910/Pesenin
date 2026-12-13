from .models import Rating
from . import repository
from akses import butuh_login, butuh_role


# Memberi rating (skor 1-5) untuk satu makanan (sub-order) di pesanan yang sudah Selesai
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

    # list_orders memfilter ke pesanan milik mahasiswa ini
    from order_service.service import list_orders
    order = next((o for o in list_orders(actor)
                  if o.get("id_pesanan") == id_pesanan), None)
    if order is None:
        raise ValueError("Pesanan ini bukan milik NIM ini")

    menu_ids = {int(i.get("menu_id", 0)) for i in order.get("items", [])}
    if id_menu not in menu_ids:
        raise ValueError("Menu ini tidak ada di pesanan")

    if order.get("status_pesanan") != "selesai":
        raise ValueError("Hanya pesanan berstatus Selesai yang bisa dinilai")

    if repository.find_rating_by_order_menu(id_pesanan, nim, id_menu):
        raise ValueError("Sudah memberikan rating untuk makanan ini di pesanan ini")

    rating = Rating(id_pesanan=id_pesanan, nim=nim, id_menu=id_menu, skor_rating=skor)
    record = rating.model_dump()

    ratings = repository.load_rating()
    ratings.append(record)
    repository.save_rating(ratings)

    return record


# Ringkasan rating satu menu: jumlah tiap skor (1-5) dan rata-ratanya
def ringkasan_rating(id_menu: int) -> dict:
    hitung = {skor: 0 for skor in range(1, 6)}
    for r in repository.load_rating():
        if int(r.get("id_menu", 0)) == int(id_menu):
            skor = int(r.get("skor_rating", 0))
            if skor in hitung:
                hitung[skor] += 1
    total = sum(hitung.values())
    rata = round(sum(s * n for s, n in hitung.items()) / total, 2) if total else 0.0
    return {"id_menu": int(id_menu), "total": total, "rata_rata": rata, "count": hitung}