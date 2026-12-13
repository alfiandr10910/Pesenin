# Uji validasi model token
import pytest

from auth_service.models import Token


def test_token_menolak_kosong():
    with pytest.raises(ValueError):
        Token(token="  ")
