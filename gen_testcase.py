"""Generate test case unit + integrasi ke docs/unit-integration/ (bertimestamp).

Cukup: python gen_testcase.py

Skrip menjalankan pytest (junitxml sementara, lalu dihapus), lalu menyusun
tabel test case format QA ke docs/unit-integration/testcase-<timestamp>.csv.
Hasil yang diharapkan diambil dari `assert` / `pytest.raises` di tiap test;
status diambil dari hasil eksekusi.
"""

import ast
import csv
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "docs" / "unit-integration"
HEADER = ["ID", "Modul", "Fitur", "Jenis", "Tipe", "Skenario", "Prasyarat",
          "Langkah", "Data Uji", "Hasil Diharapkan", "Hasil Aktual", "Status",
          "Prioritas", "Catatan"]

MODUL = {
    "auth_service": "auth_service",
    "cart_service": "cart_service",
    "menu_service": "menu_service",
    "order_service": "order_service",
    "rating_service": "rating_service",
    "ulasan_service": "ulasan_service",
    "user_service": "user_service",
    "integrasi": "integrasi",
}
FITUR = {
    "test_models": "Token Model",
    "test_repository": "Token Repository",
    "test_service": "Token Service",
    "test_cart": "Keranjang",
    "test_menu": "Menu",
    "test_order": "Pesanan",
    "test_rating": "Rating",
    "test_ulasan": "Ulasan",
    "test_user_service": "User",
    "test_integration": "End-to-End",
}
NEGATIF = ("tolak", "invalid", "salah", "gagal", "bukan", "hanya", "wajib",
           "belum", "kosong", "rusak", "kedaluwarsa", "tidak", "terbatas",
           "negatif")
EDGE = ("edge", "terakhir", "kompatibel", "tanpa_file", "tanpa_menyimpan",
        "menimpa", "pertama")
PRIORITAS_TINGGI = ("token", "owner", "pemilik", "role", "mahasiswa", "stok",
                    "status", "password", "akses", "unik", "kedaluwarsa",
                    "terbatas", "tidak_ditemukan")


# Nama fungsi dasar (buang bagian [parametrik])
def _dasar(nama: str) -> str:
    return nama.split("[", 1)[0]


# ID parameter pytest (isi kurung siku) bila ada
def _param(nama: str) -> str:
    return nama[len(_dasar(nama)):].strip("[]")


# Ambil hasil yang diharapkan dari assert dan pytest.raises di tiap fungsi test
def _harapan(path: Path) -> dict[str, str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        return {}
    hasil: dict[str, str] = {}
    for node in ast.walk(tree):
        if not (isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
            continue
        bagian: list[str] = []
        for sub in ast.walk(node):
            if isinstance(sub, ast.Assert):
                bagian.append("assert " + ast.unparse(sub.test))
            elif isinstance(sub, ast.Call) and _pytest_raises(sub):
                exc = ast.unparse(sub.args[0]) if sub.args else "Error"
                bagian.append(f"raises {exc}")
        unik: list[str] = []
        for b in bagian:
            b = " ".join(b.split())
            if b and b not in unik:
                unik.append(b)
        teks = "; ".join(unik) if unik else "Sesuai skenario"
        hasil[node.name] = teks[:300]
    return hasil


def _pytest_raises(call: ast.Call) -> bool:
    fn = call.func
    return (isinstance(fn, ast.Attribute) and fn.attr == "raises"
            and isinstance(fn.value, ast.Name) and fn.value.id == "pytest")


def _tipe(nama: str) -> str:
    n = nama.lower()
    if any(k in n for k in NEGATIF):
        return "Negatif"
    if any(k in n for k in EDGE):
        return "Edge"
    return "Positif"


def _prioritas(nama: str) -> str:
    n = nama.lower()
    if any(k in n for k in PRIORITAS_TINGGI):
        return "Tinggi"
    if "model" in n or "format" in n:
        return "Rendah"
    return "Sedang"


def _modul(file: str) -> str:
    if file == "test_integration.py" or not file.endswith(".py"):
        return "integrasi"
    bagian = Path(file).parts
    return bagian[0] if len(bagian) > 1 else "integrasi"


def _status(tc: ET.Element) -> tuple[str, str]:
    for tag, label in (("failure", "Fail"), ("error", "Error"),
                       ("skipped", "Skip")):
        node = tc.find(tag)
        if node is not None:
            pesan = (node.get("message") or "").strip().splitlines()
            return label, (pesan[0][:200] if pesan else "")
    return "Pass", "Sesuai"


def main() -> int:
    with tempfile.NamedTemporaryFile(suffix=".xml", delete=False) as f:
        xml_path = Path(f.name)

    hasil = subprocess.run(
        [sys.executable, "-m", "pytest", "--junitxml", str(xml_path), "-q"],
        cwd=ROOT,
    )
    root = ET.parse(xml_path).getroot()
    xml_path.unlink(missing_ok=True)

    harapan_cache: dict[Path, dict[str, str]] = {}
    baris = []
    for tc in root.iter("testcase"):
        classname = tc.get("classname", "")
        nama = tc.get("name", "")
        file = classname.replace(".", "/") + ".py"
        path = ROOT / file
        if path not in harapan_cache:
            harapan_cache[path] = _harapan(path)
        harapan = harapan_cache[path].get(_dasar(nama), "Sesuai skenario")

        modul = _modul(file)
        status, aktual = _status(tc)
        param = _param(nama)
        skenario = _dasar(nama).removeprefix("test_").replace("_", " ")
        if param:
            skenario += f" (varian: {param})"

        baris.append({
            "ID": "",
            "Modul": modul,
            "Fitur": FITUR.get(Path(file).stem, Path(file).stem.replace("test_", "").title()),
            "Jenis": "Integrasi" if modul == "integrasi" else "Unit",
            "Tipe": _tipe(_dasar(nama)),
            "Skenario": skenario.capitalize(),
            "Prasyarat": "Data sementara" if modul == "integrasi" else "-",
            "Langkah": f"Jalankan {_dasar(nama)}()",
            "Data Uji": param or "-",
            "Hasil Diharapkan": harapan,
            "Hasil Aktual": aktual,
            "Status": status,
            "Prioritas": _prioritas(_dasar(nama)),
            "Catatan": f"{file}::{nama}",
        })

    # Kelompokkan per modul (alfabetis, integrasi paling akhir) lalu per fitur
    baris.sort(key=lambda b: (b["Modul"] == "integrasi", b["Modul"], b["Fitur"]))
    hitung: dict[str, int] = {}
    for b in baris:
        modul = b["Modul"]
        hitung[modul] = hitung.get(modul, 0) + 1
        prefix = "INT" if modul == "integrasi" else modul.split("_")[0].upper()
        b["ID"] = f"TC-{prefix}-{hitung[modul]:02d}"

    REPORT = OUT_DIR / f"testcase-{datetime.now():%Y%m%d-%H%M%S}.csv"
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    with REPORT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(baris)

    lulus = sum(b["Status"] == "Pass" for b in baris)
    print(f"{len(baris)} test case, {lulus} pass, {len(baris) - lulus} tidak pass")
    print(f"Tabel disimpan: {REPORT}")
    return hasil.returncode


if __name__ == "__main__":
    raise SystemExit(main())