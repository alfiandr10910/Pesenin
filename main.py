from order import (
    add_to_cart,
    beri_rating_per_makanan,
    checkout,
    load_menus,
    load_orders_state,
    show_cart,
    show_menus,
    show_orders,
    simulasi_status_pesanan,
    tulis_ulasan_kantin,
)


def tampilkan_menu_cli() -> None:
  print("\n=== LAYANAN PESANAN PESENIN (CLI) ===")
  print("1. Lihat Menu")
  print("2. Tambah ke Keranjang")
  print("3. Lihat Keranjang")
  print("4. Checkout (Ambil & Bayar Tunai di Kantin)")
  print("5. Lihat Daftar Pesanan")
  print("6. Simulasi Status Pesanan")
  print("7. Beri Rating Per Makanan")
  print("8. Tulis Ulasan Kantin (Terpisah)")
  print("0. Keluar")


def main() -> None:
  menus = load_menus()
  state = load_orders_state()

  while True:
    tampilkan_menu_cli()
    pilih = input("Pilih menu: ").strip()

    if pilih == "1":
      show_menus(menus)
    elif pilih == "2":
      add_to_cart(state, menus)
    elif pilih == "3":
      show_cart(state)
    elif pilih == "4":
      checkout(state, menus)
    elif pilih == "5":
      show_orders(state)
    elif pilih == "6":
      simulasi_status_pesanan(state, menus)
    elif pilih == "7":
      beri_rating_per_makanan(state, menus)
    elif pilih == "8":
      tulis_ulasan_kantin(state)
    elif pilih == "0":
      print("Program dihentikan.")
      break
    else:
      print("Pilihan tidak dikenali.")


if __name__ == "__main__":
  main()