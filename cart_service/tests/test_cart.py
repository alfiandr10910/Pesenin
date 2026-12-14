# Uji keranjang: buat, tampilkan, cari, gabung, kirim ke pesanan (unit)
import pytest

from cart_service.models import KeranjangItem
from cart_service.repository import find_keranjang
from cart_service.service import buat_keranjang, kirim_ke_pesanan, tampilkan_keranjang

ACTOR = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}


def test_buat_keranjang(repo_keranjang):
    result = buat_keranjang({"items": [{"menu_id": 1, "harga": 10000, "qty": 2}]}, ACTOR)
    assert result["nim"] == "123"
    assert len(result["items"]) == 1
    assert result["items"][0]["qty"] == 2
    assert result["total_harga"] == 20000
    assert repo_keranjang.data[0]["nim"] == "123"


def test_buat_keranjang_gabung_menu_sama(repo_keranjang):
    buat_keranjang({"items": [{"menu_id": 1, "harga": 10000, "qty": 2}]}, ACTOR)
    result = buat_keranjang({"items": [{"menu_id": 1, "harga": 10000, "qty": 3}]}, ACTOR)
    assert len(result["items"]) == 1
    assert result["items"][0]["qty"] == 5
    assert result["total_harga"] == 50000


def test_tampilkan_dan_cari_keranjang(repo_keranjang):
    buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    keranjang = tampilkan_keranjang(ACTOR)
    assert len(keranjang) == 1
    assert keranjang[0]["nim"] == "123"
    assert find_keranjang("123")["nim"] == "123"
    assert find_keranjang("999") is None


def test_keranjang_item_model():
    record = KeranjangItem(menu_id=1, nama_menu="Nasi", harga=10000, qty=3).model_dump()
    assert record == {"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 3}


def test_kirim_ke_pesanan(repo_keranjang, monkeypatch):
    import order_service.service as osvc
    dipanggil = {}

    def create_order(data, actor):
        dipanggil["data"] = data
        return {"nomor_pesanan": "KBA-01", "nim": "123", "total_harga": 20000}

    monkeypatch.setattr(osvc, "create_order", create_order)
    buat_keranjang({"items": [{"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 2}]}, ACTOR)

    order = kirim_ke_pesanan(ACTOR)
    assert order["nomor_pesanan"] == "KBA-01"
    assert dipanggil["data"]["items"] == [{"menu_id": 1, "qty": 2}]
    assert find_keranjang("123")["items"] == []


def test_kirim_keranjang_kosong(repo_keranjang):
    with pytest.raises(ValueError, match="Keranjang kosong"):
        kirim_ke_pesanan(ACTOR)
