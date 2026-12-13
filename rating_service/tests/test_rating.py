# Uji rating: berikan rating, persistensi
import pytest
import os
import json
import tempfile
import akses
from rating_service.service import berikan_rating
from rating_service.repository import load_rating, save_rating, find_rating_by_order_menu
from rating_service.models import Rating


class _AuthPalsu:
    # Angkap token berisi role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


@pytest.fixture(autouse=True)
def _token_palsu(monkeypatch):
    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())


def test_berikan_rating(monkeypatch):
    """Test memberikan rating pada pesanan yang statusnya Selesai"""
    # Hapus file jika ada
    path = "data/rating.json"
    if os.path.exists(path):
        os.remove(path)

    # Monkeypatch ORDERS_FILE ke file sementara
    import order_service.repository as repo_mod
    original_file = repo_mod.ORDERS_FILE

    # Gunakan file sementara untuk orders
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
    tmp.write("[]")
    tmp.close()
    repo_mod.ORDERS_FILE = tmp.name

    try:
        from order_service.service import create_order, ubah_status
        from menu_service.service import baca_menu

        MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
        TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}

        menus = baca_menu()

        # Create order
        order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])
        # Ubah status ke selesai
        ubah_status(order["nomor_pesanan"], "selesai", TENANT)

        # Beri rating
        result = berikan_rating({
            "id_pesanan": order["id_pesanan"],
            "id_menu": 1,
            "skor_rating": 5
        }, MHS)

        assert result["skor_rating"] == 5
        assert result["id_pesanan"] == order["id_pesanan"]
        assert result["nim"] == "123"

        # Cek persistensi
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0]["skor_rating"] == 5
    finally:
        repo_mod.ORDERS_FILE = original_file


def test_rating_already_exists(monkeypatch):
    """Test rating sudah ada tidak boleh duplicate"""
    path = "data/rating.json"
    if os.path.exists(path):
        os.remove(path)

    import order_service.repository as repo_mod
    original_file = repo_mod.ORDERS_FILE
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
    tmp.write("[]")
    tmp.close()
    repo_mod.ORDERS_FILE = tmp.name

    try:
        from order_service.service import create_order, ubah_status
        from menu_service.service import baca_menu

        MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
        TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}

        menus = baca_menu()

        # Create order
        order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [TENANT], [{"nim": "123"}])
        # Ubah status ke selesai
        ubah_status(order["nomor_pesanan"], "selesai", TENANT)

        # Beri rating pertama
        berikan_rating({
            "id_pesanan": order["id_pesanan"],
            "id_menu": 1,
            "skor_rating": 4
        }, MHS)

        # Coba beri rating lagi (harus error)
        with pytest.raises(ValueError, match="Sudah memberikan rating"):
            berikan_rating({
                "id_pesanan": order["id_pesanan"],
                "id_menu": 1,
                "skor_rating": 3
            }, MHS)
    finally:
        repo_mod.ORDERS_FILE = original_file


def test_rating_belum_selesai(monkeypatch):
    """Test rating gagal jika pesanan belum Selesai"""
    path = "data/rating.json"
    if os.path.exists(path):
        os.remove(path)

    import order_service.repository as repo_mod
    original_file = repo_mod.ORDERS_FILE
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
    tmp.write("[]")
    tmp.close()
    repo_mod.ORDERS_FILE = tmp.name

    try:
        from order_service.service import create_order
        from menu_service.service import baca_menu

        MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}
        menus = baca_menu()

        # Create order (status awal adalah "disiapkan")
        order = create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS, menus, [{"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}, "token": "tenant"}], [{"nim": "123"}])

        # Coba rating (harus error karena belum selesai)
        berikan_rating({
            "id_pesanan": order["id_pesanan"],
            "id_menu": 1,
            "skor_rating": 5
        }, MHS)
        assert False, "harus raise ValueError"
    except ValueError as e:
        assert "Selesai" in str(e)
    finally:
        repo_mod.ORDERS_FILE = original_file