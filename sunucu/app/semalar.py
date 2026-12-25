"""Pydantic girdi/çıktı modelleri. JSON alanları camelCase'dir."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator
from pydantic.alias_generators import to_camel

Rol = Literal["uye", "kutuphaneci"]
NushaDurumu = Literal["rafta", "oduncte", "kayip"]
OduncDurumu = Literal["aktif", "iade_edildi"]
RezervasyonDurumu = Literal["bekliyor", "hazir", "iptal", "tamamlandi"]


class TabanModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


# --- Kullanıcı ---


class KayitGirdi(TabanModel):
    # Şifredeki baş/son boşluklar kırpılmasın.
    model_config = ConfigDict(str_strip_whitespace=False)

    kullanici_adi: str = Field(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_.]+$")
    sifre: str = Field(min_length=8, max_length=72)

    @field_validator("sifre")
    @classmethod
    def bcrypt_siniri(cls, sifre: str) -> str:
        # bcrypt en çok 72 BAYT kabul eder; Türkçe harfler 2 bayttır.
        if len(sifre.encode()) > 72:
            raise ValueError("Şifre çok uzun")
        return sifre


class KullaniciCikti(TabanModel):
    id: int
    kullanici_adi: str
    rol: Rol


class TokenCikti(BaseModel):
    # OAuth2 standardı bu iki alan adını snake_case ister.
    access_token: str
    token_type: str = "bearer"


# --- Kitap ve nüsha ---


class KitapGirdi(TabanModel):
    baslik: str = Field(min_length=1, max_length=200)
    yazar: str = Field(min_length=1, max_length=120)
    isbn: str = Field(min_length=10, max_length=17, pattern=r"^[0-9\-]+[0-9Xx]$")
    yayin_yili: int = Field(ge=1450, le=2100)
    kategori: str = Field(min_length=1, max_length=50)

    @field_validator("isbn")
    @classmethod
    def isbn_sadelestir(cls, isbn: str) -> str:
        # "978-000-..." ile "978000..." aynı kitaptır.
        return isbn.replace("-", "").upper()


class KitapCikti(TabanModel):
    id: int
    baslik: str
    yazar: str
    isbn: str
    yayin_yili: int
    kategori: str


class KitapOzetCikti(KitapCikti):
    nusha_sayisi: int
    rafta_sayisi: int


class NushaGirdi(TabanModel):
    barkod: str = Field(min_length=3, max_length=30)


class NushaGuncelleGirdi(NushaGirdi):
    # "oduncte" elle verilemez; yalnız ödünç işlemiyle oluşur.
    durum: Literal["rafta", "kayip"]


class NushaCikti(TabanModel):
    id: int
    kitap_id: int
    barkod: str
    durum: NushaDurumu


class NushaAramaCikti(NushaCikti):
    kitap_baslik: str


class KitapDetayCikti(KitapOzetCikti):
    nushalar: list[NushaCikti]


# --- Ödünç ---


class OduncGirdi(TabanModel):
    nusha_id: int = Field(gt=0)
    kullanici_id: int = Field(gt=0)


class OduncCikti(TabanModel):
    id: int
    nusha_id: int
    kullanici_id: int
    alis_tarihi: str
    son_iade_tarihi: str
    iade_tarihi: str | None
    durum: OduncDurumu
    uzatildi: bool
    kitap_id: int
    kitap_baslik: str
    barkod: str
    kullanici_adi: str

    @computed_field
    @property
    def gecikmis(self) -> bool:
        return self.durum == "aktif" and self.son_iade_tarihi < datetime.now().isoformat(
            timespec="seconds"
        )


# --- Rezervasyon ---


class RezervasyonGirdi(TabanModel):
    kitap_id: int = Field(gt=0)


class RezervasyonCikti(TabanModel):
    id: int
    kitap_id: int
    kullanici_id: int
    olusturma_zamani: str
    durum: RezervasyonDurumu
    kitap_baslik: str
