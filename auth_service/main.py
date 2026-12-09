"""Menu CLI auth_service. Hanya input/output, logika ada di service.py."""
from .repository import CredentialRepository
from .service import AuthService

FORM_REGISTRASI = [
    ("email", "Email"),
    ("password", "Password"),
]


def _isi_form(fields: list[tuple[str, str]]) -> dict:
    return {key: input(f"{label}: ") for key, label in fields}


def _registrasi(service: AuthService) -> None:
    print("\n=== Registrasi Kredensial ===")
    try:
        user = service.register(_isi_form(FORM_REGISTRASI))
        print(f"Kredensial berhasil dibuat! ID: {user['id']}")
    except ValueError as e:
        print(f"\nGagal: {e}")


def _login(service: AuthService) -> None:
    print("\n=== Login ===")
    hasil = service.login(
        {"email": input("Email: "), "password": input("Password: ")}
    )
    if hasil is None:
        print("\nLogin gagal. Email atau password salah.")
        return
    print(f"\nLogin berhasil. Token: {hasil['access_token']}")
    print(f"Berlaku selama {hasil['expires_in']} detik.")


def run() -> None:
    service = AuthService(CredentialRepository("data/credentials.json"))
    try:
        while True:
            print("\n=== PESENIN - Auth Service ===")
            print("1. Registrasi\n2. Login\n0. Kembali")
            pilih = input("Pilih: ").strip()
            if pilih == "1":
                _registrasi(service)
            elif pilih == "2":
                _login(service)
            elif pilih == "0":
                return
            else:
                print("Pilihan tidak dikenal.")
    except (KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")


if __name__ == "__main__":
    run()
