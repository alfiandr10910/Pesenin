# Pastikan aktor sudah login
def butuh_login(actor: dict | None) -> None:
    if not actor:
        raise PermissionError("Harus login dulu")


# Pastikan aktor punya role tertentu
def butuh_role(actor: dict | None, role: str) -> None:
    butuh_login(actor)
    if actor.get("role") != role:
        raise PermissionError(f"Aksi ini hanya untuk {role}")
