"""Kayıt, giriş ve oturum bilgisi."""

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ara_katman import giris_sinirlayici
from app.ayarlar import ayarlari_getir
from app.guvenlik import SAHTE_OZET, mevcut_kullanici, sifre_dogrula, sifre_ozetle, token_uret
from app.modeller import Kullanici
from app.semalar import KayitGirdi, KullaniciCikti, TokenCikti
from app.veritabani import get_db

router = APIRouter(prefix="/auth", tags=["kimlik"])


@router.post("/kayit", response_model=KullaniciCikti, status_code=201)
def kayit(veri: KayitGirdi, db: Session = Depends(get_db)):
    # Rol istemciden alınmaz: kayıt olan herkes üyedir.
    kullanici = Kullanici(
        kullanici_adi=veri.kullanici_adi, sifre_ozeti=sifre_ozetle(veri.sifre), rol="uye"
    )
    db.add(kullanici)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Bu kullanıcı adı alınmış") from None
    return kullanici


@router.post("/token", response_model=TokenCikti)
def giris(
    request: Request,
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    ayarlar = ayarlari_getir()
    ip = request.client.host if request.client else "bilinmiyor"
    bekle = giris_sinirlayici.bekleme_suresi(
        ip, ayarlar.giris_deneme_siniri, ayarlar.giris_deneme_penceresi_saniye
    )
    if bekle:
        raise HTTPException(
            status_code=429,
            detail=f"Çok fazla hatalı deneme. {bekle} saniye sonra tekrar deneyin.",
            headers={"Retry-After": str(bekle)},
        )

    kullanici = db.scalar(select(Kullanici).where(Kullanici.kullanici_adi == form.username))
    ozet = kullanici.sifre_ozeti if kullanici else SAHTE_OZET
    if not sifre_dogrula(form.password, ozet) or kullanici is None:
        giris_sinirlayici.basarisiz_kaydet(ip)
        raise HTTPException(
            status_code=401,
            detail="Kullanıcı adı ya da şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenCikti(access_token=token_uret(kullanici.id))


@router.get("/ben", response_model=KullaniciCikti)
def ben(kullanici: Kullanici = Depends(mevcut_kullanici)):
    return kullanici
