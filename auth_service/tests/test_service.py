import pytest
from jwt import ExpiredSignatureError, InvalidTokenError

from auth_service.repository import CredentialRepository
from auth_service.service import AuthService, TokenService

SECRET = "kunci-rahasia-yang-cukup-panjang-32byte!"
MHS = {"email": "Budi@mail.com", "password": "rahasia123"}
TNT = {"email": "ani@mail.com", "password": "rahasia123"}


@pytest.fixture
def tokens():
    return TokenService(secret=SECRET)


@pytest.fixture
def auth(tokens):
    return AuthService(CredentialRepository(None), tokens)


def test_register_menyembunyikan_password(auth):
    user = auth.register(MHS)
    assert set(user) == {"id", "email"}
    assert user["email"] == "budi@mail.com"


def test_register_duplikat(auth):
    auth.register(MHS)
    with pytest.raises(ValueError, match="Email sudah terdaftar"):
        auth.register(MHS)


def test_login_dan_authenticate(auth):
    auth.register(MHS)
    hasil = auth.login({"email": "budi@mail.com", "password": "rahasia123"})
    claims = auth.authenticate(hasil["access_token"])
    assert claims["sub"] == hasil["user"]["id"]


def test_login_salah(auth):
    auth.register(TNT)
    assert auth.login({"email": "ani@mail.com", "password": "salahbanget1"}) is None
    assert auth.login({"email": "tidakada@mail.com", "password": "rahasia123"}) is None


def test_get_identity(auth):
    auth.register(MHS)
    token = auth.login({"email": "budi@mail.com", "password": "rahasia123"})["access_token"]
    assert set(auth.get_identity(token)) == {"id", "email"}


def test_authenticate_token_rusak(auth):
    auth.register(MHS)
    token = auth.login({"email": "budi@mail.com", "password": "rahasia123"})["access_token"]
    with pytest.raises(InvalidTokenError):
        auth.authenticate(token[:-3] + "xxx")


def test_create_menghasilkan_string(tokens):
    token = tokens.create("user-1")
    assert isinstance(token, str)
    assert token.count(".") == 2


def test_create_dan_verify(tokens):
    payload = tokens.verify(tokens.create("user-1"))
    assert payload["sub"] == "user-1"
    assert payload["exp"] - payload["iat"] == tokens.ttl_seconds


def test_verify_token_kedaluwarsa():
    service = TokenService(secret=SECRET, ttl_seconds=-1)
    with pytest.raises(ExpiredSignatureError, match="Token sudah kedaluwarsa"):
        service.verify(service.create("user-1"))


def test_verify_token_tidak_valid(tokens):
    with pytest.raises(InvalidTokenError, match="Token tidak valid"):
        tokens.verify("token.palsu.bukan-jwt")


def test_secret_dari_environment(monkeypatch):
    monkeypatch.setenv("PESENIN_SECRET", SECRET)
    service = TokenService()
    assert service.verify(service.create("user-1"))["sub"] == "user-1"


def test_secret_acak_jika_tidak_diberikan(monkeypatch):
    monkeypatch.delenv("PESENIN_SECRET", raising=False)
    assert TokenService()._secret != TokenService()._secret
