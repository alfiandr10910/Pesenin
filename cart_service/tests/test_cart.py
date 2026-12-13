# Uji keranjang: buat, tampilkan, persistensi
import pytest
import os
import json
import akses
from cart_service.service import buat_keranjang, tampilkan_keranjang
from cart_service.repository import load_keranjang, save_keranjang, find_keranjang
from cart_service.models import Keranjang, KeranjangItem


class _AuthPalsu:
    # Angkap token berisi role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


@pytest.fixture(autouse=True)
def _token_palsu(monkeypatch):
    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())


def test_buat_keranjang():
    """Test membuat keranjang baru"""
    # Hapus file jika ada
    path = "data/keranjang.json"
    if os.path.exists(path):
        os.remove(path)

    actor = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}

    result = buat_keranjang({"items": [{"menu_id": 1, "harga": 10000, "qty": 2}]}, actor)
    assert result["nim"] == "123"
    assert len(result["items"]) == 1
    assert result["items"][0]["qty"] == 2
    assert result["total_harga"] == 20000

    # Cek persistensi ke file
    assert os.path.exists(path)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    assert len(data) == 1
    assert data[0]["nim"] == "123"


def test_tampilkan_keranjang():
    """Test menampilkan keranjang"""
    path = "data/keranjang.json"
    if os.path.exists(path):
        os.remove(path)

    actor = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, actor)

    keranjang = tampilkan_keranjang(actor)
    assert len(keranjang) == 1
    assert keranjang[0]["nim"] == "123"


def test_find_keranjang():
    """Test find keranjang by NIM"""
    path = "data/keranjang.json"
    if os.path.exists(path):
        os.remove(path)

    actor = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
    buat_keranjang({"items": [{"menu_id": 1, "qty": 2}]}, actor)

    found = find_keranjang("123")
    assert found is not None
    assert found["nim"] == "123"

    # NIM yang salah
    assert find_keranjang("999") is None


def test_keranjang_item_model():
    """Test model KeranjangItem"""
    item = KeranjangItem(menu_id=1, nama_menu="Nasi", harga=10000, qty=3)
    record = item.model_dump()
    assert record == {"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 3}