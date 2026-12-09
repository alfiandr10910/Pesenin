from auth_service.repository import AuthRepository
from user_service.repository import UserProfileRepository


def run():
    print("========AUTH SERVICE========")
    print("1. Register")
    print("2. Login")
    print("3. Back")
    fitur = input("Masukkan fitur yang ingin dijalankan : ").strip().lower()
    if fitur.lower() not in ["register", "login", "back", "1", "2", "3"]:
        print("Fitur tidak tersedia")
        return 0
    if fitur in ["register", "1"]:
        username = input("Masukkan username : ")
        password = input("Masukkan password : ")
        user_profile = {"username": username, "password": password}
        auth_repo = AuthRepository(UserProfileRepository())
        auth_repo.register_user(user_profile)
        print("User berhasil didaftarkan")
    elif fitur in ["login", "2"]:
        username = input("Masukkan username : ")
        password = input("Masukkan password : ")
        auth_repo = AuthRepository(UserProfileRepository())
        token = auth_repo.login_user(username, password)
        if token:
            print(f"Login berhasil. Token: {token}")
        else:
            print("Login gagal. Username atau password salah.")
    else:
        return -1
    pass

if __name__ == "__main__":
    run()