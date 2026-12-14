class UserError(Exception):
    # Simpan pesan error
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ValidationError(UserError):
    # Simpan daftar error per field
    def __init__(self, errors: dict):
        super().__init__("Data tidak valid")
        self.errors = errors


class DuplicateError(UserError):
    pass


class UserNotFoundError(UserError):
    pass
