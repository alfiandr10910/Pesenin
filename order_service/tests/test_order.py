# Uji pembuatan, penyimpanan, dan akses pesanan
import pytest

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"}}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"}}
MENUS = [{"id": 1, "nama": "Nasi", "harga": 10000, "stok": 5, "id_tenant": "KBA"}]
TENANTS = [{"id": "KBA"}]
MHS_LIST = [{"nim": "123"}]


def test_queue_id_per_tenant(tmp_path, monkeypatch):
    import order_service.repository as repo
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    assert repo.next_queue_id([], "KBA") == "KBA-01"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"},
                               {"nomor_pesanan": "KBA-02"}], "KBA") == "KBA-03"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"}], "WAR") == "WAR-01"


def test_create_order_validasi_ref(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))

    rec = svc.create_order({"menu_id": 1, "qty": 2}, MHS, MENUS, TENANTS, MHS_LIST)
    assert rec["id_pesanan"] == "KBA-01"
    assert rec["nomor_pesanan"] == "KBA-01"
    assert rec["id_tenant"] == "KBA"
    assert rec["nim"] == "123"
    assert rec["menu_id"] == 1
    assert rec["status_pesanan"] == "Dibuat"
    assert rec["total_harga"] == 20000

    with pytest.raises(ValueError):
        svc.create_order({"menu_id": 9, "qty": 1}, MHS, MENUS, TENANTS, MHS_LIST)
    with pytest.raises(ValueError):
        svc.create_order({"menu_id": 1, "qty": 0}, MHS, MENUS, TENANTS, MHS_LIST)
    with pytest.raises(PermissionError):
        svc.create_order({"menu_id": 1, "qty": 1}, TENANT, MENUS, TENANTS, MHS_LIST)


def test_create_order_ambil_referensi_dari_service_lain(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))

    rec = svc.create_order({"menu_id": 1, "qty": 2}, MHS)
    assert rec["total_harga"] == 20000
    assert rec["nomor_pesanan"] == "KBA-01"


def test_list_orders_sesuai_aktor(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    svc.create_order({"menu_id": 1, "qty": 1}, MHS)

    assert len(svc.list_orders(MHS)) == 1
    assert len(svc.list_orders(TENANT)) == 1
    assert svc.list_orders({"id": "T02", "role": "tenant"}) == []
    with pytest.raises(PermissionError):
        svc.list_orders(None)


def test_tenant_hanya_ubah_pesanan_miliknya(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    rec = svc.create_order({"menu_id": 1, "qty": 1}, MHS)

    with pytest.raises(PermissionError):
        svc.terima_pesanan(rec["nomor_pesanan"], {"id": "T02", "role": "tenant"})
    with pytest.raises(PermissionError):
        svc.ubah_status(rec["nomor_pesanan"], "Diterima", MHS)

    hasil = svc.terima_pesanan(rec["nomor_pesanan"], TENANT)
    assert hasil["status_pesanan"] == "Diterima"
    with pytest.raises(ValueError):
        svc.ubah_status(rec["nomor_pesanan"], "Ngawur", TENANT)


def test_periksa_pesanan_tanpa_menyimpan(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    errors = svc.periksa_pesanan({"menu_id": "x", "qty": 0}, MHS, MENUS, TENANTS, MHS_LIST)
    assert "menu_id" in errors
    assert "qty" in errors
    assert svc.list_orders(MHS) == []
