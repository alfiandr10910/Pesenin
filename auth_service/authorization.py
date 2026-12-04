from .errors import ForbiddenError
from .models import Role

PERMISSIONS: dict[Role, set[str]] = {
    Role.MAHASISWA: {
        "menu:lihat", "keranjang:kelola", "pesanan:buat",
        "pesanan:lihat_sendiri", "profil:kelola",
    },
    Role.TENANT: {
        "menu:lihat", "menu:kelola", "stok:kelola",
        "pesanan:kelola", "profil:kelola",
    },
}


def has_permission(role: Role, permission: str) -> bool:
    return permission in PERMISSIONS.get(role, set())

def require_permission(claims: dict, permission: str) -> None:
    role = Role(claims["role"])
    if not has_permission(role, permission):
        raise ForbiddenError(f"Peran '{role.value}' tidak punya akses '{permission}'")


def require_role(claims: dict, *roles: Role) -> None:
    if Role(claims["role"]) not in roles:
        daftar = ", ".join(r.value for r in roles)
        raise ForbiddenError(f"Hanya untuk peran: {daftar}")
