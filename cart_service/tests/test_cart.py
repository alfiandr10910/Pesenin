# Uji keranjang: validasi, tambah, gabung, dan kirim ke pesanan (unit)
import pytest

from cart_service.models import KeranjangItem

ACTOR = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin"}, "token": "tenant"}

MENUS = [
    {"id": 1, "id_tenant": "KBA", "nama": "Nasi", "kategori": "Makanan",
     "deskripsi": "x", "harga": 10000, "stok": 5},
    {"id": 2, "id_tenant": "KBA", "nama": "Es Teh", "kategori": "Minuman",
     "deskripsi": "y", "harga": 3000, "stok": 2},
]


@pytest.fixture
def svc(repo_keranjang, monkeypatch):
    import cart_service.service as service
    monkeypatch.setattr(service, "_menus", lambda: MENUS)
    return service


def test_keranjang_item_model():
    record = KeranjangItem(menu_id=1, nama_menu="Nasi", harga=10000, qty=3).model_dump()
    assert record == {"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 3}


def test_buat_keranjang(svc, repo_keranjang):
    result = svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    assert result["nim"] == "123"
    assert result["items"][0]["nama_menu"] == "Nasi"
    assert result["items"][0]["qty"] == 2
    assert result["jumlah_item"] == 2
    assert result["total_harga"] == 20000
    assert repo_keranjang.data[0]["nim"] == "123"


def test_buat_keranjang_gabung_menu_sama(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    result = svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 3}]}, ACTOR)
    assert len(result["items"]) == 1
    assert result["items"][0]["qty"] == 5
    assert result["jumlah_item"] == 5
    assert result["total_harga"] == 50000


def test_harga_diambil_dari_menu_bukan_input(svc):
    result = svc.buat_keranjang(
        {"items": [{"menu_id": 1, "qty": 1, "nama_menu": "Palsu", "harga": 1}]}, ACTOR)
    assert result["items"][0]["nama_menu"] == "Nasi"
    assert result["items"][0]["harga"] == 10000


def test_keranjang_saya(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    from cart_service.repository import find_keranjang

    keranjang = svc.keranjang_saya(ACTOR)
    assert keranjang["nim"] == "123"
    assert find_keranjang("123")["nim"] == "123"
    assert find_keranjang("999") is None
    assert svc.keranjang_saya({"id": "U02", "role": "mahasiswa",
                               "profile": {"nim": "999"}, "token": "mahasiswa"}) is None


@pytest.mark.parametrize("data, key", [
    ({"menu_id": "x", "qty": 1}, "menu_id"),
    ({"menu_id": 1, "qty": 0}, "qty"),
    ({"menu_id": 99, "qty": 1}, "menu_id"),
    ({"menu_id": 2, "qty": 5}, "qty"),
])
def test_periksa_item(svc, data, key):
    assert key in svc.periksa_item(data, ACTOR)
    assert svc.periksa_item({"menu_id": 1, "qty": 1}, ACTOR) == {}


def test_buat_keranjang_tolak_item_invalid(svc):
    with pytest.raises(ValueError):
        svc.buat_keranjang({"items": [{"menu_id": 99, "qty": 1}]}, ACTOR)
    with pytest.raises(ValueError):
        svc.buat_keranjang({"items": []}, ACTOR)


def test_hanya_mahasiswa(svc):
    with pytest.raises(PermissionError):
        svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 1}]}, TENANT)
    with pytest.raises(PermissionError):
        svc.kirim_ke_pesanan(TENANT)


def test_kirim_ke_pesanan(svc, monkeypatch):
    import order_service.service as osvc
    dipanggil = {}

    def create_order(data, actor):
        dipanggil["data"] = data
        return {"nomor_pesanan": "KBA-01", "nim": "123", "total_harga": 20000}

    monkeypatch.setattr(osvc, "create_order", create_order)
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    order = svc.kirim_ke_pesanan(ACTOR)
    assert order["nomor_pesanan"] == "KBA-01"
    assert dipanggil["data"]["items"] == [{"menu_id": 1, "qty": 2}]

    keranjang = svc.keranjang_saya(ACTOR)
    assert keranjang["items"] == []
    assert keranjang["jumlah_item"] == 0
    assert keranjang["total_harga"] == 0


def test_kirim_keranjang_kosong(svc):
    with pytest.raises(ValueError, match="Keranjang kosong"):
        svc.kirim_ke_pesanan(ACTOR)


def test_ubah_qty(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    result = svc.ubah_qty(1, 3, ACTOR)
    assert result["items"][0]["qty"] == 3
    assert result["jumlah_item"] == 3
    assert result["total_harga"] == 30000


@pytest.mark.parametrize("qty", [0, -1, 6])
def test_ubah_qty_tolak_invalid(svc, qty):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    with pytest.raises(ValueError):
        svc.ubah_qty(1, qty, ACTOR)


def test_ubah_qty_menu_tidak_ada(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    with pytest.raises(ValueError):
        svc.ubah_qty(2, 1, ACTOR)


def test_hapus_item(svc):
    svc.buat_keranjang(
        {"items": [{"menu_id": 1, "qty": 2}, {"menu_id": 2, "qty": 1}]}, ACTOR)

    result = svc.hapus_item(1, ACTOR)
    assert [i["menu_id"] for i in result["items"]] == [2]
    assert result["jumlah_item"] == 1
    assert result["total_harga"] == 3000


def test_hapus_item_terakhir(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    result = svc.hapus_item(1, ACTOR)
    assert result["items"] == []
    assert result["jumlah_item"] == 0
    assert result["total_harga"] == 0


def test_hapus_item_tidak_ada(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)
    with pytest.raises(ValueError):
        svc.hapus_item(2, ACTOR)
    with pytest.raises(ValueError):
        svc.ubah_qty(1, 1, {"id": "U02", "role": "mahasiswa",
                            "profile": {"nim": "999"}, "token": "mahasiswa"})


def test_edit_hanya_mahasiswa(svc):
    with pytest.raises(PermissionError):
        svc.ubah_qty(1, 1, TENANT)
    with pytest.raises(PermissionError):
        svc.hapus_item(1, TENANT)


def test_periksa_ubah(svc):
    svc.buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, ACTOR)

    assert svc.periksa_ubah({"menu_id": 1, "qty": 3}, ACTOR) == {}
    assert "qty" in svc.periksa_ubah({"menu_id": 1, "qty": 0}, ACTOR)
    assert "menu_id" in svc.periksa_ubah({"menu_id": 2, "qty": 1}, ACTOR)
