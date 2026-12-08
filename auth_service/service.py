from .authorization import require_permission
from .errors import InvalidCredentialsError, TokenError
from .models import Credential, Role
from .repository import CredentialRepository
from .security import hash_password, verify_password
from .token_service import TokenService


class AuthService:
    """Lapisan bisnis auth_service: registrasi kredensial, login, dan token.

    Validasi input adalah tanggung jawab user_service, bukan di sini.
    """

    def __init__(self, repo: CredentialRepository, tokens: TokenService):
        self.repo = repo
        self.tokens = tokens

    def register(self, data: dict) -> dict:
        credential = Credential(
            id=Credential.new_id(),
            role=Role(data["role"]),
            email=data["email"].strip().lower(),
            password_hash=hash_password(data["password"]),
        )
        self.repo.add(credential)
        return credential.to_public()

    def login(self, email: str, password: str) -> dict:
        credential = self.repo.get_by_email(email.strip().lower())
        if credential is None or not verify_password(password, credential.password_hash):
            raise InvalidCredentialsError("Email atau password salah")
        token = self.tokens.create(credential.id, credential.role.value)
        return {
            "access_token": token,
            "token_type": "Bearer",
            "expires_in": self.tokens.ttl_seconds,
            "user": credential.to_public(),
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

    def get_identity(self, token: str) -> dict:
        """Identitas login milik token. Profil lengkap ada di user_service."""
        claims = self.authenticate(token)
        return self.repo.get_by_id(claims["sub"]).to_public()
