class UserError(Exception):
    code = "USER_ERROR"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(UserError):
    code = "VALIDATION_ERROR"

    def __init__(self, errors: dict):
        super().__init__("Data tidak valid")
        self.errors = errors


class DuplicateError(UserError):
    code = "DUPLICATE"


class UserNotFoundError(UserError):
    code = "USER_NOT_FOUND"
