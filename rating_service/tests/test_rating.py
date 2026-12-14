# Uji rating: mahasiswa menilai per makanan pada pesanan Selesai (unit)
import pytest

import order_service.service as osvc
import rating_service.repository as rrepo
from rating_service.service import berikan_rating, ringkasan_rating

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}


def _pesanan(status="selesai"):
    return {
        "id_pesanan": "KBA-01", "nomor_pesanan": "KBA-01", "nim": "123",
        "id_tenant": "KBA", "status_pesanan": status,
        "items": [{"menu_id": 1, "nama_menu": "Nasi", "harga": 10000, "qty": 1}],
    }


@pytest.fixture
def pesanan_selesai(monkeypatch):
    order = _pesanan()
    monkeypatch.setattr(osvc, "list_orders", lambda actor: [order])
    return order


def test_berikan_rating(pesanan_selesai, repo_rating):
    result = berikan_rating(
        {"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 5}, MHS)
    assert result["skor_rating"] == 5
    assert result["nim"] == "123"
    assert result["id_pesanan"] == "KBA-01"
    assert len(rrepo.load_rating()) == 1


def test_rating_sudah_ada(pesanan_selesai, repo_rating):
    berikan_rating({"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 4}, MHS)
    with pytest.raises(ValueError, match="Sudah memberikan rating"):
        berikan_rating({"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 3}, MHS)


def test_rating_belum_selesai(monkeypatch, repo_rating):
    monkeypatch.setattr(osvc, "list_orders", lambda actor: [_pesanan("disiapkan")])
    with pytest.raises(ValueError, match="Selesai"):
        berikan_rating({"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 5}, MHS)


def test_rating_menu_bukan_bagian_pesanan(pesanan_selesai, repo_rating):
    with pytest.raises(ValueError, match="tidak ada di pesanan"):
        berikan_rating({"id_pesanan": "KBA-01", "id_menu": 999, "skor_rating": 5}, MHS)


def test_rating_pesanan_bukan_miliknya(monkeypatch, repo_rating):
    monkeypatch.setattr(osvc, "list_orders", lambda actor: [])
    with pytest.raises(ValueError, match="bukan milik NIM"):
        berikan_rating({"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 5}, MHS)


@pytest.mark.parametrize("data, pesan", [
    ({"id_pesanan": "", "id_menu": 1, "skor_rating": 5}, "id_pesanan wajib diisi"),
    ({"id_pesanan": "KBA-01", "id_menu": 0, "skor_rating": 5}, "id_menu harus angka positif"),
    ({"id_pesanan": "KBA-01", "id_menu": 1, "skor_rating": 9}, "Skor rating harus 1-5"),
])
def test_rating_validasi(data, pesan):
    with pytest.raises(ValueError, match=pesan):
        berikan_rating(data, MHS)


def test_ringkasan_rating(repo_rating):
    repo_rating.data = [
        {"id_rating": "r1", "id_pesanan": "KBA-01", "nim": "123", "id_menu": 1, "skor_rating": 5},
        {"id_rating": "r2", "id_pesanan": "KBA-02", "nim": "123", "id_menu": 1, "skor_rating": 4},
        {"id_rating": "r3", "id_pesanan": "KBA-03", "nim": "123", "id_menu": 1, "skor_rating": 5},
        {"id_rating": "r4", "id_pesanan": "KBA-04", "nim": "123", "id_menu": 2, "skor_rating": 3},
    ]
    r = ringkasan_rating(1)
    assert r["total"] == 3
    assert r["count"] == {1: 0, 2: 0, 3: 0, 4: 1, 5: 2}
    assert r["rata_rata"] == 4.67
    assert ringkasan_rating(99)["total"] == 0
