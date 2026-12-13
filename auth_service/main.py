"""Menu CLI auth_service: hanya set dan verify token."""
import questionary
from jwt import ExpiredSignatureError, InvalidTokenError

from .repository import TokenRepository
from .service import AuthService

MENU = ["Terbitkan token", "Verifikasi token", "Kembali"]


def _terbitkan(service: AuthService) -> None:
    user_id = questionary.text("User ID:").ask()
    if user_id is None:
        return
    try:
        hasil = service.set({"user_id": user_id})
        questionary.print(f"Token: {hasil['access_token']}", style="bold")
        questionary.print(f"Berlaku selama {hasil['expires_in']} detik.")
    except ValueError as e:
        questionary.print(f"Gagal: {e}", style="fg:red")


def _verifikasi(service: AuthService) -> None:
    token = questionary.text("Token:").ask()
    if token is None:
        return
    try:
        claims = service.verify(token.strip())
        questionary.print(f"Token valid. User ID: {claims['sub']}", style="fg:green")
    except (ExpiredSignatureError, InvalidTokenError) as e:
        questionary.print(f"Token tidak valid: {e}", style="fg:red")


def run() -> None:
    service = AuthService(TokenRepository())
    try:
        while True:
            pilih = questionary.select(
                "PESENIN - Auth Service", choices=MENU
            ).ask()
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Terbitkan token":
                _terbitkan(service)
            elif pilih == "Verifikasi token":
                _verifikasi(service)
    except (KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")


if __name__ == "__main__":
    run()
