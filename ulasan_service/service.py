from akses import butuh_role
from .models import Ulasan
from . import repository


# Kode tenant yang pernah diorder mahasiswa ini (dipakai sebagai syarat ulasan)
def tenant_pernah_order(actor: dict) -> list[str]:
    from order_service.service import list_orders
    return sorted({o.get("id_tenant") for o in list_orders(actor) if o.get("id_tenant")})


# Membuat ulasan restoran: hanya mahasiswa, dan hanya untuk tenant yang pernah ia order
def buat_ulasan(data: dict, actor: dict) -> dict:
    butuh_role(actor, "mahasiswa")
    nim = str(actor.get("profile", {}).get("nim", "")).strip()
    id_tenant = str(data.get("id_tenant", "")).strip()
    komentar = str(data.get("komentar", "")).strip()

    if not id_tenant:
        raise ValueError("Kode tenant wajib diisi")
    if not komentar:
        raise ValueError("Komentar ulasan wajib diisi")
    if id_tenant not in tenant_pernah_order(actor):
        raise ValueError("Harus pernah order dari tenant ini sebelum memberi ulasan")

    ulasan = Ulasan(id_tenant=id_tenant, nim=nim, komentar=komentar).model_dump()
    semua = repository.load_ulasan()
    semua.append(ulasan)
    repository.save_ulasan(semua)
    return ulasan


# Daftar ulasan, bisa disaring per tenant
def daftar_ulasan(id_tenant: str | None = None) -> list[dict]:
    ulasans = repository.load_ulasan()
    return [u for u in ulasans if id_tenant is None or u.get("id_tenant") == id_tenant]