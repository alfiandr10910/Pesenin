from datetime import datetime
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENUS_FILE = os.path.join(BASE_DIR, "menus.json")
ORDERS_FILE = os.path.join(BASE_DIR, "orders_data.json")

STATUS_PESANAN = [
    "Pesanan Berhasil Dibuat",
    "Ditolak",
    "Sedang Dimasak",
    "Siap Diambil",
]


def load_menus() -> list[dict]:
  if not os.path.exists(MENUS_FILE):
    return []
  with open(MENUS_FILE, "r", encoding="utf-8") as f:
    menus = json.load(f)
  for menu in menus:
    stok = int(menu.get("stok", 0))
    menu["stok"] = stok
    menu["tersedia"] = bool(menu.get("tersedia", True)) and stok > 0
  return menus


def save_menus(menus: list[dict]) -> None:
  for menu in menus:
    stok = int(menu.get("stok", 0))
    menu["stok"] = stok
    menu["tersedia"] = bool(menu.get("tersedia", True)) and stok > 0
  with open(MENUS_FILE, "w", encoding="utf-8") as f:
    json.dump(menus, f, indent=2, ensure_ascii=False)


def load_orders_state() -> dict:
  if os.path.exists(ORDERS_FILE):
    with open(ORDERS_FILE, "r", encoding="utf-8") as f:
      data = json.load(f)
    data.setdefault("seq", 1)
    data.setdefault("cart", [])
    data.setdefault("orders", [])
    return data
  return {
      "seq": 1,
      "cart": [],
      "orders": [],
  }


def save_orders_state(state: dict) -> None:
  with open(ORDERS_FILE, "w", encoding="utf-8") as f:
    json.dump(state, f, indent=2, ensure_ascii=False)


def format_rupiah(nominal: int) -> str:
  return f"Rp{int(nominal):,}".replace(",", ".")


def buat_nomor_pesanan(urutan: int) -> str:
  tanggal = datetime.now().strftime("%Y%m%d")
  return f"ORD-{tanggal}-{int(urutan):03d}"


def minta_angka_bulat(pesan: str, minimal: int = 0) -> int | None:
  while True:
    mentah = input(pesan).strip()
    if mentah.lower() == "batal":
      return None
    try:
      nilai = int(mentah)
    except ValueError:
      print("Input tidak valid. Masukkan angka bulat atau ketik 'batal'.")
      continue
    if nilai < minimal:
      print(f"Nilai minimal yang diperbolehkan adalah {minimal}.")
      continue
    return nilai


def kembalikan_stok_menus(items: list[dict], menus: list[dict]) -> None:
  menu_by_id = {int(m["id"]): m for m in menus}
  for item in items:
    menu = menu_by_id.get(int(item["menu_id"]))
    if menu is not None:
      menu["stok"] = int(menu.get("stok", 0)) + int(item["qty"])
  save_menus(menus)


def show_menus(menus: list[dict]) -> None:
  print("\n=== DAFTAR MENU KANTIN ===")
  if not menus:
    print("Data menu tidak tersedia.")
    return
  for m in menus:
    tersedia = m.get("tersedia", True) and int(m.get("stok", 0)) > 0
    status = f"Tersedia (Stok: {int(m['stok'])})" if tersedia else "Habis"
    print(
        f"[{m['id']}] {m['nama']} ({m['kategori']}) -"
        f" {format_rupiah(int(m['harga']))} | {status}\n"
        f"     Deskripsi: {m.get('deskripsi', '-')}"
    )


def show_cart(state: dict) -> None:
  print("\n=== KERANJANG BELANJA ===")
  if not state["cart"]:
    print("Keranjang belanja masih kosong.")
    return
  total = 0
  for item in state["cart"]:
    subtotal = int(item["harga"]) * int(item["qty"])
    total += subtotal
    print(
        f"- [{item['menu_id']}] {item['nama']} x{int(item['qty'])} ="
        f" {format_rupiah(subtotal)}"
    )
  print(f"Perkiraan Total: {format_rupiah(total)}")


