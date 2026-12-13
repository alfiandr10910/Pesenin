import tui
from . import service

JUDUL = "Menu Makanan"

AKSI = [
    "Lihat semua menu",
    "Tambah menu",
    "Cari menu",
    "Filter kategori",
    "Edit menu",
    "Hapus menu",
    "Update stok",
    "Detail menu",
    "Update ketersediaan",
    "Kembali",
]


# Minta input teks lalu rapikan spasinya
def _teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


# Minta input lalu ubah ke angka
def _angka(prompt: str):
    nilai = _teks(prompt)
    try:
        return int(nilai)
    except (TypeError, ValueError):
        return None


# Minta data lalu tambah menu baru
def _tambah():
    nama = _teks("Nama menu:")
    kategori = _teks("Kategori:")
    deskripsi = _teks("Deskripsi:")
    harga = _angka("Harga:")
    stok = _angka("Stok:")
    if None in (nama, kategori, deskripsi) or harga is None or stok is None:
        tui.gagal("Data belum lengkap atau angka tidak valid")
        return
    service.tambah_menu(nama, kategori, harga, deskripsi, stok)


# Minta nama lalu cari menu
def _cari():
    nama = _teks("Nama menu:")
    if nama is None:
        return
    service.cari_menu(nama)


# Minta kategori lalu tampilkan menu
def _filter():
    kategori = _teks("Kategori:")
    if kategori is None:
        return
    service.filter_kategori(kategori)


# Minta data lalu ubah menu
def _edit():
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    nama = _teks("Nama baru:")
    kategori = _teks("Kategori baru:")
    harga = _angka("Harga baru:")
    deskripsi = _teks("Deskripsi baru:")
    if None in (nama, kategori, deskripsi) or harga is None:
        tui.gagal("Data belum lengkap atau angka tidak valid")
        return
    service.edit_menu(id_menu, nama, kategori, harga, deskripsi)


# Minta ID lalu hapus menu
def _hapus():
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    service.hapus_menu(id_menu)


# Minta ID dan stok lalu perbarui stok
def _update_stok():
    id_menu = _angka("ID menu:")
    stok = _angka("Stok baru:")
    if id_menu is None or stok is None:
        tui.gagal("ID menu dan stok harus angka")
        return
    service.update_stok(id_menu, stok)


# Minta ID lalu tampilkan detail menu
def _detail():
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    service.detail_menu(id_menu)


# Minta ID dan status lalu ubah ketersediaan
def _ketersediaan():
    id_menu = _angka("ID menu:")
    if id_menu is None:
        tui.gagal("ID menu harus angka")
        return
    tersedia = tui.konfirmasi("Tersedia?", default=True)
    if tersedia is None:
        return
    service.update_ketersediaan(id_menu, tersedia)


# Tampilkan menu lalu jalankan pilihan
def run() -> None:
    tui.banner(JUDUL, "Kelola daftar menu kantin")
    aksi = {
        "Lihat semua menu": service.tampilkan_menu,
        "Tambah menu": _tambah,
        "Cari menu": _cari,
        "Filter kategori": _filter,
        "Edit menu": _edit,
        "Hapus menu": _hapus,
        "Update stok": _update_stok,
        "Detail menu": _detail,
        "Update ketersediaan": _ketersediaan,
    }
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", AKSI)
            if pilih is None or pilih == "Kembali":
                return
            aksi[pilih]()
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()
