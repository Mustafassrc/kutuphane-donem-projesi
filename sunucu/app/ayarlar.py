"""Ortam değişkenlerinden okunan ayarlar."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Ayarlar(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Varsayılanı yok: anahtar verilmezse uygulama açılmaz.
    secret_key: str = Field(min_length=32)
    veritabani_url: str = "sqlite:///./kutuphane.db"
    token_dakika: int = 120
    giris_deneme_siniri: int = 5
    giris_deneme_penceresi_saniye: int = 60


@lru_cache
def ayarlari_getir() -> Ayarlar:
    return Ayarlar()
