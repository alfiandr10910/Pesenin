import json
import pytest

from menu_service import service as menu_service


@pytest.fixture
def data_menu(tmp_path, monkeypatch):
    """Menyiapkan data JSON sementara untuk testing."""
    file_json = tmp_path / "menus.json"

    data_awal = [
        {
            "id": 1,
            "tenant_id": "tenant_1",
            "nama": "Nasi Goreng",
            "kategori": "Makanan Berat",
            "harga": 15000,
            "deskripsi": "Nasi goreng spesial",
            "stok": 10
        },
        {
            "id": 2,
            "tenant_id": "tenant_2",
            "nama": "Es Teh",
            "kategori": "Minuman",
            "harga": 5000,
            "deskripsi": "Es teh manis",
            "stok": 5
        }
    ]

    file_json.write_text(
        json.dumps(data_awal),
        encoding="utf-8"
    )

    monkeypatch.setattr(
        menu_service,
        "DATA_FILE",
        str(file_json)
    )

    return file_json


def test_baca_menu(data_menu):
    hasil = menu_service.baca_menu()

    assert len(hasil) == 2
    assert hasil[0]["nama"] == "Nasi Goreng"


def test_simpan_menu(data_menu):
    data_baru = [{"id": 3, "nama": "Mie Ayam"}]

    menu_service.simpan_menu(data_baru)

    hasil = menu_service.baca_menu()

    assert hasil == data_baru


def test_tampilkan_menu(data_menu, capsys):
    menu_service.tampilkan_menu("tenant_1")

    hasil = capsys.readouterr()

    assert "Nasi Goreng" in hasil.out
    assert "Es Teh" not in hasil.out
    assert "Tersedia" in hasil.out


def test_tambah_menu_berhasil(data_menu):
    menu_service.tambah_menu(
        "tenant_1",
        "Mie Ayam",
        "Makanan Berat",
        12000,
        "Mie ayam spesial",
        10
    )

    hasil = menu_service.baca_menu()

    assert len(hasil) == 3
    assert hasil[2]["nama"] == "Mie Ayam"
    assert hasil[2]["stok"] == 10
    assert "tersedia" not in hasil[2]


def test_tambah_menu_harga_negatif(data_menu):
    menu_service.tambah_menu(
        "tenant_1",
        "Mie Ayam",
        "Makanan Berat",
        -1000,
        "Mie ayam",
        10
    )

    assert len(menu_service.baca_menu()) == 2


def test_tambah_menu_stok_negatif(data_menu):
    menu_service.tambah_menu(
        "tenant_1",
        "Mie Ayam",
        "Makanan Berat",
        12000,
        "Mie ayam",
        -5
    )

    assert len(menu_service.baca_menu()) == 2


def test_cari_menu(data_menu, capsys):
    menu_service.cari_menu("tenant_1", "nasi")

    hasil = capsys.readouterr()

    assert "Nasi Goreng" in hasil.out


def test_filter_kategori(data_menu, capsys):
    menu_service.filter_kategori(
        "tenant_1",
        "Makanan Berat"
    )

    hasil = capsys.readouterr()

    assert "Nasi Goreng" in hasil.out


def test_edit_menu_berhasil(data_menu):
    menu_service.edit_menu(
        "tenant_1",
        1,
        "Nasi Goreng Spesial",
        "Makanan Berat",
        20000,
        "Nasi goreng spesial"
    )

    hasil = menu_service.baca_menu()

    assert hasil[0]["nama"] == "Nasi Goreng Spesial"
    assert hasil[0]["harga"] == 20000


def test_edit_menu_tenant_lain(data_menu):
    menu_service.edit_menu(
        "tenant_1",
        2,
        "Es Teh Baru",
        "Minuman",
        7000,
        "Es teh baru"
    )

    hasil = menu_service.baca_menu()

    assert hasil[1]["nama"] == "Es Teh"


def test_hapus_menu_berhasil(data_menu):
    menu_service.hapus_menu("tenant_1", 1)

    hasil = menu_service.baca_menu()

    assert len(hasil) == 1
    assert hasil[0]["nama"] == "Es Teh"


def test_update_stok_berhasil(data_menu):
    menu_service.update_stok("tenant_1", 1, 20)

    hasil = menu_service.baca_menu()

    assert hasil[0]["stok"] == 20
    assert "tersedia" not in hasil[0]


def test_update_stok_negatif(data_menu):
    menu_service.update_stok("tenant_1", 1, -5)

    hasil = menu_service.baca_menu()

    assert hasil[0]["stok"] == 10


def test_detail_menu(data_menu, capsys):
    menu_service.detail_menu("tenant_1", 1)

    hasil = capsys.readouterr()

    assert "Nasi Goreng" in hasil.out
    assert "Nasi goreng spesial" in hasil.out
    assert "Tersedia" in hasil.out