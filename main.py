"""Root CLI: sesi/token, role, dan dispatch dinamis ke main.py tiap service."""
import importlib
import inspect
from pathlib import Path

import questionary

from auth_service.repository import TokenRepository
from auth_service.service import AuthService
from user_service.repository import UserRepository
from user_service.service import UserService

ROOT = Path(__file__).parent

auth = AuthService(TokenRepository())
users = UserService(UserRepository())


def _daftar_service() -> list[tuple[str, callable]]:
    services = []
    for folder in sorted(ROOT.iterdir()):
        if not folder.is_dir() or not (folder / "main.py").is_file():
            continue
        try:
            module = importlib.import_module(f"{folder.name}.main")
        except ImportError:
            continue
        run = getattr(module, "run", None)
        if callable(run):
            label = folder.name.removesuffix("_service").replace("_", " ").title()
            services.append((label, run))
    return services


def _sesi() -> dict | None:
    token = questionary.text("Token (kosongkan untuk batal):").ask()
    if not token:
        return None
    try:
        auth.repo = TokenRepository()
        claims = auth.verify(token.strip())
        return {"token": token.strip(), **users.get_user(claims["sub"])}
    except Exception as e:
        questionary.print(f"Token tidak valid: {e}", style="fg:red")
        return None


def _jalankan(run: callable, actor: dict | None) -> None:
    if inspect.signature(run).parameters:
        run(actor)
    else:
        run()


def main() -> None:
    services = dict(_daftar_service())
    actor = None
    try:
        while True:
            status = f"Login: {actor['email']}" if actor else "Belum login"
            pilih = questionary.select(
                f"PESENIN - CLI Microservices [{status}]",
                choices=[*services, "Login / ganti token", "Keluar"],
            ).ask()
            if pilih is None or pilih == "Keluar":
                return
            if pilih == "Login / ganti token":
                actor = _sesi()
            else:
                _jalankan(services[pilih], actor)
    except (KeyboardInterrupt, EOFError):
        print("\nSampai jumpa!")


if __name__ == "__main__":
    main()
