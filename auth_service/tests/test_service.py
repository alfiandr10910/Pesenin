# Uji terbitkan dan verifikasi token
import pytest
from jwt import ExpiredSignatureError, InvalidTokenError

from auth_service.repository import TokenRepository
from auth_service.service import AuthService

SECRET = "kunci-rahasia-yang-cukup-panjang-32byte!"
UID = "user-1"


@pytest.fixture
def auth():
    return AuthService(TokenRepository(None), secret=SECRET)


def test_set_mengembalikan_dan_menyimpan_token(auth):
    hasil = auth.set({"user_id": UID})
    assert hasil["access_token"].count(".") == 2
    assert hasil["user_id"] == UID
    assert auth.get() == hasil["access_token"]


def test_set_menimpa_token_lama(auth):
    lama = auth.set({"user_id": UID})["access_token"]
    baru = auth.set({"user_id": "user-2"})["access_token"]
    assert auth.get() == baru
    with pytest.raises(InvalidTokenError, match="Token tidak terdaftar"):
        auth.verify(lama)


def test_set_user_id_kosong(auth):
    with pytest.raises(ValueError, match="User ID wajib diisi"):
        auth.set({"user_id": "  "})


def test_verify_token_tersimpan(auth):
    token = auth.set({"user_id": UID})["access_token"]
    payload = auth.verify(token)
    assert payload["sub"] == UID
    assert payload["exp"] - payload["iat"] == auth.ttl_seconds


def test_verify_token_tidak_terdaftar(auth):
    lain = AuthService(TokenRepository(None), secret=SECRET)
    token = lain.set({"user_id": UID})["access_token"]
    with pytest.raises(InvalidTokenError, match="Token tidak terdaftar"):
        auth.verify(token)


def test_verify_token_rusak(auth):
    token = auth.set({"user_id": UID})["access_token"]
    with pytest.raises(InvalidTokenError):
        auth.verify(token[:-3] + "xxx")


def test_verify_token_kedaluwarsa():
    service = AuthService(TokenRepository(None), secret=SECRET, ttl_seconds=-1)
    token = service.set({"user_id": UID})["access_token"]
    with pytest.raises(ExpiredSignatureError, match="Token sudah kedaluwarsa"):
        service.verify(token)


def test_secret_dari_environment(monkeypatch):
    monkeypatch.setenv("PESENIN_SECRET", SECRET)
    service = AuthService(TokenRepository(None))
    token = service.set({"user_id": UID})["access_token"]
    assert service.verify(token)["sub"] == UID
