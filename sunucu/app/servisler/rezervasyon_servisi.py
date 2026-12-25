"""Rezervasyon ekleme, iptal ve listeleme."""

from datetime import datetime

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.modeller import Kitap, Nusha, Odunc, Rezervasyon
from app.servisler.sira import rafta_nusha_sayisi, sirayi_esitle
from app.veritabani import yazma_islemi_baslat


class RezervasyonServisi:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ekle(self, kitap_id: int, kullanici_id: int) -> Rezervasyon:
        yazma_islemi_baslat(self.db)
        kitap = self.db.get(Kitap, kitap_id)
        if kitap is None:
            raise HTTPException(status_code=404, detail="Kitap bulunamadı")
        if rafta_nusha_sayisi(self.db, kitap_id) > 0:
            raise HTTPException(status_code=409, detail="Rafta nüsha var, rezervasyona gerek yok")
        if not any(nusha.durum == "oduncte" for nusha in kitap.nushalar):
            raise HTTPException(status_code=409, detail="Bu kitabın ödünçte nüshası yok")

        mevcut = self.db.scalar(
            select(Rezervasyon.id)
            .where(
                Rezervasyon.kitap_id == kitap_id,
                Rezervasyon.kullanici_id == kullanici_id,
                Rezervasyon.durum.in_(("bekliyor", "hazir")),
            )
            .limit(1)
        )
        if mevcut is not None:
            raise HTTPException(status_code=409, detail="Zaten sıradasınız")

        elinde = self.db.scalar(
            select(Odunc.id)
            .join(Nusha)
            .where(
                Nusha.kitap_id == kitap_id,
                Odunc.kullanici_id == kullanici_id,
                Odunc.durum == "aktif",
            )
            .limit(1)
        )
        if elinde is not None:
            raise HTTPException(status_code=409, detail="Bu kitap zaten sizde")

        rezervasyon = Rezervasyon(
            kitap_id=kitap_id,
            kullanici_id=kullanici_id,
            olusturma_zamani=datetime.now().isoformat(),
        )
        self.db.add(rezervasyon)
        self.db.commit()
        return rezervasyon

    def iptal(self, rezervasyon_id: int, kullanici_id: int) -> list[Rezervasyon]:
        yazma_islemi_baslat(self.db)
        rezervasyon = self.db.get(Rezervasyon, rezervasyon_id)
        if rezervasyon is None:
            raise HTTPException(status_code=404, detail="Rezervasyon bulunamadı")
        if rezervasyon.kullanici_id != kullanici_id:
            raise HTTPException(status_code=403, detail="Bu rezervasyon size ait değil")
        if rezervasyon.durum not in ("bekliyor", "hazir"):
            raise HTTPException(status_code=409, detail="Bu rezervasyon artık iptal edilemez")
        rezervasyon.durum = "iptal"
        # "hazir" olan iptal edildiyse sıra bir sonrakine geçer.
        hazirlar = sirayi_esitle(self.db, rezervasyon.kitap_id)
        self.db.commit()
        return hazirlar

    def benim(self, kullanici_id: int) -> list[Rezervasyon]:
        stmt = (
            select(Rezervasyon)
            .options(joinedload(Rezervasyon.kitap))
            .where(Rezervasyon.kullanici_id == kullanici_id)
            .order_by(Rezervasyon.id.desc())
        )
        return list(self.db.scalars(stmt))
