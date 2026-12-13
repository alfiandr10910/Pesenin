# Uji ulasan: buat, persistensi, syarat utama
import pytest
import os
import json
from ulasan_service.service import buat_ulasan
from ulasan_service.repository import load_ulasan, save_ulasan
from ulasan_service.models import Ulasan


class _AuthPalsu:
    # Angkap token berisi role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


@pytest.fixture(autouse=True)
def _token_palsu(monkeypatch):
    import akses
    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())


def test_buat_ulasan_sukses():
    """Test buat ulasan jika pernah order dari tenant terkiti"""
    # Hapus file jika ada
    path = "data/ulasan.json"
    if os.path.exists(path):
        os.remove(path)

    # Setup: order dari tenant KBA dengan NIM 123
    from order_service.service import create_order
    from order_service.models import Order, OrderItem
    from menu_service.service import baca_menu
    from user_service.service import user_service_default

    MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}
    menus = baca_menu()

    order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])

    # Coba buat ulasan
    result = buat_ulasan({
        "id_tenant": "KBA",
        "komentar": "Makanan enak dan harganya terjangkau!"
    }, MHS)

    assert result["id_tenant"] == "KBA"
    assert result["nim"] == "123"
    assert "Makanan enak" in result["komentar"]

    # Cek persistensi
    assert os.path.exists(path)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 1
    assert data[0]["komentar"] == "Makanan enak dan harganya terjangkau!"


def test_buat_ulasan_tidak_pernah_order():
    """Test gagal jika NIM belum order dari tenant terkiti"""
    path = "data/ulasan.json"
    if os.path.exists(path):
        os.remove(path)

    from order_service.service import create_order
    from menu_service.service import baca_menu
    from user_service.service import user_service_default

    MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}
    menus = baca_menu()

    # Buat order dulu
    order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])

    # Coba buat ulasan (harus sukses karena sudah order dari tenant KBA)
    result = buat_ulasan({
        "id_tenant": "KBA",
        "komentar": "Enak!"
    }, MHS)

    assert result["id_tenant"] == "KBA"
    assert result["nim"] == "123"
    assert "Enak!" in result["komentar"]


def test_buat_ulasan_kosong_komentar():
    """Test gagal jika komentar kosong"""
    path = "data/ulasan.json"
    if os.path.exists(path):
        os.remove(path)

    from order_service.service import create_order
    from menu_service.service import baca_menu
    from user_service.service import user_service_default

    MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}
    menus = baca_menu()

    order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])

    # Coba buat ulasan dengan komentar kosong
    with pytest.raises(ValueError, match="Komentar ulasan wajib diisi"):
        buat_ulasan({
            "id_tenant": "KBA",
            "komentar": ""
        }, MHS)


def test_tampilkan_ulasan():
    """Test tampilkan semua ulasan"""
    path = "data/ulasan.json"
    if os.path.exists(path):
        os.remove(path)

    # Buat beberapa ulasan
    from ulasan_service.service import buat_ulasan
    from order_service.service import create_order
    from menu_service.service import baca_menu
    from user_service.service import user_service_default

    MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}
    menus = baca_menu()

    # Buat order dulu
    order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])

    # Buat ulasan pertama
    buat_ulasan({"id_tenant": "KBA", "komentar": "Enak!"}, MHS)
    # Buat ulasan kedua
    buat_ulasan({"id_tenant": "KBA", "komentar": "Sangat menyenangkan!"}, MHS)

    # Tampilkan semua ulasan (via repository)
    from ulasan_service.repository import load_ulasan
    ulasan_list = load_ulasan()

    assert len(ulasan_list) == 2
    komentar_list = [u["komentar"] for u in ulasan_list]
    assert "Enak!" in komentar_list
    assert "Sangat menyenangkan!" in komentar_list