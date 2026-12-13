from pydantic import BaseModel, Field, field_validator


class Order(BaseModel):
    # Sesuai ERD + kebutuhan: id/nomor antrian (A-01..A-99, B-01..), FK tenant & mahasiswa, menu.
    id_pesanan: str = Field(pattern=r"^[A-Z]-\d{2}$")
    nomor_pesanan: str = Field(pattern=r"^[A-Z]-\d{2}$")
    id_tenant: str = Field(min_length=1)
    nim: str = Field(min_length=1)
    menu_id: int = Field(gt=0)
    status_pesanan: str = "Dibuat"
    total_harga: int = 0
    qty: int = Field(gt=0)

    # Rapikan teks dan tolak nilai kosong
    @field_validator("id_tenant", "nim", mode="before")
    @classmethod
    def strip_text(cls, v):
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("tidak boleh kosong")
        return v
