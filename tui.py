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
    return questionary.select(prompt, choices=choices, style=STYLE,
                              qmark=">", **kwargs).ask()


# Minta input teks dari pengguna
def tanya(prompt: str, default: str = "", **kwargs):
    return questionary.text(prompt, default=default, style=STYLE,
                            qmark=">", **kwargs).ask()


# Minta jawaban ya atau tidak
def konfirmasi(prompt: str, default: bool = False):
    return questionary.confirm(prompt, default=default, style=STYLE,
                               qmark=">").ask()
