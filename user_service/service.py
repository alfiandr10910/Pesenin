import itertools
import re
import string

from pydantic import ValidationError as PydanticValidationError

from .errors import UserNotFoundError, ValidationError
from .models import (ROLE_FIELDS, ROLE_INPUT, Role, User,
                     format_errors)
from .repository import UserRepository
from .security import cek_password, hash_password, validasi_password


# Pastikan aktor hanya mengakses profilnya sendiri
def _butuh_pemilik(actor: dict | None, user_id: str) -> None:
    if actor is not None and actor.get("id") != user_id:
        raise PermissionError("Hanya boleh mengakses profil sendiri")


# Ambil 3 huruf dari nama toko, pilih kode bebas jika bentrok
def _kode_tenant(nama: str, terpakai: set[str]) -> str:
    kata = [k for k in re.split(r"[^A-Za-z]+", nama.upper()) if k]
    huruf = "".join(k[0] for k in kata)
    huruf = (huruf + "".join(kata) + "XXX")[:3]
    if huruf not in terpakai:
        return huruf
    for gabungan in itertools.product(string.ascii_uppercase, repeat=3):
        kode = "".join(gabungan)
        if kode not in terpakai:
            return kode
    raise ValueError("Kode tenant sudah habis")


class UserService:
    # Siapkan service dengan repository
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # Periksa data registrasi tanpa menyimpan
    def periksa_registrasi(self, role: Role, data: dict) -> dict:
        role = Role(role)
        data = dict(data)
        password = str(data.pop("password", ""))
        errors: dict[str, str] = {}
        try:
            validasi_password(password)
        except ValueError as exc:
            errors["password"] = str(exc)

        try:
            validated = ROLE_INPUT[role](**data)
        except PydanticValidationError as exc:
            errors.update(format_errors(exc, role))
            return errors

        if self.repo.get_by_email(validated.email):
            errors["email"] = "Email sudah terdaftar"
        nim = getattr(validated, "nim", None)
        if nim and self.repo.get_by_nim(nim):
            errors["nim"] = "NIM sudah terdaftar"
        return errors

    # Validasi input lalu simpan user baru
    def _daftar(self, role: Role, data: dict) -> dict:
        errors = self.periksa_registrasi(role, data)
        if errors:
            raise ValidationError(errors)

        data = dict(data)
        password = str(data.pop("password", ""))
        validated = ROLE_INPUT[role](**data)

        user_id = User.new_id()
        if role == Role.TENANT:
            terpakai = {u.id for u in self.repo.list_all(Role.TENANT)}
            user_id = _kode_tenant(validated.nama_toko, terpakai)

        user = User(
            id=user_id,
            role=role,
            email=validated.email,
            password_hash=hash_password(password),
            profile={field: getattr(validated, field)
                     for field in ROLE_FIELDS[role]},
        )
        self.repo.add(user)
        return user.to_public()

    # Daftarkan mahasiswa baru
    def register_mahasiswa(self, data: dict) -> dict:
        return self._daftar(Role.MAHASISWA, data)

    # Daftarkan tenant baru
    def register_tenant(self, data: dict) -> dict:
        return self._daftar(Role.TENANT, data)

    # Cocokkan email dan password untuk login
    def authenticate(self, data: dict) -> dict:
        email = str(data.get("email", "")).strip().lower()
        password = str(data.get("password", ""))
        user = self.repo.get_by_email(email)
        if user is None or not cek_password(password, user.password_hash):
            raise ValidationError({"login": "Email atau password salah"})
        return user.to_public()

    # Ambil daftar user, bisa per role
    def list_users(self, role: Role | str | None = None) -> list[dict]:
        role_enum = self._parse_role(role)
        return [user.to_public() for user in self.repo.list_all(role_enum)]

    # Ambil data tenant yang boleh dilihat siapa saja
    def list_tenants_publik(self) -> list[dict]:
        return [
            {"id": user.id, **user.profile}
            for user in self.repo.list_all(Role.TENANT)
        ]

    # Ambil satu user berdasarkan ID
    def get_user(self, user_id: str, actor: dict | None = None) -> dict:
        user_id = user_id.strip()
        _butuh_pemilik(actor, user_id)
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")
        return user.to_public()

    # Periksa perubahan profil tanpa menyimpan
    def periksa_update(self, user_id: str, data: dict, actor: dict | None = None) -> dict:
        user_id = user_id.strip()
        _butuh_pemilik(actor, user_id)
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")

        data = dict(data)
        password = data.pop("password", None)
        errors: dict[str, str] = {}
        if password:
            try:
                validasi_password(password)
            except ValueError as exc:
                errors["password"] = str(exc)

        candidate = {"email": user.email, **user.profile}
        candidate.update({key: value for key, value in data.items()
                          if value is not None})
        try:
            validated = ROLE_INPUT[user.role](**candidate)
        except PydanticValidationError as exc:
            errors.update(format_errors(exc, user.role))
            return errors

        lain = self.repo.get_by_email(validated.email)
        if lain and lain.id != user.id:
            errors["email"] = "Email sudah terdaftar"
        nim = getattr(validated, "nim", None)
        if nim:
            lain = self.repo.get_by_nim(nim)
            if lain and lain.id != user.id:
                errors["nim"] = "NIM sudah terdaftar"
        return errors

    # Validasi lalu perbarui data user
    def update_user(self, user_id: str, data: dict, actor: dict | None = None) -> dict:
        user_id = user_id.strip()
        _butuh_pemilik(actor, user_id)
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")

        data = dict(data)
        password = data.pop("password", None)
        errors: dict[str, str] = {}
        if password:
            try:
                validasi_password(password)
            except ValueError as exc:
                errors["password"] = str(exc)

        candidate = {"email": user.email, **user.profile}
        candidate.update({key: value for key, value in data.items()
                          if value is not None})

        schema = ROLE_INPUT[user.role]
        try:
            validated = schema(**candidate)
        except PydanticValidationError as exc:
            errors.update(format_errors(exc, user.role))

        if errors:
            raise ValidationError(errors)

        update = {
            "email": validated.email,
            "profile": {field: getattr(validated, field)
                        for field in ROLE_FIELDS[user.role]},
        }
        if password:
            update["password_hash"] = hash_password(password)
        updated = user.model_copy(update=update)
        self.repo.update(updated)
        return updated.to_public()

    # Hapus user berdasarkan ID
    def delete_user(self, user_id: str) -> dict:
        user = self.repo.delete(user_id.strip())
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")
        return user.to_public()

    # Ubah role teks menjadi enum Role
    @staticmethod
    def _parse_role(role: Role | str | None) -> Role | None:
        if role is None or isinstance(role, Role):
            return role
        try:
            return Role(role)
        except ValueError as exc:
            raise ValidationError({"role": f"Peran tidak dikenal: {role}"}) from exc


# Buat service user dengan penyimpanan bawaan
def user_service_default() -> UserService:
    from pathlib import Path
    from .repository import UserRepository
    path = Path(__file__).resolve().parent.parent / "data" / "users.json"
    return UserService(UserRepository(str(path)))
