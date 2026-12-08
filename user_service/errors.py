"""Profil pengguna.

Kredensial login (email/password) dikelola auth_service; di sini hanya data profil.
"""


class UserServiceError(Exception):
    code = "USER_ERROR"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(UserServiceError):
    code = "VALIDATION_ERROR"

    def __init__(self, errors: dict):
        super().__init__("Data tidak valid")
        self.errors = errors


class DuplicateError(UserServiceError):
    code = "DUPLICATE"


class NotFoundError(UserServiceError):
    code = "NOT_FOUND"
