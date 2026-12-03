from services import menu_service

def menu_utama():
    while True:
        print("\n=== PESENIN ===")
        print("=== PENGELOLAAN PRODUK ===")
        print("1. Lihat Daftar Produk")
        print("2. Tambah Produk")
        print("3. Cari Produk")
        print("4. Edit Produk")
        print("5. Hapus Produk")
        print("0. Keluar")

        pilihan = input("Pilih perintah: ")

        if pilihan == "1":
            menu_service.tampilkan_menu()

        elif pilihan == "2":
            nama = input("Nama produk: ")
            kategori = input("Kategori: ")
            harga = int(input("Harga: "))
            deskripsi = input("Deskripsi: ")
            stok = int(input("Stok: "))

            menu_service.tambah_menu(
                nama, kategori, harga, deskripsi, stok
            )

        elif pilihan == "3":
            nama = input("Nama produk yang dicari: ")
            menu_service.cari_menu(nama)

        elif pilihan == "4":
            id_menu = int(input("ID produk: "))
            nama = input("Nama baru: ")
            kategori = input("Kategori baru: ")
            harga = int(input("Harga baru: "))
            deskripsi = input("Deskripsi baru: ")

            menu_service.edit_menu(
                id_menu, nama, kategori, harga, deskripsi
            )

        elif pilihan == "5":
            id_menu = int(input("ID produk yang dihapus: "))
            menu_service.hapus_menu(id_menu)

        elif pilihan == "0":
            print("Terima kasih telah menggunakan Pesenin!")
            break

        else:
            print("Perintah tidak valid!")


if __name__ == "__main__":
    menu_utama()
