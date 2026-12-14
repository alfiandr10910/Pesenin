# Uji integrasi lintas service: daftar -> pesan -> rating -> ulasan pakai file sementara
MHS = {"nim": "2613693", "nama_lengkap": "Budi", "nomor_telepon": "081234567890",
       "email": "budi@mail.com", "password": "rahasia123"}
TNT = {"nama_toko": "Kantin Bu Ani", "nama_pemilik": "Ani", "nomor_kontak": "081298765432",
       "deskripsi_toko": "Nasi dan lauk", "email": "ani@mail.com", "password": "rahasia123"}


def test_alur_pesan_rating_ulasan(tmp_path, monkeypatch):
    import akses
    from auth_service.repository import TokenRepository
    from auth_service.service import AuthService
    from user_service.repository import UserRepository
    from user_service.service import UserService

    # Arahkan semua penyimpanan ke folder sementara
    import cart_service.repository as crepo
    import menu_service.service as msvc
    import order_service.repository as orepo
    import rating_service.repository as rrepo
    import ulasan_service.repository as urepo

    monkeypatch.setattr(crepo, "KERANJANG_FILE", str(tmp_path / "keranjang.json"))
    monkeypatch.setattr(msvc, "DATA_FILE", str(tmp_path / "menus.json"))
    monkeypatch.setattr(orepo, "ORDERS_FILE", str(tmp_path / "orders.json"))
    monkeypatch.setattr(rrepo, "RATING_FILE", str(tmp_path / "rating.json"))
    monkeypatch.setattr(urepo, "ULASAN_FILE", str(tmp_path / "ulasan.json"))

    auth = AuthService(TokenRepository(str(tmp_path / "cred.json")),
                       secret="rahasia-yang-cukup-panjang-32byte!!")
    monkeypatch.setattr(akses, "_auth", lambda: auth)

    users = UserService(UserRepository(str(tmp_path / "users.json")))
    monkeypatch.setattr("user_service.service.user_service_default", lambda: users)

    def masuk(user):
        token = auth.set({"user_id": user["id"], "role": user["role"]})["access_token"]
        return {**user, "token": token}

    from cart_service.service import buat_keranjang, kirim_ke_pesanan
    from menu_service.service import baca_menu, tambah_menu
    from order_service.service import ubah_status
    from rating_service.service import berikan_rating
    from ulasan_service.service import buat_ulasan

    mhs_user = users.register_mahasiswa(MHS)
    tenant_user = users.register_tenant(TNT)

    # Tenant menambah menu (stok 5)
    menu = tambah_menu({"nama": "Nasi Goreng", "kategori": "Makanan",
                        "deskripsi": "Enak", "harga": 10000, "stok": 5},
                       masuk(tenant_user))
    assert baca_menu()[0]["stok"] == 5

    # Mahasiswa isi keranjang lalu kirim jadi pesanan (stok turun 3)
    mhs = masuk(mhs_user)
    buat_keranjang({"items": [{"menu_id": menu["id"], "nama_menu": "Nasi Goreng",
                               "harga": 10000, "qty": 2}]}, mhs)
    order = kirim_ke_pesanan(mhs)
    assert order["nomor_pesanan"] == "KBA-01"
    assert baca_menu()[0]["stok"] == 3

    # Tenant selesaikan pesanan mengikuti alur, lalu mahasiswa beri rating dan ulasan
    tenant = masuk(tenant_user)
    ubah_status(order["nomor_pesanan"], "dimasak", tenant)
    ubah_status(order["nomor_pesanan"], "siap diambil", tenant)
    ubah_status(order["nomor_pesanan"], "selesai", tenant)

    mhs = masuk(mhs_user)
    rating = berikan_rating({"id_pesanan": order["id_pesanan"],
                             "id_menu": menu["id"], "skor_rating": 5}, mhs)
    assert rating["skor_rating"] == 5
    ulasan = buat_ulasan({"id_tenant": tenant_user["id"], "komentar": "Enak!"}, mhs)
    assert ulasan["id_tenant"] == "KBA"
