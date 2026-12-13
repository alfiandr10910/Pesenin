# Uji pembuatan dan penyimpanan pesanan
import json
import pytest


def test_queue_id_rollover(tmp_path, monkeypatch):
    import order_service.repository as repo
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    assert repo.next_queue_id([]) == "A-01"
    assert repo.next_queue_id([{"nomor_pesanan": "A-01"}, {"nomor_pesanan": "A-02"}]) == "A-03"
    assert repo.next_queue_id([{"nomor_pesanan": "A-99"}]) == "B-01"


def test_create_order_validasi_ref(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    menus = [{"id_menu": 1, "nama_menu": "Nasi", "harga": 10000, "stok": 5}]
    tenants = [{"id_tenant": "T01"}]
    mhs = [{"nim": "123"}]

    rec = svc.create_order({"id_tenant": "T01", "nim": "123", "menu_id": 1, "qty": 2}, menus, tenants, mhs)
    assert rec["id_pesanan"] == "A-01"
    assert rec["nomor_pesanan"] == "A-01"
    assert rec["id_tenant"] == "T01"
    assert rec["nim"] == "123"
    assert rec["menu_id"] == 1
    assert rec["status_pesanan"] == "Dibuat"
    assert rec["total_harga"] == 20000

    with pytest.raises(ValueError):
        svc.create_order({"id_tenant": "T99", "nim": "123", "menu_id": 1, "qty": 1}, menus, tenants, mhs)
    with pytest.raises(ValueError):
        svc.create_order({"id_tenant": "T01", "nim": "999", "menu_id": 1, "qty": 1}, menus, tenants, mhs)
    with pytest.raises(ValueError):
        svc.create_order({"id_tenant": "T01", "nim": "123", "menu_id": 9, "qty": 1}, menus, tenants, mhs)
