import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENUS_FILE = os.path.join(BASE_DIR, "menus.json")
ORDERS_FILE = os.path.join(BASE_DIR, "orders_data.json")


def load_menus():
    if not os.path.exists(MENUS_FILE):
        return []
    with open(MENUS_FILE, "r", encoding="utf-8") as f:
        menus = json.load(f)
    for menu in menus:
        menu["tersedia"] = bool(menu.get("tersedia", True)) and int(menu.get("stok", 0)) > 0
    return menus


def load_orders_state():
    if os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {
        "seq": 1,
        "cart": [],
        "orders": [],
    }


def save_orders_state(state):
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def show_menus(menus):
    print("\n=== DAFTAR MENU KANTIN ===")
    if not menus:
        print("Data menu tidak tersedia.")
        return
    for m in menus:
        status = f"Tersedia (Stok: {m['stok']})" if m["tersedia"] and int(m["stok"]) > 0 else "Habis"
        print(
            f"[{m['id']}] {m['nama']} ({m['kategori']}) - Rp{int(m['harga']):,} | {status}\n"
            f"     Deskripsi: {m['deskripsi']}"
        )


def show_cart(state):
    print("\n=== KERANJANG BELANJA ===")
    if not state["cart"]:
        print("Keranjang belanja masih kosong.")
        return
    total = 0
    for item in state["cart"]:
        subtotal = int(item["harga"]) * int(item["qty"])
        total += subtotal
        print(f"- [{item['menu_id']}] {item['nama']} x{item['qty']} = Rp{subtotal:,}")
    print(f"Perkiraan Total: Rp{total:,}")


def add_to_cart(state, menus):
    show_menus(menus)
    if not menus:
        return

    try:
        menu_id = int(input("Masukkan ID Menu: ").strip())
    except ValueError:
        print("ID menu harus berupa bilangan bulat.")
        return

    menu = next((m for m in menus if int(m["id"]) == menu_id), None)
    if not menu:
        print("ID menu tidak ditemukan.")
        return

    if not menu["tersedia"] or int(menu["stok"]) <= 0:
        print("Menu sedang tidak tersedia atau stok habis.")
        return

    try:
        qty = int(input("Masukkan jumlah porsi: ").strip())
    except ValueError:
        print("Jumlah porsi harus berupa bilangan bulat.")
        return

    if qty <= 0 or qty > int(menu["stok"]):
        print(f"Jumlah porsi tidak valid (stok tersedia: {menu['stok']}).")
        return

    for item in state["cart"]:
        if int(item["menu_id"]) == int(menu["id"]):
            if int(item["qty"]) + qty > int(menu["stok"]):
                print("Total jumlah porsi di keranjang melebihi stok yang tersedia.")
                return
            item["qty"] = int(item["qty"]) + qty
            save_orders_state(state)
            print("Jumlah porsi di keranjang berhasil diperbarui.")
            return

    state["cart"].append({
        "menu_id": int(menu["id"]),
        "nama": menu["nama"],
        "kategori": menu["kategori"],
        "harga": int(menu["harga"]),
        "qty": qty,
    })
    save_orders_state(state)
    print("Item berhasil ditambahkan ke keranjang.")


def main():
    menus = load_menus()
    state = load_orders_state()

    while True:
        print("\n=== LAYANAN PESANAN PESENIN (CLI) ===")
        print("1. Lihat Menu")
        print("2. Tambah ke Keranjang")
        print("3. Lihat Keranjang")
        print("0. Keluar")
        pilih = input("Pilih menu: ").strip()

        if pilih == "1":
            show_menus(menus)
        elif pilih == "2":
            add_to_cart(state, menus)
        elif pilih == "3":
            show_cart(state)
        elif pilih == "0":
            print("Program dihentikan.")
            break
        else:
            print("Pilihan tidak dikenali.")


if __name__ == "__main__":
    main()

import json
from pathlib import Path

MENU_PATH = Path(__file__).resolve().parent / "menus.json"


def muat_menus() -> list[dict]:
  if not MENU_PATH.exists():
    return []
  with MENU_PATH.open("r", encoding="utf-8") as file:
    data = json.load(file)
  return data if isinstance(data, list) else []


def simpan_menus(menus: list[dict]) -> None:
  with MENU_PATH.open("w", encoding="utf-8") as file:
    json.dump(menus, file, indent=2, ensure_ascii=False)


