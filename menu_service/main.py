from services import menu_service
from user_service.service import UserService
from user_service.repository import UserRepository


def run():
    user_service = UserService(UserRepository("data/users.json"))

    tenants = user_service.list_users("tenant")

    if not tenants:
        print("\nBelum ada tenant terdaftar.")
        return

    print("\n=== PILIH TENANT ===")

    for i, tenant in enumerate(tenants, start=1):
        print(f"{i}. {tenant['profile']['nama_toko']}")

    try:
        pilihan = int(input("Pilih tenant: "))
    except ValueError:
        print("Input harus berupa angka.")
        return

    if pilihan < 1 or pilihan > len(tenants):
        print("Pilihan tidak valid.")
        return

    tenant = tenants[pilihan - 1]
    tenant_id = tenant["id"]

    while True:
        print(f"\n=== MENU SERVICE: {tenant['profile']['nama_toko']} ===")
        print("1. Tampilkan Menu")
        print("2. Tambah Menu")
        print("3. Cari Menu")
        print("4. Filter Kategori")
        print("5. Edit Menu")
        print("6. Hapus Menu")
        print("7. Update Stok")
        print("8. Detail Menu")
        print("9. Update Ketersediaan")
        print("0. Kembali")

        pilihan = input("Pilih menu: ")

        if pilihan == "1":
            menu_service.tampilkan_menu(tenant_id)

        elif pilihan == "2":
            nama = input("Nama produk: ")
            kategori = input("Kategori: ")
            try:
                harga = int(input("Harga: "))
                stok = int(input("Stok: "))
            except ValueError:
                print("Harga dan stok harus berupa angka.")
                continue
            deskripsi = input("Deskripsi: ")

            menu_service.tambah_menu(
                tenant_id, nama, kategori, harga, deskripsi, stok
            )

        elif pilihan == "3":
            nama = input("Nama menu yang dicari: ")
            menu_service.cari_menu(tenant_id, nama)

        elif pilihan == "4":
            kategori = input("Kategori yang dicari: ")
            menu_service.filter_kategori(tenant_id, kategori)

        elif pilihan == "5":
            try:
                id_menu = int(input("ID menu yang diedit: "))
                harga = int(input("Harga baru: "))
            except ValueError:
                print("ID dan harga harus berupa angka.")
                continue

            nama = input("Nama baru: ")
            kategori = input("Kategori baru: ")
            deskripsi = input("Deskripsi baru: ")

            menu_service.edit_menu(
                tenant_id, id_menu, nama, kategori, harga, deskripsi
            )

        elif pilihan == "6":
            try:
                id_menu = int(input("ID menu yang dihapus: "))
            except ValueError:
                print("ID harus berupa angka.")
                continue

            menu_service.hapus_menu(tenant_id, id_menu)

        elif pilihan == "7":
            try:
                id_menu = int(input("ID menu: "))
                stok = int(input("Stok baru: "))
            except ValueError:
                print("ID dan stok harus berupa angka.")
                continue

            menu_service.update_stok(tenant_id, id_menu, stok)

        elif pilihan == "8":
            try:
                id_menu = int(input("ID menu: "))
            except ValueError:
                print("ID harus berupa angka.")
                continue

            menu_service.detail_menu(tenant_id, id_menu)

        elif pilihan == "9":
            try:
                id_menu = int(input("ID menu: "))
            except ValueError:
                print("ID harus berupa angka.")
                continue

            status = input("Tersedia? (y/n): ").lower()

            if status not in ["y", "n"]:
                print("Masukkan y atau n.")
                continue

            menu_service.update_ketersediaan(
                tenant_id, id_menu, status == "y"
            )

        elif pilihan == "0":
            break

        else:
            print("Pilihan tidak valid.")