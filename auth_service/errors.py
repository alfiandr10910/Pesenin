class AuthError(Exception):
    code = "AUTH_ERROR"          # nanti: 400
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class DuplicateError(AuthError):
    code = "DUPLICATE"


class InvalidCredentialsError(AuthError):
    code = "INVALID_CREDENTIALS"

class TokenError(AuthError):
    code = "INVALID_TOKEN"


class ForbiddenError(AuthError):
    code = "FORBIDDEN"
