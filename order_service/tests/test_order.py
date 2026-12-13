# Uji pembuatan, penyimpanan, stok, dan akses pesanan
import pytest

import akses

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"},
       "token": "mahasiswa"}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"},
          "token": "tenant"}


class _AuthPalsu:
    # Anggap token berisi role-nya sendiri selama pengujian
    def verify(self, token):
        return {"sub": token, "role": token}


@pytest.fixture(autouse=True)
def _token_palsu(monkeypatch):
    monkeypatch.setattr(akses, "_auth", lambda: _AuthPalsu())

MENUS = [
    {"id": 1, "nama": "Nasi", "harga": 10000, "stok": 5, "tersedia": True, "id_tenant": "KBA"},
    {"id": 2, "nama": "Es Teh", "harga": 3000, "stok": 2, "tersedia": True, "id_tenant": "KBA"},
    {"id": 3, "nama": "Bakso", "harga": 12000, "stok": 1, "tersedia": True, "id_tenant": "WAR"},
    {"id": 4, "nama": "Habis", "harga": 5000, "stok": 0, "tersedia": False, "id_tenant": "KBA"},
]
TENANTS = [{"id": "KBA"}, {"id": "WAR"}]
MHS_LIST = [{"nim": "123"}]


def test_queue_id_per_tenant(tmp_path, monkeypatch):
    import order_service.repository as repo
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    assert repo.next_queue_id([], "KBA") == "KBA-01"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"},
                               {"nomor_pesanan": "KBA-02"}], "KBA") == "KBA-03"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"}], "WAR") == "WAR-01"


def test_kurangi_dan_tambah_stok(tmp_path, monkeypatch):
    import menu_service.service as msvc
    monkeypatch.setattr(msvc, "DATA_FILE", str(tmp_path / "menus.json"))
    msvc.simpan_menu([dict(m) for m in MENUS])

    msvc.kurangi_stok([{"menu_id": 1, "qty": 2}, {"menu_id": 2, "qty": 1}])
    stok = {m["id"]: m["stok"] for m in msvc.baca_menu()}
    assert stok[1] == 3 and stok[2] == 1

    with pytest.raises(ValueError):
        msvc.kurangi_stok([{"menu_id": 1, "qty": 99}])
    with pytest.raises(ValueError):
        msvc.kurangi_stok([{"menu_id": 4, "qty": 1}])
    with pytest.raises(ValueError):
        msvc.kurangi_stok([{"menu_id": 1, "qty": 2}, {"menu_id": 1, "qty": 2}])

    msvc.tambah_stok([{"menu_id": 1, "qty": 2}, {"menu_id": 2, "qty": 1}])
    stok = {m["id"]: m["stok"] for m in msvc.baca_menu()}
    assert stok[1] == 5 and stok[2] == 2


def test_create_order_beberapa_menu_satu_tenant(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    dipakai = []
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: dipakai.append(items))

    rec = svc.create_order(
        {"items": [{"menu_id": 1, "qty": 2}, {"menu_id": 2, "qty": 1}]},
        MHS, MENUS, TENANTS, MHS_LIST)

    assert rec["nomor_pesanan"] == "KBA-01"
    assert rec["id_tenant"] == "KBA"
    assert rec["nim"] == "123"
    assert [i["menu_id"] for i in rec["items"]] == [1, 2]
    assert [i["qty"] for i in rec["items"]] == [2, 1]
    assert rec["total_harga"] == 23000
    assert rec["status_pesanan"] == "disiapkan"
    assert dipakai and len(dipakai[0]) == 2


def test_create_order_tolak_stok_kurang_atau_kosong(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)

    with pytest.raises(ValueError):
        svc.create_order({"items": [{"menu_id": 1, "qty": 6}]}, MHS, MENUS, TENANTS, MHS_LIST)
    with pytest.raises(ValueError):
        svc.create_order({"items": [{"menu_id": 4, "qty": 1}]}, MHS, MENUS, TENANTS, MHS_LIST)
    with pytest.raises(ValueError):
        svc.create_order(
            {"items": [{"menu_id": 1, "qty": 1}, {"menu_id": 3, "qty": 1}]},
            MHS, MENUS, TENANTS, MHS_LIST)


def test_create_order_kompatibel_menu_tunggal(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)

    rec = svc.create_order({"menu_id": 1, "qty": 2}, MHS, MENUS, TENANTS, MHS_LIST)
    assert rec["items"][0]["menu_id"] == 1
    assert rec["items"][0]["qty"] == 2
    assert rec["total_harga"] == 20000


def test_create_order_ambil_referensi_dari_service_lain(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)

    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 2}]}, MHS)
    assert rec["total_harga"] == 20000
    assert rec["nomor_pesanan"] == "KBA-01"


def test_list_orders_sesuai_aktor(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)
    svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)

    assert len(svc.list_orders(MHS)) == 1
    assert len(svc.list_orders(TENANT)) == 1
    assert svc.list_orders({"id": "T02", "role": "tenant", "token": "tenant"}) == []
    with pytest.raises(PermissionError):
        svc.list_orders(None)


def test_tenant_hanya_ubah_pesanan_miliknya(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)
    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)

    with pytest.raises(PermissionError):
        svc.terima_pesanan(rec["nomor_pesanan"], {"id": "T02", "role": "tenant", "token": "tenant"})
    with pytest.raises(PermissionError):
        svc.ubah_status(rec["nomor_pesanan"], "dimasak", MHS)

    hasil = svc.terima_pesanan(rec["nomor_pesanan"], TENANT)
    assert hasil["status_pesanan"] == "dimasak"
    with pytest.raises(ValueError):
        svc.ubah_status(rec["nomor_pesanan"], "Ngawur", TENANT)


def test_tolak_dan_batal_kembalikan_stok(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(svc, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: None)
    kembali = []
    monkeypatch.setattr(svc, "_kembalikan_stok", lambda items: kembali.append(items))

    ditolak = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)
    svc.tolak_pesanan(ditolak["nomor_pesanan"], TENANT)
    assert kembali and kembali[-1][0]["menu_id"] == 1
    svc.tolak_pesanan(ditolak["nomor_pesanan"], TENANT)
    assert len(kembali) == 1

    dibatalkan = svc.create_order({"items": [{"menu_id": 2, "qty": 1}]}, MHS)
    hasil = svc.batalkan_pesanan(dibatalkan["nomor_pesanan"], MHS)
    assert hasil["status_pesanan"] == "ditolak"
    assert len(kembali) == 2
    with pytest.raises(PermissionError):
        svc.batalkan_pesanan(dibatalkan["nomor_pesanan"], {"role": "mahasiswa", "profile": {"nim": "999"}, "token": "mahasiswa"})
    with pytest.raises(ValueError):
        svc.batalkan_pesanan(dibatalkan["nomor_pesanan"], MHS)


def test_periksa_pesanan_tanpa_menyimpan(tmp_path, monkeypatch):
    import order_service.repository as repo
    import order_service.service as svc
    monkeypatch.setattr(repo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    errors = svc.periksa_pesanan({"menu_id": "x", "qty": 0}, MHS, MENUS, TENANTS, MHS_LIST)
    assert "menu_id" in errors
    assert "qty" in errors
    assert svc.periksa_pesanan({"menu_id": 1, "qty": 6}, MHS, MENUS, TENANTS, MHS_LIST)
    assert svc.list_orders(MHS) == []
