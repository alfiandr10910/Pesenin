from pathlib import Path
from datetime import datetime
import re


INVOICE_DIR = Path(__file__).resolve().parent / "invoices"


# Format angka menjadi Rupiah
def format_rupiah(angka: int) -> str:
    return f"Rp{angka:,.0f}".replace(",", ".")


# Susun isi invoice
def format_invoice(order: dict, actor: dict) -> str:
    nomor = order.get("nomor_pesanan", order.get("id_pesanan", "-"))
    waktu = order.get("waktu") or datetime.now().isoformat(timespec="seconds")

    try:
        tanggal = datetime.fromisoformat(waktu).strftime("%d-%m-%Y %H:%M:%S")
    except ValueError:
        tanggal = waktu

    profile = actor.get("profile", {})
    nama = profile.get("nama", profile.get("nama_lengkap", "-"))
    nim = order.get("nim", "-")

    garis = "=" * 48
    pemisah = "-" * 48

    baris = [
        garis,
        "                 PESENIN",
        "              INVOICE PESANAN",
        garis,
        f"Nomor Invoice : INV-{nomor}",
        f"Nomor Pesanan : {nomor}",
        f"Tanggal       : {tanggal}",
        f"Nama Pembeli  : {nama}",
        f"NIM           : {nim}",
        f"ID Tenant     : {order.get('id_tenant', '-')}",
        pemisah,
        "DETAIL PESANAN",
        pemisah,
    ]

    for item in order.get("items", []):
        nama_menu = item.get("nama_menu", "Menu")
        qty = int(item.get("qty", 0))
        harga = int(item.get("harga", 0))
        subtotal = qty * harga

        baris.append(f"{nama_menu}")
        baris.append(f"  {qty} x {format_rupiah(harga)}")
        baris.append(f"  Subtotal: {format_rupiah(subtotal)}")

    baris.extend([
        pemisah,
        f"TOTAL PEMBAYARAN : {format_rupiah(order.get('total_harga', 0))}",
        f"STATUS PESANAN   : {order.get('status_pesanan', '-')}",
        garis,
        "          TERIMA KASIH TELAH MEMESAN!",
        "                 PESENIN",
        garis,
    ])

    return "\n".join(baris)


# Buat dan simpan invoice ke file TXT
def generate_invoice(order: dict, actor: dict) -> str:
    nomor = str(
        order.get("nomor_pesanan", order.get("id_pesanan", ""))
    ).strip()

    if not nomor:
        raise ValueError("Nomor pesanan tidak ditemukan")

    if str(order.get("nim", "")) != str(actor.get("profile", {}).get("nim", "")):
        raise PermissionError("Invoice bukan milik mahasiswa ini")

    INVOICE_DIR.mkdir(parents=True, exist_ok=True)

    nama_file = f"INV-{re.sub(r'[^A-Za-z0-9_-]', '_', nomor)}.txt"
    lokasi = INVOICE_DIR / nama_file

    isi = format_invoice(order, actor)

    with open(lokasi, "w", encoding="utf-8") as file:
        file.write(isi)

    return str(lokasi)