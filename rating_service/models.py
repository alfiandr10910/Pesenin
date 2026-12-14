from pydantic import BaseModel, Field, field_validator


# Model rating untuk mencatat skor 1-5 dari mahasiswa pada makanan tertentu
class Rating(BaseModel):
    id_rating: str = Field(default_factory=lambda: f"rating-{__import__('uuid').uuid4().hex[:8]}")
    id_pesanan: str = Field(min_length=1)
    nim: str = Field(min_length=1)
    skor_rating: int = Field(ge=1, le=5)
    id_menu: int = Field(gt=0)

    @field_validator("nim", mode="before")
    @classmethod
    def strip_nim(cls, v):
        if isinstance(v, str):
            v = v.strip()
        if not v:
            raise ValueError("nim tidak boleh kosong")
        return v