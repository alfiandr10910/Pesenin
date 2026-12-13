from .models import Ulasan
from . import repository
from akses import butuh_login, butuh_role


# Memverifikasi login aktor
def butuh_login(actor: dict):
    from akses import butuh_login
    butuh_login(actor)


# Memverifikasi role aktor
def butuh_role(actor: dict, role: str):
    from akses import butuh_role
    butuh_role(actor, role)


# Membuat ulasan restoran (hanya untuk mahasiswa yang pernah order min 1 makanan dari tenant terkiti)
def buat_ulasan(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    id_tenant = str(data.get("id_tenant", "")).strip()
    komentar = str(data.get("komentar", "")).strip()

    if not komentar:
        raise ValueError("Komentar ulasan wajib diisi")

    # Cek pernah order minimal 1 makanan dari tenant ini
    from order_service.service import list_orders
    orders = list_orders(actor)
    pernah_order = False
    for o in orders:
        if o.get("id_tenant") == id_tenant and o.get("nim") == nim:
            pernah_order = True
            break

    if not pernah_order:
        raise ValueError("Harus pernah setidaknya order 1 makanan dari tenant terkiti")

    ulasan_baru = Ulasan(
        id_tenant=id_tenant,
        nim=nim,
        komentar=komentar,
    )
    record = ulasan_baru.model_dump()

    ulasan_lama = repository.load_ulasan()
    ulasan_lama.append(record)
    repository.save_ulasan(ulasan_lama)

    return record