# Uji pembuatan, penyimpanan, dan akses pesanan (unit)
import pytest

MHS = {"id": "U01", "role": "mahasiswa", "profile": {"nim": "123"},
       "token": "mahasiswa"}
TENANT = {"id": "KBA", "role": "tenant", "profile": {"nama_toko": "Kantin Bu Ani"},
          "token": "tenant"}

MENUS = [
    {"id": 1, "nama": "Nasi", "harga": 10000, "stok": 5, "id_tenant": "KBA"},
    {"id": 2, "nama": "Es Teh", "harga": 3000, "stok": 2, "id_tenant": "KBA"},
    {"id": 3, "nama": "Bakso", "harga": 12000, "stok": 1, "id_tenant": "WAR"},
    {"id": 4, "nama": "Habis", "harga": 5000, "stok": 0, "id_tenant": "KBA"},
]
TENANTS = [{"id": "KBA"}, {"id": "WAR"}]
MHS_LIST = [{"nim": "123"}]


@pytest.fixture
def svc(repo_pesanan, monkeypatch):
    # Referensi tetap; pengurangan stok diuji terpisah di menu_service
    import order_service.service as service
    monkeypatch.setattr(service, "_referensi", lambda: (MENUS, TENANTS, MHS_LIST))
    monkeypatch.setattr(service, "_kurangi_stok", lambda items: None)
    return service


def test_queue_id_per_tenant():
    import order_service.repository as repo
    assert repo.next_queue_id([], "KBA") == "KBA-01"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"},
                               {"nomor_pesanan": "KBA-02"}], "KBA") == "KBA-03"
    assert repo.next_queue_id([{"nomor_pesanan": "KBA-01"}], "WAR") == "WAR-01"


def test_create_order_beberapa_menu_satu_tenant(svc, monkeypatch):
    dipakai = []
    monkeypatch.setattr(svc, "_kurangi_stok", lambda items: dipakai.append(items))

    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 2}, {"menu_id": 2, "qty": 1}]}, MHS)

    assert rec["nomor_pesanan"] == "KBA-01"
    assert rec["id_tenant"] == "KBA"
    assert rec["nim"] == "123"
    assert [i["menu_id"] for i in rec["items"]] == [1, 2]
    assert [i["qty"] for i in rec["items"]] == [2, 1]
    assert rec["total_harga"] == 23000
    assert rec["status_pesanan"] == "disiapkan"
    assert dipakai and len(dipakai[0]) == 2


def test_create_order_tolak_stok_kurang_atau_kosong(svc):
    for items in ([{"menu_id": 1, "qty": 6}], [{"menu_id": 4, "qty": 1}],
                  [{"menu_id": 1, "qty": 1}, {"menu_id": 3, "qty": 1}]):
        with pytest.raises(ValueError):
            svc.create_order({"items": items}, MHS)


def test_create_order_kompatibel_menu_tunggal(svc):
    rec = svc.create_order({"menu_id": 1, "qty": 2}, MHS)
    assert rec["items"][0]["menu_id"] == 1
    assert rec["items"][0]["qty"] == 2
    assert rec["total_harga"] == 20000


def test_list_orders_sesuai_aktor(svc):
    svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)

    assert len(svc.list_orders(MHS)) == 1
    assert len(svc.list_orders(TENANT)) == 1
    assert svc.list_orders({"id": "T02", "role": "tenant", "token": "tenant"}) == []
    with pytest.raises(PermissionError):
        svc.list_orders(None)


def test_tenant_hanya_ubah_pesanan_miliknya(svc):
    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)

    with pytest.raises(PermissionError):
        svc.terima_pesanan(rec["nomor_pesanan"], {"id": "T02", "role": "tenant", "token": "tenant"})
    with pytest.raises(PermissionError):
        svc.ubah_status(rec["nomor_pesanan"], "dimasak", MHS)

    hasil = svc.terima_pesanan(rec["nomor_pesanan"], TENANT)
    assert hasil["status_pesanan"] == "dimasak"
    with pytest.raises(ValueError):
        svc.ubah_status(rec["nomor_pesanan"], "Ngawur", TENANT)


def test_tolak_dan_batal_kembalikan_stok(svc, monkeypatch):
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


def test_periksa_pesanan_tanpa_menyimpan(svc):
    errors = svc.periksa_pesanan({"menu_id": "x", "qty": 0}, MHS, MENUS, TENANTS, MHS_LIST)
    assert "menu_id" in errors
    assert "qty" in errors
    assert svc.periksa_pesanan({"menu_id": 1, "qty": 6}, MHS, MENUS, TENANTS, MHS_LIST)
    assert svc.list_orders(MHS) == []


def test_ubah_status_mengikuti_alur(svc):
    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)
    nomor = rec["nomor_pesanan"]

    # Tidak boleh melompat status
    with pytest.raises(ValueError):
        svc.ubah_status(nomor, "siap diambil", TENANT)

    assert svc.terima_pesanan(nomor, TENANT)["status_pesanan"] == "dimasak"
    assert svc.ubah_status(nomor, "siap diambil", TENANT)["status_pesanan"] == "siap diambil"
    assert svc.ubah_status(nomor, "selesai", TENANT)["status_pesanan"] == "selesai"
    assert svc.bisa_ubah({"status_pesanan": "selesai"}) is False

    # Status akhir tidak bisa diubah lagi
    with pytest.raises(ValueError):
        svc.ubah_status(nomor, "ditolak", TENANT)


def test_selesai_tidak_kembalikan_stok(svc, monkeypatch):
    kembali = []
    monkeypatch.setattr(svc, "_kembalikan_stok", lambda items: kembali.append(items))

    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)
    nomor = rec["nomor_pesanan"]
    svc.ubah_status(nomor, "dimasak", TENANT)
    svc.ubah_status(nomor, "siap diambil", TENANT)
    svc.ubah_status(nomor, "selesai", TENANT)
    assert kembali == []


def test_status_berikutnya(svc):
    rec = svc.create_order({"items": [{"menu_id": 1, "qty": 1}]}, MHS)
    nomor = rec["nomor_pesanan"]

    assert svc.status_berikutnya(nomor, TENANT) == ["dimasak", "ditolak"]
    svc.ubah_status(nomor, "dimasak", TENANT)
    assert svc.status_berikutnya(nomor, TENANT) == ["siap diambil", "ditolak"]
    svc.ubah_status(nomor, "siap diambil", TENANT)
    svc.ubah_status(nomor, "selesai", TENANT)
    assert svc.status_berikutnya(nomor, TENANT) == []

    with pytest.raises(PermissionError):
        svc.status_berikutnya(nomor, {"id": "T02", "role": "tenant", "token": "tenant"})
    with pytest.raises(ValueError):
        svc.status_berikutnya("XXX-99", TENANT)