def minta_angka_bulat(pesan: str, minimal: int = 0) -> int | None:
  while True:
    mentah = input(pesan).strip()
    if mentah.lower() == "batal":
      return None
    try:
      nilai = int(mentah)
    except ValueError:
      print(
          "Input tidak valid. Masukkan angka bulat atau ketik 'batal'."
      )
      continue
    if nilai < minimal:
      print(f"Nilai minimal yang diperbolehkan adalah {minimal}.")
      continue
    return nilai

from datetime import datetime


def format_rupiah(nominal: int) -> str:
  return f"Rp{nominal:,}".replace(",", ".")


def buat_nomor_pesanan(urutan: int) -> str:
  tanggal = datetime.now().strftime("%Y%m%d")
  return f"ORD-{tanggal}-{urutan:03d}"

def hitung_total_dan_validasi_stok(
    keranjang: list[dict], menus: list[dict]
) -> tuple[bool, int, str]:
  menu_by_id = {item["id"]: item for item in menus}
  total = 0

  for item in keranjang:
    menu_item = menu_by_id.get(item["id"])
    qty = item["qty"]
    if menu_item is None:
      return (
          False,
          0,
          f"Menu dengan ID {item['id']} tidak ditemukan.",
      )
    if menu_item["stock"] < qty:
      return (
          False,
          0,
          f"Stok {menu_item['name']} tidak mencukupi (tersedia: {menu_item['stock']}, diminta: {qty}).",
      )
    total += menu_item["price"] * qty

  return True, total, "Stok mencukupi."


def potong_stok_menus(keranjang: list[dict], menus: list[dict]) -> None:
  menu_by_id = {item["id"]: item for item in menus}
  for item in keranjang:
    menu_by_id[item["id"]]["stock"] -= item["qty"]
  simpan_menus(menus)

def tampilkan_ringkasan_pesanan(
    nomor_pesanan: str,
    keranjang: list[dict],
    total_bayar: int,
    uang_tunai: int,
    kembalian: int,
) -> None:
  print("\n=== RINGKASAN PESANAN ===")
  print(f"Nomor Pesanan     : {nomor_pesanan}")
  print("Metode Pembayaran : Tunai")
  print("Status Pembayaran : Lunas")
  print("Daftar Item       :")
  for item in keranjang:
    subtotal = item["price"] * item["qty"]
    print(
        f"  - {item['name']} x{item['qty']} = {format_rupiah(subtotal)}"
    )
  print(f"Total Tagihan     : {format_rupiah(total_bayar)}")
  print(f"Uang Tunai        : {format_rupiah(uang_tunai)}")
  print(f"Kembalian         : {format_rupiah(kembalian)}")
  print("=========================\n")


def proses_pembayaran_tunai(
    state: dict, menus: list[dict], total_bayar: int
) -> bool:
  keranjang = state.get("cart", [])
  print(f"\nTotal tagihan: {format_rupiah(total_bayar)}")
  print("Metode pembayaran hanya mendukung Tunai.")

  uang_tunai = minta_angka_bulat(
      "Masukkan nominal uang tunai (atau ketik 'batal'): ", minimal=1
  )
  if uang_tunai is None:
    print("Pembayaran dibatalkan.")
    return False

  if uang_tunai < total_bayar:
    selisih = total_bayar - uang_tunai
    print(
        f"Pembayaran gagal. Uang tunai kurang sebesar {format_rupiah(selisih)}."
    )
    return False

  potong_stok_menus(keranjang, menus)
  urutan = state.get("order_counter", 0) + 1
  state["order_counter"] = urutan
  nomor_pesanan = buat_nomor_pesanan(urutan)
  kembalian = uang_tunai - total_bayar

  tampilkan_ringkasan_pesanan(
      nomor_pesanan=nomor_pesanan,
      keranjang=keranjang,
      total_bayar=total_bayar,
      uang_tunai=uang_tunai,
      kembalian=kembalian,
  )
  state["cart"] = []
  return True

def checkout(state: dict, menus: list[dict]) -> None:
  keranjang = state.get("cart", [])
  if not keranjang:
    print(
        "Keranjang masih kosong. Silakan tambahkan menu sebelum checkout."
    )
    return

  valid, total_bayar, pesan = hitung_total_dan_validasi_stok(
      keranjang, menus
  )
  if not valid:
    print(f"Checkout gagal: {pesan}")
    return

  proses_pembayaran_tunai(state, menus, total_bayar)