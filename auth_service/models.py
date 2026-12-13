from pydantic import BaseModel, field_validator


class Token(BaseModel):
    token: str

    @field_validator("token")
    @classmethod
    def tidak_kosong(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Token tidak boleh kosong")
        return value
