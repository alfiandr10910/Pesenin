import importlib
import re
from pathlib import Path

BASE_DIR = Path(__file__).parent
services_pattern = re.compile(r"^.+_service$")

services = sorted(
    item.name
    for item in BASE_DIR.iterdir()
    if item.is_dir() and services_pattern.match(item.name)
)

if __name__ == "__main__":
    while True:
        for i, v in enumerate(services, start=1):
            print(f"{i}. {v}")
        print("0. Keluar")

        try:
            choice = int(input("Pilih opsi services : "))
        except ValueError:
            print("Input harus angka. Pilih lagi")
            continue

        if choice == 0:
            break
        if not (0 < choice <= len(services)):
            print("Tidak ada services tersebut. Pilih lagi")
            continue

        module = importlib.import_module(f"{services[choice - 1]}.main")
        module.run()
