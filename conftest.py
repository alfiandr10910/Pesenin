# Setup bersama semua pengujian service
import pytest


class _AuthPalsu:
    # Isi token dianggap memuat role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


# Tiap test dapat token palsu dan penyimpanan di folder sementara
@pytest.fixture(autouse=True)
def _lingkungan_bersih(tmp_path, monkeypatch):
    import akses
    import cart_service.repository as crepo
    import menu_service.service as msvc
    import order_service.repository as orepo
    import rating_service.repository as rrepo
    import ulasan_service.repository as urepo

    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())

    data = tmp_path / "data"
    data.mkdir(exist_ok=True)
    monkeypatch.setattr(crepo, "KERANJANG_FILE", str(data / "keranjang.json"))
    monkeypatch.setattr(orepo, "ORDERS_FILE", str(data / "orders_data.json"))
    monkeypatch.setattr(rrepo, "RATING_FILE", str(data / "rating.json"))
    monkeypatch.setattr(urepo, "ULASAN_FILE", str(data / "ulasan.json"))
    monkeypatch.setattr(msvc, "DATA_FILE", str(data / "menus.json"))
