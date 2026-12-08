import pytest

from auth_service.errors import TokenError
from auth_service.token_service import TokenService

SECRET = "rahasia-untuk-test-minimal-32-byte-ya"


def test_token_valid_bisa_dibaca():
    svc = TokenService(SECRET)
    token = svc.create("user-1", "tenant")
    isi = svc.verify(token)
    assert isi["sub"] == "user-1"
    assert isi["role"] == "tenant"


def test_token_kedaluwarsa_ditolak():
    svc = TokenService(SECRET, ttl_seconds=-1)
    token = svc.create("user-1", "tenant")
    with pytest.raises(TokenError):
        svc.verify(token)


def test_token_dirusak_ditolak():
    svc = TokenService(SECRET)
    token = svc.create("user-1", "tenant")
    token_rusak = token[:-3] + "xxx"
    with pytest.raises(TokenError):
        svc.verify(token_rusak)


def test_token_dengan_secret_lain_ditolak():
    token = TokenService(SECRET).create("user-1", "tenant")
    service_lain = TokenService("secret-lain-yang-panjangnya-32-byte-juga")
    with pytest.raises(TokenError):
        service_lain.verify(token)


def test_token_asal_asalan_ditolak():
    svc = TokenService(SECRET)
    with pytest.raises(TokenError):
        svc.verify("ini-bukan-token")
