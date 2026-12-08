import re
from pathlib import Path

services = []
services_pattern = re.compile(r"^.+_service$")

for item in Path("./").iterdir():
    if item.is_dir() and services_pattern.match(item.name):
        services.append(item.name)

if __name__ == "__main__":
    while True:
        for i, v in enumerate(services, start=1):
            print(f"{i}. {v}")
        service = int(input("Pilih opsi services : "))
        if not(0 < service <= len(services)):
            print("Tidak ada services tersebut. Pilih lagi")
        break
            
