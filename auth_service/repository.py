from user_service.repository import UserProfileRepository
from auth_service.service import TokenService

class AuthRepository:
    def __init__(self, user_service: UserProfileRepository):
        self.user_service = user_service
        self.token_service = TokenService()

    def get_user_by_username(self, username: str):
        return self.user_service.get_user_by_username(username)

    def register_user(self, user_profile):
        self.user_service.add(user_profile)
    def login_user(self, username: str, password: str):
        user = self.get_user_by_username(username)
        if user and user.profile.get("password") == password:
            return self.token_service.create(user.id)
        return None