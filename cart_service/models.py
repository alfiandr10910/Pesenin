from pydantic import BaseModel, Field, field_validator


# Model item keranjang belanja
class KeranjangItem(BaseModel):
    menu_id: int = Field(gt=0)
    nama_menu: str = ""
    harga: int = 0
    qty: int = Field(gt=0)


# Model keranjang belanja milik mahasiswa
class Keranjang(BaseModel):
    id_keranjang: str = Field(default_factory=lambda: f"cart-{__import__('uuid').uuid4().hex[:8]}")
    nim: str = Field(min_length=1)
    items: list[KeranjangItem] = Field(min_length=1)
    total_harga: int = 0

    @field_validator("nim", mode="before")
    @classmethod
    def strip_nim(cls, v):
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("nim tidak boleh kosong")
        return v