import json
import os

# Lokasi file JSON
DATA_FILE = os.path.join(
    os.path.dirname(__file__),
    "..",
    "data",
    "menus.json"
)


# Membaca data menu
# Baca data menu dari file
def baca_menu():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Menyimpan data menu
# Simpan data menu ke file
def simpan_menu(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# Menampilkan semua menu
# Tampilkan semua menu
def tampilkan_menu():
    menus = baca_menu()

    print("\n=== DAFTAR MENU PESENIN ===")

    for menu in menus:
        print(f"ID       : {menu['id']}")
        print(f"Nama     : {menu['nama']}")
        print(f"Kategori : {menu['kategori']}")
        print(f"Harga    : Rp{menu['harga']}")
        print(f"Stok     : {menu['stok']}")
        print(f"Status   : {'Tersedia' if menu['tersedia'] else 'Tidak Tersedia'}")
        print("---------------------------")
        

# Menambahkan menu baru
# Tambahkan menu baru
def tambah_menu(nama, kategori, harga, deskripsi, stok):
    if not nama.strip():
        print("Nama produk tidak boleh kosong!")
        return

    if harga <= 0:
        print("Harga harus lebih dari 0!")
        return

    if stok < 0:
        print("Stok tidak boleh negatif!")
        return

    if not kategori.strip():
        print("Kategori tidak boleh kosong!")
        return

    menus = baca_menu()

    menu_baru = {
        "id": max([menu["id"] for menu in menus], default=0) + 1,
        "nama": nama,
        "kategori": kategori,
        "harga": harga,
        "deskripsi": deskripsi,
        "stok": stok,
        "tersedia": stok > 0
    }

    menus.append(menu_baru)
    simpan_menu(menus)

    print(f"Menu {nama} berhasil ditambahkan!")


# Mencari menu berdasarkan nama
# Cari menu berdasarkan nama
def cari_menu(nama):
    menus = baca_menu()

    hasil = [
        menu for menu in menus
        if nama.lower() in menu["nama"].lower()
    ]

    if hasil:
        print("\n=== HASIL PENCARIAN ===")
        for menu in hasil:
            print(f"ID: {menu['id']}")
            print(f"Nama: {menu['nama']}")
            print(f"Harga: Rp{menu['harga']}")
            print("----------------------")
    else:
        print("Menu tidak ditemukan.")


# Menampilkan produk berdasarkan kategori
# Tampilkan menu dalam satu kategori
def filter_kategori(kategori):
    menus = baca_menu()

    hasil = [
        menu for menu in menus
        if menu["kategori"].lower() == kategori.lower()
    ]

    if hasil:
        print(f"\n=== PRODUK KATEGORI {kategori.upper()} ===")

        for menu in hasil:
            print(f"ID       : {menu['id']}")
            print(f"Nama     : {menu['nama']}")
            print(f"Harga    : Rp{menu['harga']}")
            print(f"Stok     : {menu['stok']}")
            print("---------------------------")
    else:
        print("Produk dalam kategori tersebut tidak ditemukan.")


# Mengedit informasi menu
# Ubah data menu berdasarkan ID
def edit_menu(id_menu, nama, kategori, harga, deskripsi):
    if not nama.strip():
        print("Nama produk tidak boleh kosong!")
        return

    if not deskripsi.strip():
        print("Deskripsi produk tidak boleh kosong!")
        return

    if harga <= 0:
        print("Harga harus lebih dari 0!")
        return

    if not kategori.strip():
        print("Kategori tidak boleh kosong!")
        return

    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu:
            menu["nama"] = nama
            menu["kategori"] = kategori
            menu["harga"] = harga
            menu["deskripsi"] = deskripsi

            simpan_menu(menus)
            print("Menu berhasil diperbarui!")
            return

    print("Menu tidak ditemukan.")


# Menghapus menu
# Hapus menu berdasarkan ID
def hapus_menu(id_menu):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu:
            menus.remove(menu)
            simpan_menu(menus)
            print("Menu berhasil dihapus!")
            return

    print("Menu tidak ditemukan.")
    

# Memperbarui stok produk
# Perbarui stok menu
def update_stok(id_menu, stok_baru):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu:
            if stok_baru < 0:
                print("Stok tidak boleh negatif!")
                return

            menu["stok"] = stok_baru
            menu["tersedia"] = stok_baru > 0

            simpan_menu(menus)

            print("Stok produk berhasil diperbarui!")
            return

    print("Produk tidak ditemukan.")
    
    
# Menampilkan detail produk
# Tampilkan detail satu menu
def detail_menu(id_menu):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu:
            print("\n=== DETAIL PRODUK ===")
            print(f"ID          : {menu['id']}")
            print(f"Nama        : {menu['nama']}")
            print(f"Kategori    : {menu['kategori']}")
            print(f"Harga       : Rp{menu['harga']}")
            print(f"Deskripsi   : {menu['deskripsi']}")
            print(f"Stok        : {menu['stok']}")
            print(f"Ketersediaan: {'Tersedia' if menu['tersedia'] else 'Tidak Tersedia'}")
            print("---------------------------")
            return

    print("Produk tidak ditemukan.")


# Memperbarui status ketersediaan produk
# Ubah status ketersediaan menu
def update_ketersediaan(id_menu, tersedia):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu:
            if tersedia and menu["stok"] <= 0:
                print("Produk tidak bisa tersedia karena stok habis!")
                return

            menu["tersedia"] = tersedia
            simpan_menu(menus)

            print("Status ketersediaan berhasil diperbarui!")
            return

    print("Produk tidak ditemukan.")