def add_to_cart(state: dict, menus: list[dict]) -> None:
  show_menus(menus)
  if not menus:
    return

  menu_id = minta_angka_bulat(
      "Masukkan ID Menu (atau ketik 'batal'): ", minimal=1
  )
  if menu_id is None:
    print("Penambahan menu dibatalkan.")
    return

  menu = next((m for m in menus if int(m["id"]) == menu_id), None)
  if not menu:
    print("ID menu tidak ditemukan.")
    return

  if not menu.get("tersedia", True) or int(menu["stok"]) <= 0:
    print("Menu sedang tidak tersedia atau stok habis.")
    return

  qty = minta_angka_bulat(
      "Masukkan jumlah porsi (atau ketik 'batal'): ", minimal=1
  )
  if qty is None:
    print("Penambahan menu dibatalkan.")
    return

  if qty > int(menu["stok"]):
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


def hitung_total_dan_validasi_stok(
    keranjang: list[dict], menus: list[dict]
) -> tuple[bool, int, str]:
  menu_by_id = {int(item["id"]): item for item in menus}
  total = 0

  for item in keranjang:
    menu_id = int(item["menu_id"])
    qty = int(item["qty"])
    menu_item = menu_by_id.get(menu_id)
    if menu_item is None:
      return False, 0, f"Menu dengan ID {menu_id} tidak ditemukan."
    if not menu_item.get("tersedia", True) or int(menu_item["stok"]) < qty:
      return (
          False,
          0,
          f"Stok {menu_item['nama']} tidak mencukupi (tersedia:"
          f" {int(menu_item['stok'])}, diminta: {qty}).",
      )
    total += int(menu_item["harga"]) * qty

  return True, total, "Stok mencukupi."


def potong_stok_menus(keranjang: list[dict], menus: list[dict]) -> None:
  menu_by_id = {int(item["id"]): item for item in menus}
  for item in keranjang:
    menu_item = menu_by_id[int(item["menu_id"])]
    menu_item["stok"] = int(menu_item["stok"]) - int(item["qty"])
  save_menus(menus)


def tampilkan_ringkasan_pesanan(
    nomor_pesanan: str,
    keranjang: list[dict],
    total_bayar: int,
    status: str = "Pesanan Berhasil Dibuat",
) -> None:
  total_porsi = sum(int(item["qty"]) for item in keranjang)
  print("\n=== PESANAN BERHASIL DIBUAT ===")
  print(f"Kode Pesanan      : {nomor_pesanan}")
  print(f"Status Pesanan    : {status}")
  print("Pengambilan       : Ambil langsung di kantin")
  print(
      "Pembayaran        : Tunai saat mengambil makanan di kantin"
      f" ({format_rupiah(total_bayar)})"
  )
  print("Daftar Item       :")
  for item in keranjang:
    harga_satuan = int(item["harga"])
    qty = int(item["qty"])
    subtotal = harga_satuan * qty
    print(
        f"  - {qty}x {item['nama']} ({format_rupiah(harga_satuan)}/porsi)"
        f" = {format_rupiah(subtotal)}"
    )
  print(f"Total Porsi       : {total_porsi} porsi")
  print(f"Total Pembayaran  : {format_rupiah(total_bayar)}")
  print("================================\n")


