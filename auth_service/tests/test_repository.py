# Uji penyimpanan token di repository
from auth_service.repository import TokenRepository


def test_format_header_dan_persistensi(tmp_path):
    path = tmp_path / "credentials.json"
    TokenRepository(str(path)).set("abc.def.ghi")
    assert path.read_text(encoding="utf-8") == "token: abc.def.ghi\n"
    assert TokenRepository(str(path)).get() == "abc.def.ghi"


def test_set_menimpa_token_lama(tmp_path):
    path = tmp_path / "credentials.json"
    repo = TokenRepository(str(path))
    repo.set("token-lama")
    repo.set("token-baru")
    assert repo.get() == "token-baru"
    assert path.read_text(encoding="utf-8") == "token: token-baru\n"


def test_get_tanpa_file(tmp_path):
    repo = TokenRepository(str(tmp_path / "credentials.json"))
    assert repo.get() is None
