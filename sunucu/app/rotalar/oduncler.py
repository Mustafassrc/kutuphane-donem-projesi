"""Ödünç işlemleri."""

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response
from sqlalchemy.orm import Session

from app.guvenlik import kutuphaneci_gerekli, mevcut_kullanici, uye_gerekli
from app.modeller import Kullanici
from app.rotalar.ortak import hazir_bildirimi_planla
from app.semalar import OduncCikti, OduncGirdi
from app.servisler.odunc_servisi import OduncServisi
from app.veritabani import get_db

router = APIRouter(prefix="/oduncler", tags=["ödünç"])


def servis(db: Session = Depends(get_db)) -> OduncServisi:
    return OduncServisi(db)


@router.post(
    "", response_model=OduncCikti, status_code=201, dependencies=[Depends(kutuphaneci_gerekli)]
)
def odunc_ver(veri: OduncGirdi, oduncler: OduncServisi = Depends(servis)):
    return oduncler.odunc_ver(veri)


@router.get("", response_model=list[OduncCikti], dependencies=[Depends(kutuphaneci_gerekli)])
def oduncleri_listele(
    response: Response,
    gecikmis: bool = False,
    barkod: str | None = Query(default=None, max_length=30),
    sayfa: int = Query(default=1, ge=1, le=100_000),
    boyut: int = Query(default=20, ge=1, le=100),
    oduncler: OduncServisi = Depends(servis),
):
    liste, toplam = oduncler.listele(gecikmis, barkod, sayfa, boyut)
    response.headers["X-Toplam-Kayit"] = str(toplam)
    return liste


@router.get("/benim", response_model=list[OduncCikti])
def benim_oduncler(
    kullanici: Kullanici = Depends(uye_gerekli), oduncler: OduncServisi = Depends(servis)
):
    return oduncler.benim(kullanici.id)


@router.post(
    "/{odunc_id}/iade",
    response_model=OduncCikti,
    dependencies=[Depends(kutuphaneci_gerekli)],
)
def iade_al(
    odunc_id: int, arka_plan: BackgroundTasks, oduncler: OduncServisi = Depends(servis)
):
    odunc, hazirlar = oduncler.iade_al(odunc_id)
    hazir_bildirimi_planla(arka_plan, hazirlar)
    return odunc


@router.post("/{odunc_id}/uzat", response_model=OduncCikti)
def sure_uzat(
    odunc_id: int,
    kullanici: Kullanici = Depends(mevcut_kullanici),
    oduncler: OduncServisi = Depends(servis),
):
    return oduncler.uzat(odunc_id, kullanici)
