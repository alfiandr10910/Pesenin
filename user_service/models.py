import re
import uuid
from enum import Enum

from pydantic import (BaseModel, ConfigDict,
                      ValidationError as PydanticValidationError,
                      field_validator)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^(\+62|62|0)8\d{7,12}$")
NIM_RE = re.compile(r"^\d{7}$")


class Role(str, Enum):
    MAHASISWA = "mahasiswa"
    TENANT = "tenant"


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    role: Role
    email: str
    profile: dict[str, str]

    # Buat ID user acak
    @staticmethod
    def new_id() -> str:
        return uuid.uuid4().hex

    # Ubah user menjadi dict untuk luar service
    def to_public(self) -> dict:
        return self.model_dump(mode="json")

    # Buat user dari data tersimpan
    @classmethod
    def from_record(cls, data: dict) -> "User":
        return cls.model_validate(data)


class _UserInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: str

    # Validasi format email
    @field_validator("email")
    @classmethod
    def validasi_email(cls, value: str) -> str:
        if not value:
            raise ValueError("Email wajib diisi")
        if not EMAIL_RE.match(value):
            raise ValueError("Format email tidak valid")
        return value.lower()


class MahasiswaInput(_UserInput):
    nim: str
    nama_lengkap: str
    nomor_telepon: str

    # Validasi NIM tujuh digit
    @field_validator("nim")
    @classmethod
    def validasi_nim(cls, value: str) -> str:
        if not value:
            raise ValueError("NIM wajib diisi")
        if not NIM_RE.match(value):
            raise ValueError("NIM harus 7 digit angka")
        return value

    # Pastikan nama lengkap terisi
    @field_validator("nama_lengkap")
    @classmethod
    def validasi_nama(cls, value: str) -> str:
        if not value:
            raise ValueError("Nama lengkap wajib diisi")
        return value

    # Validasi nomor telepon
    @field_validator("nomor_telepon")
    @classmethod
    def validasi_telepon(cls, value: str) -> str:
        if not value:
            raise ValueError("Nomor telepon wajib diisi")
        if not PHONE_RE.match(value):
            raise ValueError("Nomor telepon tidak valid (contoh: 081234567890)")
        return value


class TenantInput(_UserInput):
    nama_toko: str
    nama_pemilik: str
    nomor_kontak: str
    deskripsi_toko: str

    # Pastikan nama toko terisi
    @field_validator("nama_toko")
    @classmethod
    def validasi_nama_toko(cls, value: str) -> str:
        if not value:
            raise ValueError("Nama toko/kantin wajib diisi")
        return value

    # Pastikan nama pemilik terisi
    @field_validator("nama_pemilik")
    @classmethod
    def validasi_nama_pemilik(cls, value: str) -> str:
        if not value:
            raise ValueError("Nama pemilik wajib diisi")
        return value

    # Validasi nomor kontak
    @field_validator("nomor_kontak")
    @classmethod
    def validasi_kontak(cls, value: str) -> str:
        if not value:
            raise ValueError("Nomor kontak wajib diisi")
        if not PHONE_RE.match(value):
            raise ValueError("Nomor kontak tidak valid (contoh: 081234567890)")
        return value

    # Pastikan deskripsi toko terisi
    @field_validator("deskripsi_toko")
    @classmethod
    def validasi_deskripsi(cls, value: str) -> str:
        if not value:
            raise ValueError("Deskripsi toko wajib diisi")
        return value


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
    """Ubah error Pydantic menjadi pesan yang ramah untuk CLI."""
    labels = LABELS[role]
    errors: dict[str, str] = {}
    for error in exc.errors():
        field = str(error["loc"][-1]) if error["loc"] else "data"
        label = labels.get(field, field)
        message = error["msg"]
        if error["type"] == "missing":
            message = f"{label} wajib diisi"
        elif error["type"] == "string_too_short":
            message = f"{label} wajib diisi"
        elif message.startswith("Value error, "):
            message = message.removeprefix("Value error, ")
        errors[field] = message
    return errors
