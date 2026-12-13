from pydantic import ValidationError as PydanticValidationError

from .errors import UserNotFoundError, ValidationError
from .models import (ROLE_FIELDS, ROLE_INPUT, Role, User,
                     format_errors)
from .repository import UserRepository


class UserService:
    # Siapkan service dengan repository
    def __init__(self, repo: UserRepository):
        self.repo = repo

    # Validasi input lalu simpan user baru
    def _daftar(self, role: Role, data: dict) -> dict:
        schema = ROLE_INPUT[role]
        try:
            validated = schema(**data)
        except PydanticValidationError as exc:
            raise ValidationError(format_errors(exc, role)) from exc

        user = User(
            id=User.new_id(),
            role=role,
            email=validated.email,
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

    # Ambil daftar user, bisa per role
    def list_users(self, role: Role | str | None = None) -> list[dict]:
        role_enum = self._parse_role(role)
        return [user.to_public() for user in self.repo.list_all(role_enum)]

    # Ambil satu user berdasarkan ID
    def get_user(self, user_id: str) -> dict:
        user = self.repo.get_by_id(user_id.strip())
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")
        return user.to_public()

    # Validasi lalu perbarui data user
    def update_user(self, user_id: str, data: dict) -> dict:
        user = self.repo.get_by_id(user_id.strip())
        if user is None:
            raise UserNotFoundError("User tidak ditemukan")

        candidate = {"email": user.email, **user.profile}
        candidate.update({key: value for key, value in data.items()
                          if value is not None})

        schema = ROLE_INPUT[user.role]
        try:
            validated = schema(**candidate)
        except PydanticValidationError as exc:
            raise ValidationError(format_errors(exc, user.role)) from exc

        updated = user.model_copy(update={
            "email": validated.email,
            "profile": {field: getattr(validated, field)
                        for field in ROLE_FIELDS[user.role]},
        })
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