def checkout(state: dict, menus: list[dict]) -> None:
  keranjang = list(state.get("cart", []))
  if not keranjang:
    print("Keranjang masih kosong. Silakan tambahkan menu sebelum checkout.")
    return

  valid, total_bayar, pesan = hitung_total_dan_validasi_stok(
      keranjang, menus
  )
  if not valid:
    print(f"Checkout gagal: {pesan}")
    return

  potong_stok_menus(keranjang, menus)

  urutan = int(state.get("seq", 1))
  nomor_pesanan = buat_nomor_pesanan(urutan)
  status_awal = "Pesanan Berhasil Dibuat"

  tampilkan_ringkasan_pesanan(
      nomor_pesanan=nomor_pesanan,
      keranjang=keranjang,
      total_bayar=total_bayar,
      status=status_awal,
  )

  state.setdefault("orders", []).append({
      "nomor_pesanan": nomor_pesanan,
      "pengambilan": "Kantin",
      "metode_pembayaran": "Tunai saat pengambilan",
      "status": status_awal,
      "items": keranjang,
      "total_bayar": total_bayar,
      "stok_dikembalikan": False,
      "waktu": datetime.now().isoformat(timespec="seconds"),
  })
  state["seq"] = urutan + 1
  state["cart"] = []
  save_orders_state(state)


def show_orders(state: dict) -> None:
  orders = state.get("orders", [])
  print("\n=== DAFTAR PESANAN SAYA ===")
  if not orders:
    print("Belum ada pesanan yang dibuat.")
    return
  for idx, o in enumerate(orders, start=1):
    print(
        f"{idx}. Kode: {o['nomor_pesanan']} | Status: {o['status']} |"
        f" Total: {format_rupiah(int(o['total_bayar']))}"
    )
    for item in o.get("items", []):
      subtotal = int(item["harga"]) * int(item["qty"])
      print(
          f"    - {int(item['qty'])}x {item['nama']} ="
          f" {format_rupiah(subtotal)}"
      )


def simulasi_status_pesanan(state: dict, menus: list[dict]) -> None:
  orders = state.get("orders", [])
  if not orders:
    print("Belum ada pesanan untuk disimulasikan statusnya.")
    return

  show_orders(state)
  pilihan_idx = minta_angka_bulat(
      "Pilih nomor urut pesanan (atau ketik 'batal'): ", minimal=1
  )
  if pilihan_idx is None:
    print("Simulasi status dibatalkan.")
    return
  if pilihan_idx > len(orders):
    print("Nomor urut pesanan tidak ditemukan.")
    return

  order = orders[pilihan_idx - 1]
  if order.get("status") == "Ditolak":
    print("Pesanan ini sudah berstatus 'Ditolak'.")
    return

  print("\nPilih status simulasi:")
  for i, st in enumerate(STATUS_PESANAN, start=1):
    print(f"{i}. {st}")

  pilihan_st = minta_angka_bulat(
      "Masukkan pilihan status (atau ketik 'batal'): ", minimal=1
  )
  if pilihan_st is None:
    print("Perubahan status dibatalkan.")
    return
  if pilihan_st > len(STATUS_PESANAN):
    print("Pilihan status tidak valid.")
    return

  status_baru = STATUS_PESANAN[pilihan_st - 1]
  if status_baru == "Ditolak" and not order.get("stok_dikembalikan", False):
    kembalikan_stok_menus(order.get("items", []), menus)
    order["stok_dikembalikan"] = True
    print("Pesanan ditolak. Stok menu di menus.json telah dikembalikan.")

  order["status"] = status_baru
  save_orders_state(state)
  print(
      f"Status pesanan {order['nomor_pesanan']} diubah menjadi:"
      f" {status_baru}."
  )


def main() -> None:
  menus = load_menus()
  state = load_orders_state()

  while True:
    print("\n=== LAYANAN PESANAN PESENIN (CLI) ===")
    print("1. Lihat Menu")
    print("2. Tambah ke Keranjang")
    print("3. Lihat Keranjang")
    print("4. Checkout (Ambil & Bayar Tunai di Kantin)")
    print("5. Lihat Daftar Pesanan")
    print("6. Simulasi Status Pesanan")
    print("0. Keluar")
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
    elif pilih == "0":
      print("Program dihentikan.")
      break
    else:
      print("Pilihan tidak dikenali.")


if __name__ == "__main__":
  main()