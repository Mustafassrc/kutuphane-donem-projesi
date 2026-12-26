"""Katalog (herkese açık okuma) ve katalog yönetimi (kütüphaneci)."""

from fastapi import APIRouter, BackgroundTasks, Depends, Query, Response
from sqlalchemy.orm import Session

from app.guvenlik import kutuphaneci_gerekli
from app.rotalar.ortak import hazir_bildirimi_planla
from app.semalar import (
    KitapCikti,
    KitapDetayCikti,
    KitapGirdi,
    KitapOzetCikti,
    NushaAramaCikti,
    NushaCikti,
    NushaGirdi,
    NushaGuncelleGirdi,
)
from app.servisler.kitap_servisi import KitapServisi
from app.veritabani import get_db

router = APIRouter(tags=["katalog"])
YALNIZ_KUTUPHANECI = [Depends(kutuphaneci_gerekli)]


def servis(db: Session = Depends(get_db)) -> KitapServisi:
    return KitapServisi(db)


@router.get("/kitaplar", response_model=list[KitapOzetCikti])
def kitaplari_listele(
    response: Response,
    kategori: str | None = Query(default=None, max_length=50),
    q: str | None = Query(default=None, max_length=100),
    sayfa: int = Query(default=1, ge=1, le=100_000),
    boyut: int = Query(default=12, ge=1, le=50),
    kitaplar: KitapServisi = Depends(servis),
):
    liste, toplam = kitaplar.listele(kategori, q, sayfa, boyut)
    response.headers["X-Toplam-Kayit"] = str(toplam)
    return liste


# Sabit yollu rota /kitaplar/{kitap_id}'den ÖNCE tanımlanmalı.
@router.get("/kitaplar/kategoriler", response_model=list[str])
def kategorileri_listele(kitaplar: KitapServisi = Depends(servis)):
    return kitaplar.kategoriler()


@router.get("/kitaplar/{kitap_id}", response_model=KitapDetayCikti)
def kitap_getir(kitap_id: int, kitaplar: KitapServisi = Depends(servis)):
    return kitaplar.getir(kitap_id)


@router.post(
    "/kitaplar", response_model=KitapCikti, status_code=201, dependencies=YALNIZ_KUTUPHANECI
)
def kitap_ekle(veri: KitapGirdi, kitaplar: KitapServisi = Depends(servis)):
    return kitaplar.ekle(veri)


@router.put("/kitaplar/{kitap_id}", response_model=KitapCikti, dependencies=YALNIZ_KUTUPHANECI)
def kitap_guncelle(kitap_id: int, veri: KitapGirdi, kitaplar: KitapServisi = Depends(servis)):
    return kitaplar.guncelle(kitap_id, veri)


@router.delete("/kitaplar/{kitap_id}", status_code=204, dependencies=YALNIZ_KUTUPHANECI)
def kitap_sil(kitap_id: int, kitaplar: KitapServisi = Depends(servis)):
    kitaplar.sil(kitap_id)


@router.post(
    "/kitaplar/{kitap_id}/nushalar",
    response_model=NushaCikti,
    status_code=201,
    dependencies=YALNIZ_KUTUPHANECI,
)
def nusha_ekle(
    kitap_id: int,
    veri: NushaGirdi,
    arka_plan: BackgroundTasks,
    kitaplar: KitapServisi = Depends(servis),
):
    nusha, hazirlar = kitaplar.nusha_ekle(kitap_id, veri)
    hazir_bildirimi_planla(arka_plan, hazirlar)
    return nusha


@router.get(
    "/nushalar/barkod/{barkod}",
    response_model=NushaAramaCikti,
    dependencies=YALNIZ_KUTUPHANECI,
)
def nusha_barkodla(barkod: str, kitaplar: KitapServisi = Depends(servis)):
    nusha = kitaplar.barkodla_getir(barkod)
    return NushaAramaCikti(
        **NushaCikti.model_validate(nusha).model_dump(), kitap_baslik=nusha.kitap.baslik
    )


@router.put("/nushalar/{nusha_id}", response_model=NushaCikti, dependencies=YALNIZ_KUTUPHANECI)
def nusha_guncelle(
    nusha_id: int,
    veri: NushaGuncelleGirdi,
    arka_plan: BackgroundTasks,
    kitaplar: KitapServisi = Depends(servis),
):
    nusha, hazirlar = kitaplar.nusha_guncelle(nusha_id, veri)
    hazir_bildirimi_planla(arka_plan, hazirlar)
    return nusha


@router.delete("/nushalar/{nusha_id}", status_code=204, dependencies=YALNIZ_KUTUPHANECI)
def nusha_sil(nusha_id: int, kitaplar: KitapServisi = Depends(servis)):
    kitaplar.nusha_sil(nusha_id)
