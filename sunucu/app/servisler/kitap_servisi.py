"""Katalog ve nüsha işlemleri."""

from fastapi import HTTPException
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.modeller import Kitap, Nusha, Rezervasyon
from app.semalar import KitapGirdi, NushaGirdi, NushaGuncelleGirdi
from app.servisler.sira import sirayi_esitle
from app.veritabani import tr_kucuk, yazma_islemi_baslat


class KitapServisi:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listele(
        self, kategori: str | None, q: str | None, sayfa: int, boyut: int
    ) -> tuple[list[Kitap], int]:
        kosullar = []
        if kategori:
            kosullar.append(Kitap.kategori == kategori)
        if q:
            aranan = tr_kucuk(q)
            # autoescape: kullanıcının yazdığı % ve _ joker değil, düz karakter sayılır.
            kosullar.append(
                or_(
                    func.tr_kucuk(Kitap.baslik).contains(aranan, autoescape=True),
                    func.tr_kucuk(Kitap.yazar).contains(aranan, autoescape=True),
                )
            )
        toplam = self.db.scalar(select(func.count()).select_from(Kitap).where(*kosullar))
        stmt = (
            select(Kitap)
            .where(*kosullar)
            .options(selectinload(Kitap.nushalar))
            .order_by(Kitap.baslik.collate("turkce"), Kitap.id)
            .limit(boyut)
            .offset((sayfa - 1) * boyut)
        )
        return list(self.db.scalars(stmt)), toplam

    def kategoriler(self) -> list[str]:
        stmt = select(Kitap.kategori).distinct().order_by(Kitap.kategori.collate("turkce"))
        return list(self.db.scalars(stmt))

    def getir(self, kitap_id: int) -> Kitap:
        kitap = self.db.get(Kitap, kitap_id)
        if kitap is None:
            raise HTTPException(status_code=404, detail="Kitap bulunamadı")
        return kitap

    def ekle(self, veri: KitapGirdi) -> Kitap:
        kitap = Kitap(**veri.model_dump())
        self.db.add(kitap)
        self._kaydet("Bu ISBN ile kayıtlı bir kitap var")
        return kitap

    def guncelle(self, kitap_id: int, veri: KitapGirdi) -> Kitap:
        kitap = self.getir(kitap_id)
        for alan, deger in veri.model_dump().items():
            setattr(kitap, alan, deger)
        self._kaydet("Bu ISBN ile kayıtlı bir kitap var")
        return kitap

    def sil(self, kitap_id: int) -> None:
        yazma_islemi_baslat(self.db)
        kitap = self.getir(kitap_id)
        if any(nusha.durum == "oduncte" for nusha in kitap.nushalar):
            raise HTTPException(status_code=409, detail="Ödünçte nüshası olan kitap silinemez")
        self.db.delete(kitap)
        self.db.commit()

    # --- Nüshalar ---

    def nusha_getir(self, nusha_id: int) -> Nusha:
        nusha = self.db.get(Nusha, nusha_id)
        if nusha is None:
            raise HTTPException(status_code=404, detail="Nüsha bulunamadı")
        return nusha

    def barkodla_getir(self, barkod: str) -> Nusha:
        nusha = self.db.scalar(select(Nusha).where(Nusha.barkod == barkod))
        if nusha is None:
            raise HTTPException(status_code=404, detail="Bu barkodla nüsha yok")
        return nusha

    def nusha_ekle(self, kitap_id: int, veri: NushaGirdi) -> tuple[Nusha, list[Rezervasyon]]:
        yazma_islemi_baslat(self.db)
        self.getir(kitap_id)
        nusha = Nusha(kitap_id=kitap_id, barkod=veri.barkod)
        self.db.add(nusha)
        hazirlar = self._esitle_ve_kaydet(kitap_id)
        return nusha, hazirlar

    def nusha_guncelle(
        self, nusha_id: int, veri: NushaGuncelleGirdi
    ) -> tuple[Nusha, list[Rezervasyon]]:
        yazma_islemi_baslat(self.db)
        nusha = self.nusha_getir(nusha_id)
        if nusha.durum == "oduncte":
            raise HTTPException(status_code=409, detail="Ödünçteki nüsha değiştirilemez")
        nusha.barkod = veri.barkod
        nusha.durum = veri.durum
        hazirlar = self._esitle_ve_kaydet(nusha.kitap_id)
        return nusha, hazirlar

    def nusha_sil(self, nusha_id: int) -> None:
        yazma_islemi_baslat(self.db)
        nusha = self.nusha_getir(nusha_id)
        if nusha.durum == "oduncte":
            raise HTTPException(status_code=409, detail="Ödünçteki nüsha silinemez")
        kitap_id = nusha.kitap_id
        self.db.delete(nusha)
        sirayi_esitle(self.db, kitap_id)
        self.db.commit()

    def _esitle_ve_kaydet(self, kitap_id: int) -> list[Rezervasyon]:
        try:
            hazirlar = sirayi_esitle(self.db, kitap_id)  # flush burada yapılır
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Bu barkod zaten kullanılıyor") from None
        return hazirlar

    def _kaydet(self, cakisma_mesaji: str) -> None:
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise HTTPException(status_code=409, detail=cakisma_mesaji) from None
