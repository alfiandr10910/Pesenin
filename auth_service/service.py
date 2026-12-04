from .authorization import require_permission
from .errors import InvalidCredentialsError, TokenError, ValidationError
from .models import Role, User
from .repository import UserRepository
from .security import hash_password, verify_password
from .token_service import TokenService
from .validators import validate_mahasiswa, validate_tenant


class AuthService:
    def __init__(self, repo: UserRepository, tokens: TokenService):
        self.repo = repo
        self.tokens = tokens

    def register_mahasiswa(self, data: dict) -> dict:
        errors = validate_mahasiswa(data)
        if errors:
            raise ValidationError(errors)
        user = User(
            id=User.new_id(),
            role=Role.MAHASISWA,
            email=data["email"].strip().lower(),
            password_hash=hash_password(data["password"]),
            profile={
                "nim": data["nim"].strip(),
                "nama_lengkap": data["nama_lengkap"].strip(),
                "nomor_telepon": data["nomor_telepon"].strip(),
            },
        )
        self.repo.add(user)
        return user.to_public()

    def register_tenant(self, data: dict) -> dict:
        errors = validate_tenant(data)
        if errors:
            raise ValidationError(errors)
        user = User(
            id=User.new_id(),
            role=Role.TENANT,
            email=data["email"].strip().lower(),
            password_hash=hash_password(data["password"]),
            profile={
                "nama_toko": data["nama_toko"].strip(),
                "nama_pemilik": data["nama_pemilik"].strip(),
                "nomor_kontak": data["nomor_kontak"].strip(),
                "deskripsi_toko": data["deskripsi_toko"].strip(),
            },
        )
        self.repo.add(user)
        return user.to_public()

    def login(self, email: str, password: str) -> dict:
        user = self.repo.get_by_email(email.strip().lower())
        if user is None or not verify_password(password, user.password_hash):
            raise InvalidCredentialsError("Email atau password salah")
        token = self.tokens.create(user.id, user.role.value)
        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": self.tokens.ttl_seconds,
            "user": user.to_public(),
        }

    def authenticate(self, token: str) -> dict:
        claims = self.tokens.verify(token)
        if self.repo.get_by_id(claims["sub"]) is None:
            raise TokenError("Akun untuk token ini sudah tidak ada")
        return claims

    def authorize(self, token: str, permission: str) -> dict:
        claims = self.authenticate(token)
        require_permission(claims, permission)
        return claims

    def get_profile(self, token: str) -> dict:
        claims = self.authorize(token, "profil:kelola")
        return self.repo.get_by_id(claims["sub"]).to_public()
