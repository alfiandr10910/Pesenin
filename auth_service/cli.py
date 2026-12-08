import getpass

from .errors import AuthError
from .models import Role
from .repository import CredentialRepository
from .service import AuthService
from .token_service import TokenService

PILIHAN_ROLE = {
    "1": Role.MAHASISWA.value,
    "2": Role.TENANT.value,
}


def isi_registrasi() -> dict | None:
    print("\nPeran: 1. Mahasiswa  2. Tenant")
    pilih = input("Pilih peran: ").strip()
    role = PILIHAN_ROLE.get(pilih)
    if role is None:
        print("Pilihan peran tidak dikenal.")
        return None
    return {
        "role": role,
        "email": input("Email: "),
        "password": getpass.getpass("Password: "),
    }


def menu_belum_login(auth: AuthService) -> str | None:
    print("\n=== PESENIN - Auth Service ===")
    print("1. Registrasi\n2. Login\n0. Keluar")
    pilih = input("Pilih: ").strip()
    if pilih == "1":
        data = isi_registrasi()
        if data is None:
            return None
        try:
            user = auth.register(data)
            print(f"\nRegistrasi berhasil! Akun {user['email']} ({user['role']}) dibuat.")
        except AuthError as e:
            print(f"\nGagal: {e.message}")
    elif pilih == "2":
        email = input("Email: ")
        password = getpass.getpass("Password: ")
        try:
            hasil = auth.login(email, password)
        except AuthError as e:
            print(f"\nGagal: {e.message}")
            return None
        print(f"\nLogin berhasil sebagai {hasil['user']['role']}.")
        return hasil["access_token"]
    elif pilih == "0":
        raise SystemExit(0)
    else:
        print("Pilihan tidak dikenal.")
    return None


def menu_sudah_login(auth: AuthService, token: str) -> str | None:
    print("\n=== Menu Auth ===")
    print("1. Lihat identitas\n2. Cek akses fitur\n3. Lihat token saya\n0. Logout")
    pilih = input("Pilih: ").strip()
    try:
        if pilih == "1":
            identitas = auth.get_identity(token)
            print(f"\nID    : {identitas['id']}")
            print(f"Role  : {identitas['role']}")
            print(f"Email : {identitas['email']}")
        elif pilih == "2":
            permission = input("Permission (contoh: menu:kelola): ").strip()
            auth.authorize(token, permission)
            print(f"Akses '{permission}' diterima.")
        elif pilih == "3":
            print(f"\n{token}")
            print("Claims:", auth.authenticate(token))
        elif pilih == "0":
            print("Logout berhasil.")
            return None
        else:
            print("Pilihan tidak dikenal.")
    except AuthError as e:
        print(f"\nDitolak [{e.code}]: {e.message}")
        if e.code == "INVALID_TOKEN":
            return None
    return token


def run() -> None:
    auth = AuthService(CredentialRepository("data/credentials.json"), TokenService())
    token = None
    try:
        while True:
            token = menu_sudah_login(auth, token) if token else menu_belum_login(auth)
    except (SystemExit, KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")
