# Uji registrasi, ubah, hapus, dan validasi user
import json

import pytest

from user_service.errors import (DuplicateError, UserNotFoundError,
                                 ValidationError)
from user_service.repository import UserRepository
from user_service.service import UserService

MHS = dict(nim="2613693", nama_lengkap="Budi",
           nomor_telepon="081234567890", email="Budi@mail.com",
           password="rahasia123")
TNT = dict(nama_toko="Kantin Bu Ani", nama_pemilik="Ani",
           nomor_kontak="081298765432", deskripsi_toko="Nasi dan lauk",
           email="ani@mail.com", password="rahasia123")


@pytest.fixture
def service():
    return UserService(UserRepository(None))


def test_registrasi_mahasiswa(service):
    user = service.register_mahasiswa(MHS)

    assert user["role"] == "mahasiswa"
    assert user["email"] == "budi@mail.com"
    assert user["profile"]["nim"] == "2613693"
    assert user["profile"]["nama_lengkap"] == "Budi"
    assert "password_hash" not in user


def test_registrasi_tenant(service):
    user = service.register_tenant(TNT)

    assert user["role"] == "tenant"
    assert user["profile"]["nama_toko"] == "Kantin Bu Ani"


def test_validasi_input(service):
    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa({
            **MHS,
            "nim": "abc",
            "nama_lengkap": "",
            "nomor_telepon": "123",
            "email": "bukan-email",
        })

    errors = exc.value.errors
    assert "nim" in errors
    assert "nama_lengkap" in errors
    assert "nomor_telepon" in errors
    assert "email" in errors


def test_validasi_field_wajib(service):
    data = dict(MHS)
    data.pop("nama_lengkap")

    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa(data)

    assert exc.value.errors["nama_lengkap"] == "Nama lengkap wajib diisi"


def test_email_dan_nim_harus_unik(service):
    service.register_mahasiswa(MHS)

    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa(MHS)
    assert "email" in exc.value.errors
    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa({**MHS, "email": "lain@mail.com"})
    assert "nim" in exc.value.errors
    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa({**MHS, "nim": "1234567"})
    assert "email" in exc.value.errors


def test_daftar_user_dan_filter_peran(service):
    service.register_mahasiswa(MHS)
    service.register_tenant(TNT)

    assert len(service.list_users()) == 2
    assert len(service.list_users("mahasiswa")) == 1
    assert service.list_users("tenant")[0]["email"] == "ani@mail.com"


def test_lihat_user_tidak_ditemukan(service):
    with pytest.raises(UserNotFoundError):
        service.get_user("tidak-ada")


def test_ubah_user(service):
    user = service.register_mahasiswa(MHS)

    updated = service.update_user(user["id"], {
        "nomor_telepon": "081399998888",
        "email": "budi.baru@mail.com",
    })

    assert updated["profile"]["nomor_telepon"] == "081399998888"
    assert updated["email"] == "budi.baru@mail.com"
    assert updated["profile"]["nim"] == "2613693"


def test_ubah_user_validasi_dan_duplikat(service):
    budi = service.register_mahasiswa(MHS)
    ani = service.register_tenant(TNT)

    with pytest.raises(ValidationError) as exc:
        service.update_user(budi["id"], {"nim": "salah"})
    assert "nim" in exc.value.errors

    with pytest.raises(DuplicateError):
        service.update_user(ani["id"], {"email": "budi@mail.com"})


def test_hapus_user(service):
    user = service.register_mahasiswa(MHS)

    deleted = service.delete_user(user["id"])
    assert deleted["id"] == user["id"]
    assert service.list_users() == []
    with pytest.raises(UserNotFoundError):
        service.get_user(user["id"])


def test_kode_tenant_tiga_huruf_dan_unik(service):
    ani = service.register_tenant(TNT)
    assert ani["id"] == "KBA"

    lain = service.register_tenant({**TNT, "email": "toko@mail.com",
                                    "nama_toko": "Kantin Bu Ani"})
    assert len(lain["id"]) == 3
    assert lain["id"] != ani["id"]


def test_data_tersimpan_dengan_password_ter_hash(tmp_path):
    path = tmp_path / "users.json"
    service = UserService(UserRepository(str(path)))
    service.register_mahasiswa(MHS)

    isi_file = json.loads(path.read_text(encoding="utf-8"))
    assert isi_file[0]["email"] == "budi@mail.com"
    assert isi_file[0]["password_hash"] != MHS["password"]
    assert "$" in isi_file[0]["password_hash"]

    service_lain = UserService(UserRepository(str(path)))
    assert service_lain.get_user(isi_file[0]["id"])["role"] == "mahasiswa"


def test_login_benar_dan_salah(service):
    service.register_mahasiswa(MHS)

    user = service.authenticate({"email": "Budi@mail.com", "password": "rahasia123"})
    assert user["email"] == "budi@mail.com"

    with pytest.raises(ValidationError):
        service.authenticate({"email": "budi@mail.com", "password": "salah"})


def test_password_minimal_enam_karakter(service):
    with pytest.raises(ValidationError) as exc:
        service.register_mahasiswa({**MHS, "password": "123"})
    assert "password" in exc.value.errors


def test_hanya_boleh_akses_profil_sendiri(service):
    budi = service.register_mahasiswa(MHS)
    ani = service.register_tenant(TNT)

    with pytest.raises(PermissionError):
        service.get_user(budi["id"], ani)
    assert service.get_user(budi["id"], budi)["email"] == "budi@mail.com"


def test_ganti_password(service):
    budi = service.register_mahasiswa(MHS)
    service.update_user(budi["id"], {"password": "barubaru"}, budi)

    with pytest.raises(ValidationError):
        service.authenticate({"email": "budi@mail.com", "password": "rahasia123"})
    assert service.authenticate({"email": "budi@mail.com", "password": "barubaru"})


def test_periksa_registrasi_tanpa_menyimpan(service):
    errors = service.periksa_registrasi(
        "mahasiswa", {**MHS, "nim": "abc", "password": "123"})
    assert "nim" in errors
    assert "password" in errors
    assert service.list_users() == []


def test_periksa_update_tanpa_menyimpan(service):
    budi = service.register_mahasiswa(MHS)
    errors = service.periksa_update(budi["id"], {"nim": "salah"}, budi)
    assert "nim" in errors
    assert service.get_user(budi["id"], budi)["profile"]["nim"] == "2613693"
