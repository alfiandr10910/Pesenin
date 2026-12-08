from .errors import NotFoundError, ValidationError
from .models import Role, UserProfile
from .repository import UserProfileRepository
from .validators import validate_mahasiswa, validate_tenant


class UserService:
    """Lapisan bisnis user_service: pengelolaan profil pengguna."""

    def __init__(self, repo: UserProfileRepository):
        self.repo = repo

    def register_mahasiswa(self, data: dict, user_id: str | None = None) -> dict:
        errors = validate_mahasiswa(data)
        if errors:
            raise ValidationError(errors)
        user = UserProfile(
            id=user_id or UserProfile.new_id(),
            role=Role.MAHASISWA,
            profile={
                "nim": data["nim"].strip(),
                "nama_lengkap": data["nama_lengkap"].strip(),
                "nomor_telepon": data["nomor_telepon"].strip(),
            },
        )
        self.repo.add(user)
        return user.to_public()

    def register_tenant(self, data: dict, user_id: str | None = None) -> dict:
        errors = validate_tenant(data)
        if errors:
            raise ValidationError(errors)
        user = UserProfile(
            id=user_id or UserProfile.new_id(),
            role=Role.TENANT,
            profile={
                "nama_toko": data["nama_toko"].strip(),
                "nama_pemilik": data["nama_pemilik"].strip(),
                "nomor_kontak": data["nomor_kontak"].strip(),
                "deskripsi_toko": data["deskripsi_toko"].strip(),
            },
        )
        self.repo.add(user)
        return user.to_public()

    def get_profile(self, user_id: str) -> dict:
        user = self.repo.get_by_id(user_id)
        if user is None:
            raise NotFoundError("Profil pengguna tidak ditemukan")
        return user.to_public()

    def get_profile_by_nim(self, nim: str) -> dict:
        user = self.repo.get_by_nim(nim.strip())
        if user is None:
            raise NotFoundError("Profil dengan NIM tersebut tidak ditemukan")
        return user.to_public()
