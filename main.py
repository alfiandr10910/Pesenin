from auth_service.main import run as run_auth


def run_user_service() -> None:
    try:
        from user_service.cli import run
    except ModuleNotFoundError:
        print("\nUser Service belum tersedia (dipegang tim lain).")
        return
    run()


def main() -> None:
    print("\n=== PESENIN - CLI Microservices ===")
    print("1. Auth Service")
    print("2. User Service")
    print("0. Keluar")
    pilih = input("Pilih: ").strip()
    if pilih == "1":
        run_auth()
    elif pilih == "2":
        run_user_service()
    elif pilih == "0":
        return
    else:
        print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
