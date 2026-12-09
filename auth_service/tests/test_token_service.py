import pytest
from jwt import ExpiredSignatureError, InvalidTokenError

from auth_service.token_service import TokenService

SECRET = "kunci-rahasia-yang-cukup-panjang-32byte!"


@pytest.fixture
def service():
    return TokenService(secret=SECRET)


def test_create_menghasilkan_string(service):
    token = service.create("user-1")
    assert isinstance(token, str), "Token yang dibuat harus bertipe string"
    assert token.count(".") == 2, "Harus memiliki 2 pembatas dan 3 bagian"


def test_create_dan_verify(service):
    token = service.create("user-1")
    payload = service.verify(token)
    assert payload["sub"] == "user-1", "Payload harus berisi sub yang sama dengan yang diberikan saat membuat token"
    assert payload["exp"] - payload["iat"] == service.ttl_seconds, "Token harus memiliki TTL yang sama dengan yang diberikan saat membuat TokenService"


def test_verify_token_kedaluwarsa():
    service = TokenService(secret=SECRET, ttl_seconds=-1)
    token = service.create("user-1")
    with pytest.raises(ExpiredSignatureError, match="Token sudah kedaluwarsa, silakan login ulang"):
        service.verify(token)


def test_verify_token_tidak_valid(service):
    with pytest.raises(InvalidTokenError, match="Token tidak valid"):
        service.verify("token.palsu.bukan-jwt")


def test_verify_secret_berbeda(service):
    token = TokenService(secret="kunci-rahasia-yang-cukup-panjang-32byte!-namun-palsu").create("user-1")
    with pytest.raises(InvalidTokenError, match="Token tidak valid" ):
        service.verify(token)


def test_secret_dari_environment(monkeypatch):
    monkeypatch.setenv("PESENIN_SECRET", SECRET)
    service = TokenService()
    assert service.verify(service.create("user-1"))["sub"] == "user-1"


def test_secret_acak_jika_tidak_diberikan(monkeypatch):
    monkeypatch.delenv("PESENIN_SECRET", raising=False)
    assert TokenService()._secret != TokenService()._secret
