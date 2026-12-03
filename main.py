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
        print("6. Filter Produk Berdasarkan Kategori")
        print("7. Perbarui Stok Produk")
        print("8. Lihat Detail Produk")
        print("9. Atur Ketersediaan Produk")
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

        elif pilihan == "6":
            print("\n=== PILIH KATEGORI ===")
            print("1. Makanan Berat")
            print("2. Makanan Ringan")
            print("3. Minuman")
            print("4. Camilan")

            kategori_pilihan = input("Pilih kategori: ")

            kategori = {
                "1": "Makanan Berat",
                "2": "Makanan Ringan",
                "3": "Minuman",
                "4": "Camilan"
            }

            if kategori_pilihan in kategori:
                menu_service.filter_kategori(
                    kategori[kategori_pilihan]
                )
            else:
                print("Kategori tidak valid!")

        elif pilihan == "7":
            id_menu = int(input("Masukkan ID produk: "))
            stok_baru = int(input("Masukkan jumlah stok baru: "))

            menu_service.update_stok(id_menu, stok_baru)

        elif pilihan == "8":
            id_menu = int(input("Masukkan ID produk: "))
            menu_service.detail_menu(id_menu)

        elif pilihan == "9":
            id_menu = int(input("Masukkan ID produk: "))

            print("1. Tersedia")
            print("2. Tidak Tersedia")

            pilihan_status = input("Pilih status: ")

            if pilihan_status == "1":
                menu_service.update_ketersediaan(id_menu, True)
            elif pilihan_status == "2":
                menu_service.update_ketersediaan(id_menu, False)
            else:
                print("Pilihan status tidak valid.")

        elif pilihan == "0":
            print("Terima kasih telah menggunakan Pesenin!")
            break

        else:
            print("Perintah tidak valid!")


if __name__ == "__main__":
    menu_utama()