# Uji ulasan: buat, persistensi, syarat harus pernah order (unit)
import pytest

import order_service.service as osvc
import ulasan_service.repository as urepo
from ulasan_service.service import buat_ulasan, daftar_ulasan

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}, "token": "mahasiswa"}


@pytest.fixture
def pernah_order(monkeypatch):
    monkeypatch.setattr(osvc, "list_orders",
                        lambda actor: [{"id_tenant": "KBA", "nim": "123"}])


def test_buat_ulasan_sukses(pernah_order, repo_ulasan):
    result = buat_ulasan(
        {"id_tenant": "KBA", "komentar": "Makanan enak dan harganya terjangkau!"}, MHS)
    assert result["id_tenant"] == "KBA"
    assert result["nim"] == "123"
    assert "Makanan enak" in result["komentar"]
    assert len(urepo.load_ulasan()) == 1


def test_buat_ulasan_tidak_pernah_order(monkeypatch, repo_ulasan):
    monkeypatch.setattr(osvc, "list_orders", lambda actor: [])
    with pytest.raises(ValueError, match="pernah order"):
        buat_ulasan({"id_tenant": "KBA", "komentar": "Enak!"}, MHS)


@pytest.mark.parametrize("data, pesan", [
    ({"id_tenant": "", "komentar": "Enak!"}, "Kode tenant wajib diisi"),
    ({"id_tenant": "KBA", "komentar": ""}, "Komentar ulasan wajib diisi"),
])
def test_buat_ulasan_validasi(data, pesan):
    with pytest.raises(ValueError, match=pesan):
        buat_ulasan(data, MHS)


def test_dua_ulasan_tersimpan(pernah_order, repo_ulasan):
    buat_ulasan({"id_tenant": "KBA", "komentar": "Enak!"}, MHS)
    buat_ulasan({"id_tenant": "KBA", "komentar": "Sangat menyenangkan!"}, MHS)

    komentar = [u["komentar"] for u in urepo.load_ulasan()]
    assert len(komentar) == 2
    assert "Enak!" in komentar
    assert "Sangat menyenangkan!" in komentar


def test_daftar_ulasan_per_tenant(repo_ulasan):
    urepo.save_ulasan([
        {"id_ulasan": "u1", "id_tenant": "KBA", "nim": "123", "komentar": "Enak"},
        {"id_ulasan": "u2", "id_tenant": "WPB", "nim": "123", "komentar": "Biasa"},
    ])
    assert len(daftar_ulasan()) == 2
    assert [u["id_tenant"] for u in daftar_ulasan("KBA")] == ["KBA"]
