from pydantic import BaseModel, Field, field_validator


# Model ulasan restoran yang diajukan oleh mahasiswa
class Ulasan(BaseModel):
    id_ulasan: str = Field(default_factory=lambda: f"ulasan-{__import__('uuid').uuid4().hex[:8]}")
    id_tenant: str = Field(min_length=1)
    nim: str = Field(min_length=1)
    komentar: str = Field(min_length=1)

    @field_validator("nim", "id_tenant", mode="before")
    @classmethod
    def strip_text(cls, v):
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("tidak boleh kosong")
        return v