"""Üyenin rezervasyon işlemleri."""

from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.guvenlik import uye_gerekli
from app.modeller import Kullanici
from app.rotalar.ortak import hazir_bildirimi_planla
from app.semalar import RezervasyonCikti, RezervasyonGirdi
from app.servisler.rezervasyon_servisi import RezervasyonServisi
from app.veritabani import get_db

router = APIRouter(prefix="/rezervasyonlar", tags=["rezervasyon"])


def servis(db: Session = Depends(get_db)) -> RezervasyonServisi:
    return RezervasyonServisi(db)


@router.post("", response_model=RezervasyonCikti, status_code=201)
def rezervasyon_ekle(
    veri: RezervasyonGirdi,
    kullanici: Kullanici = Depends(uye_gerekli),
    rezervasyonlar: RezervasyonServisi = Depends(servis),
):
    return rezervasyonlar.ekle(veri.kitap_id, kullanici.id)


@router.get("/benim", response_model=list[RezervasyonCikti])
def benim_rezervasyonlar(
    kullanici: Kullanici = Depends(uye_gerekli),
    rezervasyonlar: RezervasyonServisi = Depends(servis),
):
    return rezervasyonlar.benim(kullanici.id)


@router.delete("/{rez_id}", status_code=204)
def rezervasyon_iptal(
    rez_id: int,
    arka_plan: BackgroundTasks,
    kullanici: Kullanici = Depends(uye_gerekli),
    rezervasyonlar: RezervasyonServisi = Depends(servis),
):
    hazirlar = rezervasyonlar.iptal(rez_id, kullanici.id)
    hazir_bildirimi_planla(arka_plan, hazirlar)
