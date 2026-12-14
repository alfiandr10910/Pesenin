from uuid import uuid4

from pydantic import BaseModel, Field, field_validator, model_validator


# Model item keranjang belanja (join KERANJANG : MENU)
class KeranjangItem(BaseModel):
    menu_id: int = Field(gt=0)
    nama_menu: str = ""
    harga: int = 0
    qty: int = Field(gt=0)


# Model keranjang belanja milik mahasiswa (1:1 sesuai ERD)
class Keranjang(BaseModel):
    id_keranjang: str = Field(default_factory=lambda: f"cart-{uuid4().hex[:8]}")
    nim: str = Field(min_length=1)
    items: list[KeranjangItem] = Field(default_factory=list)
    # jumlah_item = total qty seluruh item, diturunkan dari items
    jumlah_item: int = 0
    total_harga: int = 0

    # Rapikan NIM dan tolak nilai kosong
    @field_validator("nim", mode="before")
    @classmethod
    def strip_nim(cls, v):
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("nim tidak boleh kosong")
        return v

    # Hitung ulang jumlah_item dan total_harga dari items
    @model_validator(mode="after")
    def hitung_total(self):
        self.jumlah_item = sum(i.qty for i in self.items)
        self.total_harga = sum(i.harga * i.qty for i in self.items)
        return self
