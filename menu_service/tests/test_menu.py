# Uji menu: validasi, kelola milik tenant, cari/filter/detail, stok (unit)
import pytest

from menu_service.service import (
    cari_menu,
    detail_menu,
    edit_menu,
    filter_kategori,
    hapus_menu,
    kurangi_stok,
    menu_untuk,
    periksa_menu,
    tambah_menu,
    tambah_stok,
)

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}

BARU = {"nama": "Mie Ayam", "kategori": "Makanan", "deskripsi": "Spesial", "harga": 12000, "stok": 8}

AWAL = [
    {"id": 1, "id_tenant": "KBA", "nama": "Nasi Goreng", "kategori": "Makanan", "deskripsi": "Spesial", "harga": 15000, "stok": 10},
    {"id": 2, "id_tenant": "KBA", "nama": "Es Teh", "kategori": "Minuman", "deskripsi": "Manis", "harga": 5000, "stok": 5},
    {"id": 3, "id_tenant": "WAR", "nama": "Bakso", "kategori": "Makanan", "deskripsi": "Sapi", "harga": 12000, "stok": 1},
    {"id": 4, "id_tenant": "KBA", "nama": "Habis", "kategori": "Minuman", "deskripsi": "Kosong", "harga": 3000, "stok": 0},
]


@pytest.fixture
def isi(repo_menu):
    repo_menu.data = [dict(m) for m in AWAL]
    return repo_menu


def test_validasi_menu():
    errors = periksa_menu({"nama": "", "kategori": "", "deskripsi": "", "harga": "", "stok": ""})
    assert set(errors) == {"nama", "kategori", "deskripsi", "harga", "stok"}
    assert periksa_menu(BARU) == {}
    errors = periksa_menu({**BARU, "harga": "abc", "stok": -1})
    assert errors["harga"] == "Harga harus angka"
    assert errors["stok"] == "Stok tidak boleh negatif"


def test_tambah_edit_hapus_menu(repo_menu):
    menu = tambah_menu(BARU, TENANT)
    assert menu == {"id": 1, "id_tenant": "KBA", **BARU}
    assert "tersedia" not in menu
    assert repo_menu.data == [menu]

    ubah = edit_menu(1, {"harga": 13000, "stok": 0}, TENANT)
    assert ubah["harga"] == 13000
    assert ubah["stok"] == 0

    hapus_menu(1, TENANT)
    assert repo_menu.data == []


def test_menu_terbatas_pada_pemilik(isi):
    with pytest.raises(PermissionError):
        edit_menu(3, {"harga": 1}, TENANT)
    with pytest.raises(PermissionError):
        hapus_menu(3, TENANT)
    with pytest.raises(PermissionError):
        tambah_menu(BARU, MHS)
    assert isi.data[2]["nama"] == "Bakso"


def test_cari_filter_dan_detail(isi):
    assert [m["id"] for m in cari_menu("nas")] == [1]
    assert [m["id"] for m in filter_kategori("makanan")] == [1, 3]
    assert [m["id"] for m in cari_menu("", "KBA")] == [1, 2, 4]
    assert detail_menu(3)["nama"] == "Bakso"
    with pytest.raises(ValueError):
        detail_menu(99)


def test_kurangi_dan_tambah_stok(isi):
    kurangi_stok([{"menu_id": 1, "qty": 3}, {"menu_id": 1, "qty": 2}])
    assert {m["id"]: m["stok"] for m in isi.data}[1] == 5
    with pytest.raises(ValueError):
        kurangi_stok([{"menu_id": 2, "qty": 99}])
    with pytest.raises(ValueError):
        kurangi_stok([{"menu_id": 4, "qty": 1}])
    with pytest.raises(ValueError):
        kurangi_stok([{"menu_id": 99, "qty": 1}])
    tambah_stok([{"menu_id": 1, "qty": 2}])
    assert {m["id"]: m["stok"] for m in isi.data}[1] == 7


def test_menu_untuk_sesuai_role(isi):
    assert len(menu_untuk(MHS)) == 4
    assert [m["id"] for m in menu_untuk(TENANT)] == [1, 2, 4]
    with pytest.raises(PermissionError):
        menu_untuk(None)
