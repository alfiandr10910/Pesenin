from auth_service.service import auth_service_default


# Sesi tidak valid atau token kedaluwarsa; root kembali ke layar akun
class AuthError(PermissionError):
    code = "AUTH_ERROR"


# Service auth yang dipakai untuk memeriksa token
def _auth():
    return auth_service_default()


# Ambil klaim token dari sesi, gagal jika token tidak valid
def _klaim(sesi: dict | None) -> dict:
    token = str((sesi or {}).get("token", "")).strip()
    if not token:
        raise AuthError("Sesi tidak ditemukan, silakan login ulang")
    try:
        return _auth().verify(token)
    except Exception as exc:
        raise AuthError(str(exc)) from exc


# Pastikan sesi punya token yang masih valid
def butuh_login(sesi: dict | None) -> dict:
    return _klaim(sesi)


# Pastikan role di token sesuai; role selalu dari token, bukan dari sesi
def butuh_role(sesi: dict | None, role: str) -> dict:
    klaim = _klaim(sesi)
    if klaim.get("role") != role:
        raise PermissionError(f"Aksi ini hanya untuk {role}")
    return klaim
