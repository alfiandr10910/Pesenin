# Uji keranjang: buat, tampilkan, cari, model, kirim ke pesanan
from cart_service.models import KeranjangItem
from cart_service.repository import find_keranjang, load_keranjang
from cart_service.service import buat_keranjang, kirim_ke_pesanan, tampilkan_keranjang

ACTOR = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}


def test_buat_keranjang():
    result = buat_keranjang({"items": [{"menu_id": 1, "harga": 10000, "qty": 2}]}, ACTOR)
    assert result["nim"] == "123"
    assert len(result["items"]) == 1
    assert result["items"][0]["qty"] == 2
    assert result["total_harga"] == 20000
    assert load_keranjang()[0]["nim"] == "123"


def test_tampilkan_dan_cari_keranjang():
    buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    keranjang = tampilkan_keranjang(ACTOR)
    assert len(keranjang) == 1
    assert keranjang[0]["nim"] == "123"
    assert find_keranjang("123")["nim"] == "123"
    assert find_keranjang("999") is None


def test_keranjang_item_model():
    record = KeranjangItem(menu_id=1, nama_menu="Nasi", harga=10000, qty=3).model_dump()
    assert record == {"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 3}


def test_kirim_ke_pesanan(monkeypatch):
    import menu_service.service as msvc
    import order_service.service as osvc

    msvc.simpan_menu([{"id": 1, "id_tenant": "KBA", "nama": "Nasi", "harga": 10000,
                       "stok": 5, "tersedia": True}])
    monkeypatch.setattr(osvc, "_referensi", lambda: ([
        {"id": 1, "id_tenant": "KBA", "nama": "Nasi", "harga": 10000,
         "stok": 5, "tersedia": True}], [{"id": "KBA"}], [{"nim": "123"}]))
    buat_keranjang({"items": [{"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 2}]}, ACTOR)

    order = kirim_ke_pesanan(ACTOR)
    assert order["nomor_pesanan"] == "KBA-01"
    assert order["nim"] == "123"
    assert order["total_harga"] == 20000
    assert msvc.baca_menu()[0]["stok"] == 3
    assert find_keranjang("123")["items"] == []
