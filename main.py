import importlib
import re
from pathlib import Path

import questionary
import tui

BASE_DIR = Path(__file__).parent
services_pattern = re.compile(r"^.+_service$")


# Ambil nama folder service yang tersedia
def daftar_service() -> list[str]:
    return sorted(
        item.name
        for item in BASE_DIR.iterdir()
        if item.is_dir() and services_pattern.match(item.name)
    )


# Ambil judul tampilan dari service
def nama_tampil(service: str) -> str:
    try:
        module = importlib.import_module(f"{service}.main")
        judul = getattr(module, "JUDUL", None)
        if judul:
            return judul
    except Exception:
        pass
    return service.removesuffix("_service").replace("_", " ").title()


# Jalankan service yang dipilih
def buka(service: str) -> None:
    try:
        module = importlib.import_module(f"{service}.main")
        module.run()
    except (KeyboardInterrupt, EOFError):
        pass
    except Exception as exc:
        tui.gagal(f"{nama_tampil(service)} berhenti: {exc}")


# Tampilkan menu utama lalu buka service
def main() -> None:
    services = daftar_service()
    tui.banner("P E S E N I N", "Sistem pemesanan take away kantin")

    if not services:
        tui.gagal("Tidak ada menu yang ditemukan.")
        return

    pilihan = [questionary.Choice(nama_tampil(s), value=s) for s in services]
    pilihan += [questionary.Separator(), "Keluar"]

    try:
        while True:
            service = tui.pilih("Mau buka apa?", pilihan)
            if service in (None, "Keluar"):
                break
            buka(service)
    except (KeyboardInterrupt, EOFError):
        pass
    tui.info("Sampai jumpa!")


if __name__ == "__main__":
    main()
