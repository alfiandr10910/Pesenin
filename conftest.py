# Fixture bersama untuk pengujian unit service
import pytest


class _AuthPalsu:
    # Isi token dianggap memuat role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


@pytest.fixture(autouse=True)
def auth_palsu(monkeypatch):
    import akses
    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())


class _Store:
    # Penyimpanan in-memory pengganti file JSON
    def __init__(self, data=None):
        self.data = data if data is not None else []


def _pasang(monkeypatch, module, load_name, save_name):
    store = _Store()
    monkeypatch.setattr(module, load_name, lambda: store.data)
    monkeypatch.setattr(module, save_name, lambda data: setattr(store, "data", data))
    return store


@pytest.fixture
def repo_menu(monkeypatch):
    import menu_service.service as msvc
    return _pasang(monkeypatch, msvc, "baca_menu", "simpan_menu")


@pytest.fixture
def repo_pesanan(monkeypatch):
    import order_service.repository as orepo
    return _pasang(monkeypatch, orepo, "load_orders", "save_orders")


@pytest.fixture
def repo_keranjang(monkeypatch):
    import cart_service.repository as crepo
    return _pasang(monkeypatch, crepo, "load_keranjang", "save_keranjang")


@pytest.fixture
def repo_rating(monkeypatch):
    import rating_service.repository as rrepo
    return _pasang(monkeypatch, rrepo, "load_rating", "save_rating")


@pytest.fixture
def repo_ulasan(monkeypatch):
    import ulasan_service.repository as urepo
    return _pasang(monkeypatch, urepo, "load_ulasan", "save_ulasan")
