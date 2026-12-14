import re
import uuid
from enum import Enum

from pydantic import (BaseModel, ConfigDict, EmailStr, Field,
                      ValidationError as PydanticValidationError,
                      field_validator)

PHONE_RE = re.compile(r"^(\+62|62|0)8\d{7,12}$")


class Role(str, Enum):
    MAHASISWA = "mahasiswa"
    TENANT = "tenant"


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    role: Role
    email: EmailStr
    password_hash: str = ""
    profile: dict[str, str]

    # Buat ID user acak
    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    # Ubah user menjadi dict untuk luar service
    def to_public(self) -> dict:
        data = self.model_dump(mode="json")
        data.pop("password_hash", None)
        return data

    # Buat user dari data tersimpan
    @classmethod
    def from_record(cls, data: dict) -> "User":
        return cls.model_validate(data)


class _UserInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr

    # Samakan email ke huruf kecil
    @field_validator("email")
    @classmethod
    def rapikan_email(cls, value: str) -> str:
        return value.lower()


class MahasiswaInput(_UserInput):
    nim: str = Field(pattern=r"^\d{7}$")
    nama_lengkap: str = Field(min_length=1)
    nomor_telepon: str = Field(min_length=1, pattern=PHONE_RE.pattern)


class TenantInput(_UserInput):
    nama_toko: str = Field(min_length=1)
    nama_pemilik: str = Field(min_length=1)
    nomor_kontak: str = Field(min_length=1, pattern=PHONE_RE.pattern)
    deskripsi_toko: str = Field(min_length=1)


ROLE_FIELDS: dict[Role, tuple[str, ...]] = {
    Role.MAHASISWA: ("nim", "nama_lengkap", "nomor_telepon"),
    Role.TENANT: ("nama_toko", "nama_pemilik", "nomor_kontak", "deskripsi_toko"),
}

ROLE_INPUT: dict[Role, type[_UserInput]] = {
    Role.MAHASISWA: MahasiswaInput,
    Role.TENANT: TenantInput,
}

LABELS: dict[Role, dict[str, str]] = {
    Role.MAHASISWA: {
        "nim": "NIM",
        "nama_lengkap": "Nama lengkap",
        "nomor_telepon": "Nomor telepon",
        "email": "Email",
    },
    Role.TENANT: {
        "nama_toko": "Nama toko/kantin",
        "nama_pemilik": "Nama pemilik",
        "nomor_kontak": "Nomor kontak",
        "deskripsi_toko": "Deskripsi toko",
        "email": "Email",
    },
}


# Ubah error Pydantic menjadi pesan ramah
def format_errors(exc: PydanticValidationError, role: Role) -> dict[str, str]:
    labels = LABELS[role]
    errors: dict[str, str] = {}
    for error in exc.errors():
        field = str(error["loc"][-1]) if error["loc"] else "data"
        label = labels.get(field, field)
        if error["type"] in ("missing", "string_too_short"):
            errors[field] = f"{label} wajib diisi"
        elif error["type"] == "string_pattern_mismatch":
            errors[field] = f"Format {label} tidak valid"
        elif error["type"] == "value_error" and field == "email":
            errors[field] = "Format email tidak valid"
        else:
            errors[field] = error["msg"]
    return errors
