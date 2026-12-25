"""Şifre özetleme, JWT ve rol bağımlılıkları."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.ayarlar import ayarlari_getir
from app.modeller import Kullanici
from app.veritabani import get_db

ALGORITMA = "HS256"
oauth2_semasi = OAuth2PasswordBearer(tokenUrl="auth/token")

# Kullanıcı bulunamadığında da bcrypt çalıştırılır; böylece cevap süresinden
# hangi kullanıcı adlarının kayıtlı olduğu anlaşılamaz.
SAHTE_OZET = bcrypt.hashpw(b"sahte-sifre", bcrypt.gensalt()).decode()


def sifre_ozetle(sifre: str) -> str:
    return bcrypt.hashpw(sifre.encode(), bcrypt.gensalt()).decode()


def sifre_dogrula(sifre: str, ozet: str) -> bool:
    try:
        return bcrypt.checkpw(sifre.encode(), ozet.encode())
    except ValueError:  # 72 bayttan uzun şifre
        return False


def token_uret(kullanici_id: int) -> str:
    ayarlar = ayarlari_getir()
    bitis = datetime.now(timezone.utc) + timedelta(minutes=ayarlar.token_dakika)
    return jwt.encode(
        {"sub": str(kullanici_id), "exp": bitis}, ayarlar.secret_key, algorithm=ALGORITMA
    )


def token_coz(token: str) -> int | None:
    """Geçerli token'daki kullanıcı kimliğini, aksi halde None döndürür."""
    try:
        veri = jwt.decode(
            token,
            ayarlari_getir().secret_key,
            algorithms=[ALGORITMA],
            options={"require": ["sub", "exp"]},
        )
        return int(veri["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None


def mevcut_kullanici(
    token: str = Depends(oauth2_semasi), db: Session = Depends(get_db)
) -> Kullanici:
    kimlik = token_coz(token)
    kullanici = db.get(Kullanici, kimlik) if kimlik is not None else None
    if kullanici is None:
        raise HTTPException(
            status_code=401,
            detail="Oturum geçersiz ya da süresi dolmuş",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return kullanici


def kutuphaneci_gerekli(kullanici: Kullanici = Depends(mevcut_kullanici)) -> Kullanici:
    if kullanici.rol != "kutuphaneci":
        raise HTTPException(status_code=403, detail="Bu işlem için kütüphaneci olmalısınız")
    return kullanici


def uye_gerekli(kullanici: Kullanici = Depends(mevcut_kullanici)) -> Kullanici:
    if kullanici.rol != "uye":
        raise HTTPException(status_code=403, detail="Bu işlem yalnız üyeler içindir")
    return kullanici
