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
def baca_menu():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# Menyimpan data menu
def simpan_menu(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


# Menampilkan semua menu
def tampilkan_menu():
    menus = baca_menu()

    print("\n=== DAFTAR MENU PESENIN ===")

    for menu in menus:
        print(f"ID       : {menu['id']}")
        print(f"Nama     : {menu['nama']}")
        print(f"Kategori : {menu['kategori']}")
        print(f"Harga    : Rp{menu['harga']}")
        print(f"Stok     : {menu['stok']}")
        print(f"Status   : {'Tersedia' if menu['tersedia'] else 'Habis'}")
        print("---------------------------")
