import tui
from akses import butuh_login
from . import service

JUDUL = "Ulasan"

AKSI_MAHASISWA = ["Lihat ulasan", "Buat ulasan", "Kembali"]


def _tanya_teks(prompt: str):
    nilai = tui.tanya(prompt)
    return None if nilai is None else nilai.strip()


def run(actor: dict | None = None) -> None:
    butuh_login(actor)
    tui.banner(JUDUL, "Beri ulasan restoran")
    aksi = AKSI_MAHASISWA
    try:
        while True:
            pilih = tui.pilih("Pilih aksi:", aksi)
            if pilih is None or pilih == "Kembali":
                return
            if pilih == "Lihat ulasan":
                from ulasan_service.service import buat_ulasan
                # Tampilkan ulasan exist (sederhana)
                from ulasan_service.repository import load_ulasan
                ulasans = load_ulasan()
                if not ulasans:
                    tui.info("Belum ada ulasan.")
                    continue
                tui.judul("Ulasan Tersimpan")
                for u in ulasans:
                    tui.info(f"  {u.get('id_ulasan', '-')}: {u.get('komentar', '-')[:50]}...")
            elif pilih == "Buat ulasan":
                from menu_service.service import baca_menu
                from user_service.service import user_service_default

                butuh_login(actor)
                menus = baca_menu()
                users = user_service_default().list_users()
                tenants = [u for u in users if u.get("role") == "tenant"]
                mahasiswa_nim = str(actor.get("profile", {}).get("nim", "")).strip()

                # Pilih tenant
                field_tenant = [("id_tenant", "Kode tenant", "teks")]
                data_tenant = tui.form(field_tenant, lambda x: True)
                if data_tenant is None:
                    return
                id_tenant = data_tenant.get("id_tenant", "").strip()

                # Pilih menu yang pernah diorder (sederhana: tampilkan semua menu tenant)
                fields = [("menu_id", "Menu ID", "teks"), ("komentar", "Komentar ulasan", "teks")]
                data_menu = tui.form(fields, lambda isi: True)
                if data_menu is None:
                    return

                menu_id = int(data_menu.get("menu_id", 0))
                komentar = data_menu.get("komentar", "").strip()

                if menu_id <= 0:
                    tui.gagal("Menu ID harus valid")
                    return

                try:
                    record = buat_ulasan({"id_tenant": id_tenant, "komentar": komentar}, actor)
                    tui.ok(f"Ulasan berhasil dibuat: {record['id_ulasan']}")
                except ValueError as e:
                    tui.gagal(str(e))
    except (KeyboardInterrupt, EOFError):
        pass


if __name__ == "__main__":
    run()