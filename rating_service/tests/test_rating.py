# Uji rating: mahasiswa menilai per makanan (sub-order) setelah pesanan Selesai
import pytest

import order_service.service as osvc
import rating_service.repository as rrepo
from rating_service.service import berikan_rating, ringkasan_rating

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"},
          "token": "tenant"}
MENUS = [{"id": 1, "id_tenant": "KBA", "nama": "Nasi", "harga": 10000,
          "stok": 5, "tersedia": True}]
TENANTS = [{"id": "KBA"}]
MHS_LIST = [{"nim": "123"}]


@pytest.fixture(autouse=True)
def _stok(monkeypatch):
    monkeypatch.setattr(osvc, "_kurangi_stok", lambda items: None)
    monkeypatch.setattr(osvc, "_kembalikan_stok", lambda items: None)


# Buat pesanan milik MHS lalu tandai Selesai
def _pesanan_selesai() -> dict:
    order = osvc.create_order({"items": [{"menu_id": 1, "qty": 1}]},
                              MHS, MENUS, TENANTS, MHS_LIST)
    osvc.ubah_status(order["nomor_pesanan"], "selesai", TENANT)
    return order


def test_berikan_rating():
    order = _pesanan_selesai()
    result = berikan_rating(
        {"id_pesanan": order["id_pesanan"], "id_menu": 1, "skor_rating": 5}, MHS)
    assert result["skor_rating"] == 5
    assert result["nim"] == "123"
    assert result["id_pesanan"] == order["id_pesanan"]
    assert len(rrepo.load_rating()) == 1


def test_rating_already_exists():
    order = _pesanan_selesai()
    berikan_rating({"id_pesanan": order["id_pesanan"], "id_menu": 1, "skor_rating": 4}, MHS)
    with pytest.raises(ValueError, match="Sudah memberikan rating"):
        berikan_rating(
            {"id_pesanan": order["id_pesanan"], "id_menu": 1, "skor_rating": 3}, MHS)


def test_rating_belum_selesai():
    order = osvc.create_order({"items": [{"menu_id": 1, "qty": 1}]},
                              MHS, MENUS, TENANTS, MHS_LIST)
    with pytest.raises(ValueError, match="Selesai"):
        berikan_rating(
            {"id_pesanan": order["id_pesanan"], "id_menu": 1, "skor_rating": 5}, MHS)


def test_rating_menu_bukan_bagian_pesanan():
    order = _pesanan_selesai()
    with pytest.raises(ValueError, match="tidak ada di pesanan"):
        berikan_rating(
            {"id_pesanan": order["id_pesanan"], "id_menu": 999, "skor_rating": 5}, MHS)


def test_ringkasan_rating():
    rrepo.save_rating([
        {"id_rating": "r1", "id_pesanan": "KBA-01", "nim": "123", "id_menu": 1, "skor_rating": 5},
        {"id_rating": "r2", "id_pesanan": "KBA-02", "nim": "123", "id_menu": 1, "skor_rating": 4},
        {"id_rating": "r3", "id_pesanan": "KBA-03", "nim": "123", "id_menu": 1, "skor_rating": 5},
        {"id_rating": "r4", "id_pesanan": "KBA-04", "nim": "123", "id_menu": 2, "skor_rating": 3},
    ])
    r = ringkasan_rating(1)
    assert r["total"] == 3
    assert r["count"] == {1: 0, 2: 0, 3: 0, 4: 1, 5: 2}
    assert r["rata_rata"] == 4.67
    assert ringkasan_rating(99)["total"] == 0
