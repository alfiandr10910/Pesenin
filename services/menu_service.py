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


# Menampilkan menu berdasarkan tenant
def tampilkan_menu(tenant_id):
    menus = baca_menu()

    menus_tenant = [
        menu for menu in menus
        if menu.get("tenant_id") == tenant_id
    ]

    print("\n=== DAFTAR MENU PESENIN ===")

    if not menus_tenant:
        print("Tenant ini belum memiliki menu.")
        return

    for menu in menus_tenant:
        print(f"ID       : {menu['id']}")
        print(f"Nama     : {menu['nama']}")
        print(f"Kategori : {menu['kategori']}")
        print(f"Harga    : Rp{menu['harga']}")
        print(f"Stok     : {menu['stok']}")
        print(f"Status   : {'Tersedia' if menu['tersedia'] else 'Tidak Tersedia'}")
        print("---------------------------")


# Menambahkan menu baru berdasarkan tenant
def tambah_menu(tenant_id, nama, kategori, harga, deskripsi, stok):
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
    
    if not deskripsi.strip():
        print("Deskripsi produk tidak boleh kosong!")
        return

    menus = baca_menu()

    menu_baru = {
        "id": max([menu["id"] for menu in menus], default=0) + 1,
        "tenant_id": tenant_id,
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


# Mencari menu berdasarkan nama dan tenant
def cari_menu(tenant_id, nama):
    menus = baca_menu()

    hasil = [
        menu for menu in menus
        if menu.get("tenant_id") == tenant_id
        and nama.lower() in menu["nama"].lower()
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


# Menampilkan produk berdasarkan kategori dan tenant
def filter_kategori(tenant_id, kategori):
    menus = baca_menu()

    hasil = [
        menu for menu in menus
        if menu.get("tenant_id") == tenant_id
        and menu["kategori"].lower() == kategori.lower()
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


# Mengedit informasi menu berdasarkan tenant
def edit_menu(tenant_id, id_menu, nama, kategori, harga, deskripsi):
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
        if menu["id"] == id_menu and menu.get("tenant_id") == tenant_id:
            menu["nama"] = nama
            menu["kategori"] = kategori
            menu["harga"] = harga
            menu["deskripsi"] = deskripsi

            simpan_menu(menus)
            print("Menu berhasil diperbarui!")
            return

    print("Menu tidak ditemukan atau bukan milik tenant ini.")


# Menghapus menu berdasarkan tenant
def hapus_menu(tenant_id, id_menu):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu and menu.get("tenant_id") == tenant_id:
            menus.remove(menu)
            simpan_menu(menus)
            print("Menu berhasil dihapus!")
            return

    print("Menu tidak ditemukan atau bukan milik tenant ini.")


# Memperbarui stok produk berdasarkan tenant
def update_stok(tenant_id, id_menu, stok_baru):
    if stok_baru < 0:
        print("Stok tidak boleh negatif!")
        return

    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu and menu.get("tenant_id") == tenant_id:
            menu["stok"] = stok_baru
            menu["tersedia"] = stok_baru > 0

            simpan_menu(menus)

            print("Stok produk berhasil diperbarui!")
            return

    print("Produk tidak ditemukan atau bukan milik tenant ini.")


# Menampilkan detail produk berdasarkan tenant
def detail_menu(tenant_id, id_menu):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu and menu.get("tenant_id") == tenant_id:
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

    print("Produk tidak ditemukan atau bukan milik tenant ini.")



# Memperbarui status ketersediaan berdasarkan tenant
def update_ketersediaan(tenant_id, id_menu, tersedia):
    menus = baca_menu()

    for menu in menus:
        if menu["id"] == id_menu and menu.get("tenant_id") == tenant_id:
            if tersedia and menu["stok"] <= 0:
                print("Produk tidak bisa tersedia karena stok habis!")
                return

            menu["tersedia"] = tersedia
            simpan_menu(menus)

            print("Status ketersediaan berhasil diperbarui!")
            return

    print("Produk tidak ditemukan atau bukan milik tenant ini.")