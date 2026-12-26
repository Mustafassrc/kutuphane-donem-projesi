"""Uygulama girişi: uvicorn app.main:app --reload"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.ara_katman import guvenlik_basliklari_ekle
from app.rotalar import auth, kitaplar, oduncler, rezervasyonlar, ws
from app.veritabani import Base, motor


@asynccontextmanager
async def yasam_dongusu(_app: FastAPI):
    Base.metadata.create_all(motor)
    yield


app = FastAPI(title="Kampüs Kütüphanesi", lifespan=yasam_dongusu)
app.middleware("http")(guvenlik_basliklari_ekle)

for modul in (auth, kitaplar, oduncler, rezervasyonlar, ws):
    app.include_router(modul.router)
