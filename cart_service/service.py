from akses import butuh_login, butuh_role
from .models import Keranjang, KeranjangItem
from . import repository


# Tambah item ke keranjang: buat baru atau gabung jika keranjang sudah ada
def buat_keranjang(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    if not nim:
        raise ValueError("NIM mahasiswa tidak ditemukan")

    items = data.get("items", [])
    if not items:
        raise ValueError("Keranjang harus memiliki setidaknya 1 item")
    try:
        baru = [KeranjangItem(**item) for item in items]
    except Exception as exc:
        raise ValueError(f"Format item keranjang salah: {exc}")

    keranjangs = repository.load_keranjang()
    existing = next((k for k in keranjangs if k.get("nim") == nim), None)
    if existing is None:
        total = sum(i.harga * i.qty for i in baru)
        record = Keranjang(nim=nim, items=baru, total_harga=total).model_dump()
        keranjangs.append(record)
    else:
        gabung = {int(i["menu_id"]): dict(i) for i in existing.get("items", [])}
        for i in baru:
            if i.menu_id in gabung:
                gabung[i.menu_id]["qty"] += i.qty
            else:
                gabung[i.menu_id] = i.model_dump()
        existing["items"] = list(gabung.values())
        existing["total_harga"] = sum(
            int(i.get("harga", 0)) * int(i.get("qty", 0)) for i in existing["items"])
        record = existing

    repository.save_keranjang(keranjangs)
    return record


# Menampilkan isi keranjang berdasarkan NIM aktor
def tampilkan_keranjang(actor: dict) -> list[dict]:
    butuh_login(actor)
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    keranjang = repository.find_keranjang(nim)
    if keranjang is None:
        return []
    return [keranjang]


# Mengirim isi keranjang menjadi pesanan; stok dikurangi oleh order_service
def kirim_ke_pesanan(actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    keranjang = repository.find_keranjang(nim)
    if not keranjang or not keranjang.get("items"):
        raise ValueError("Keranjang kosong, tambah menu dulu")

    from order_service.service import create_order
    items = [{"menu_id": int(i["menu_id"]), "qty": int(i["qty"])}
             for i in keranjang["items"]]
    record = create_order({"items": items}, actor)

    # Kosongkan keranjang setelah berhasil dikirim
    keranjangs = repository.load_keranjang()
    for k in keranjangs:
        if k.get("nim") == nim:
            k["items"] = []
            k["total_harga"] = 0
    repository.save_keranjang(keranjangs)

    return record