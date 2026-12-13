from jwt import ExpiredSignatureError, InvalidTokenError

import tui
from .repository import TokenRepository
from .service import AuthService

JUDUL = "Kelola Token"
MENU = ["Terbitkan token", "Verifikasi token", "Kembali"]


# Minta user ID lalu terbitkan token
def _terbitkan(service: AuthService) -> None:
    user_id = tui.tanya("User ID:")
    if user_id is None:
        return
    try:
        hasil = service.set({"user_id": user_id})
        tui.ok("Token berhasil diterbitkan.")
        tui.info(f"Token   : {hasil['access_token']}")
        tui.info(f"Berlaku : {hasil['expires_in']} detik")
    except ValueError as e:
        tui.gagal(f"Gagal: {e}")


# Minta token lalu cek kevalidannya
def _verifikasi(service: AuthService) -> None:
    token = tui.tanya("Token:")
    if token is None:
        return
    try:
        claims = service.verify(token.strip())
        tui.ok(f"Token valid. User ID: {claims['sub']}")
    except (ExpiredSignatureError, InvalidTokenError) as e:
        tui.gagal(f"Token tidak valid: {e}")


# Tampilkan menu kelola token
def run() -> None:
    service = AuthService(TokenRepository())
    tui.banner(JUDUL, "Terbitkan dan verifikasi akses")
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", MENU)
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Terbitkan token":
                _terbitkan(service)
            elif pilih == "Verifikasi token":
                _verifikasi(service)
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()
