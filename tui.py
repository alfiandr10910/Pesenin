import questionary

STYLE = questionary.Style([
    ("qmark", "fg:cyan bold"),
    ("question", "bold"),
    ("answer", "fg:green bold"),
    ("pointer", "fg:cyan bold"),
    ("highlighted", "fg:cyan bold"),
    ("selected", "fg:green"),
    ("separator", "fg:gray"),
    ("instruction", "fg:cyan"),
])

_JUDUL = "P E S E N I N"
_TAGLINE = "Take Away Kantin Kampus"
_LEBAR = 50


# Cetak satu baris isi kotak banner
def _baris(teks: str, style: str) -> None:
    questionary.print(f"  |  {teks:<{_LEBAR - 4}}  |", style=style)


# Cetak banner dengan judul dan subjudul
def banner(judul: str = _JUDUL, subtitle: str = "") -> None:
    questionary.print(f"\n  +{'-' * _LEBAR}+", style="fg:cyan")
    _baris(judul, "bold fg:cyan")
    _baris(_TAGLINE, "fg:gray")
    questionary.print(f"  +{'-' * _LEBAR}+", style="fg:cyan")
    if subtitle:
        questionary.print(f"  {subtitle}", style="italic fg:gray")
    print()


# Cetak judul bagian dan garis bawah
def judul(teks: str) -> None:
    questionary.print(f"  > {teks}", style="bold fg:cyan")
    questionary.print(f"  {'-' * _LEBAR}", style="fg:gray")


# Cetak pesan berhasil
def ok(pesan: str) -> None:
    questionary.print(f"  [+] {pesan}", style="fg:green")


# Cetak pesan gagal
def gagal(pesan: str) -> None:
    questionary.print(f"  [x] {pesan}", style="fg:red")


# Cetak pesan info
def info(pesan: str) -> None:
    questionary.print(f"  [-] {pesan}", style="fg:yellow")


# Tampilkan menu pilihan dengan panah
def pilih(prompt: str, choices, **kwargs):
    return questionary.select(f"{prompt}", choices=choices, style=STYLE,
                              qmark=">", **kwargs).ask()


# Bangun satu opsi menu: label jadi nilai (bisa diganti), beri petunjuk dan status
def opsi(label: str, petunjuk: str = "", aktif: bool = True,
         alasan: str = "belum tersedia", value=None):
    teks = f"{label} - {petunjuk}" if petunjuk else label
    return questionary.Choice(teks, value=label if value is None else value,
                              disabled=None if aktif else alasan)


# Tampilkan daftar menu yang sudah dikelompokkan per tenant
def daftar_menu(grup: list[dict]) -> None:
    judul("Daftar Menu per Tenant")
    if not grup:
        info("Belum ada menu.")
        return
    for g in grup:
        info(f"{g['nama_toko']} ({g['id_tenant']})")
        for m in g["menu"]:
            stok = int(m.get("stok", 0))
            status = f"stok {stok}" if m.get("tersedia", stok > 0) and stok > 0 else "habis"
            info(f"  [{m['id']}] {m['nama']} - Rp{m['harga']:,} - {status}")


# Minta input teks dari pengguna
def tanya(prompt: str, default: str = "", **kwargs):
    return questionary.text(prompt, default=default, style=STYLE,
                            qmark=">", **kwargs).ask()


# Minta input sandi tanpa menampilkan isinya
def sandi(prompt: str, **kwargs):
    return questionary.password(prompt, style=STYLE, qmark=">", **kwargs).ask()


# Minta jawaban ya atau tidak
def konfirmasi(prompt: str, default: bool = False):
    return questionary.confirm(prompt, default=default, style=STYLE,
                               qmark=">").ask()


# Tanya beberapa field, ulangi hanya isian yang salah
def form(fields, validasi, data=None):
    data = dict(data or {})
    antre = list(fields)
    labels = {key: label for key, label, _ in fields}
    while True:
        for key, label, mode in antre:
            while True:
                if mode == "sandi":
                    nilai = sandi(f"{label}:")
                else:
                    nilai = tanya(f"{label}:", default=str(data.get(key, "")))
                if nilai is not None:
                    data[key] = nilai if mode == "sandi" else nilai.strip()
                    break
                if konfirmasi("Batalkan pengisian ini?", default=True):
                    return None

        errors = validasi(data)
        if not errors:
            return data

        gagal("Isian berikut perlu diperbaiki")
        for key, pesan in errors.items():
            info(f"{labels.get(key, key)}: {pesan}")
            data.pop(key, None)
        antre = [field for field in fields if field[0] in errors]

