"""Ödünç verme, iade, süre uzatma."""

from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.modeller import Kullanici, Nusha, Odunc, Rezervasyon
from app.semalar import OduncGirdi
from app.servisler.sira import hazir_rezervasyonlar, rafta_nusha_sayisi, sirayi_esitle
from app.veritabani import yazma_islemi_baslat

ODUNC_GUN = 14
UZATMA_GUN = 7
AKTIF_ODUNC_SINIRI = 3


def simdi_metni(an: datetime) -> str:
    return an.isoformat(timespec="seconds")


class OduncServisi:
    def __init__(self, db: Session) -> None:
        self.db = db

    def aktif_odunc_sayisi(self, kullanici_id: int) -> int:
        stmt = select(func.count()).select_from(Odunc).where(
            Odunc.kullanici_id == kullanici_id, Odunc.durum == "aktif"
        )
        return self.db.scalar(stmt)

    def odunc_ver(self, veri: OduncGirdi) -> Odunc:
        """Tek transaction: denetimler, nüsha durumu, ödünç kaydı, rezervasyon."""
        yazma_islemi_baslat(self.db)
        nusha = self.db.get(Nusha, veri.nusha_id)
        if nusha is None:
            raise HTTPException(status_code=404, detail="Nüsha bulunamadı")
        uye = self.db.get(Kullanici, veri.kullanici_id)
        if uye is None or uye.rol != "uye":
            raise HTTPException(status_code=404, detail="Üye bulunamadı")
        if nusha.durum != "rafta":
            raise HTTPException(status_code=409, detail="Nüsha rafta değil")
        if self.aktif_odunc_sayisi(uye.id) >= AKTIF_ODUNC_SINIRI:
            raise HTTPException(status_code=409, detail="Ödünç limiti dolu")

        # Raftaki nüshalar sırası gelmiş üyelere ayrılmışsa başkasına verilmez.
        hazirlar = hazir_rezervasyonlar(self.db, nusha.kitap_id)
        sirasi_gelmis = any(r.kullanici_id == uye.id for r in hazirlar)
        if not sirasi_gelmis and len(hazirlar) >= rafta_nusha_sayisi(self.db, nusha.kitap_id):
            raise HTTPException(status_code=409, detail="Nüsha sıradaki üyeye ayrılmış")

        an = datetime.now()
        nusha.durum = "oduncte"
        odunc = Odunc(
            nusha_id=nusha.id,
            kullanici_id=uye.id,
            alis_tarihi=simdi_metni(an),
            son_iade_tarihi=simdi_metni(an + timedelta(days=ODUNC_GUN)),
        )
        self.db.add(odunc)
        self._rezervasyonu_tamamla(nusha.kitap_id, uye.id)
        try:
            sirayi_esitle(self.db, nusha.kitap_id)
            self.db.commit()
        except IntegrityError:  # kısmi UNIQUE indeks: veritabanı son savunma hattı
            self.db.rollback()
            raise HTTPException(status_code=409, detail="Nüsha zaten ödünçte") from None
        return odunc

    def iade_al(self, odunc_id: int) -> tuple[Odunc, list[Rezervasyon]]:
        yazma_islemi_baslat(self.db)
        odunc = self._getir(odunc_id)
        if odunc.durum != "aktif":
            raise HTTPException(status_code=409, detail="Bu ödünç zaten iade edilmiş")
        # Kayıt silinmez; geçmiş olarak saklanır.
        odunc.durum = "iade_edildi"
        odunc.iade_tarihi = simdi_metni(datetime.now())
        odunc.nusha.durum = "rafta"
        hazirlar = sirayi_esitle(self.db, odunc.kitap_id)
        self.db.commit()
        return odunc, hazirlar

    def uzat(self, odunc_id: int, kullanici: Kullanici) -> Odunc:
        yazma_islemi_baslat(self.db)
        odunc = self._getir(odunc_id)
        if kullanici.rol != "kutuphaneci" and odunc.kullanici_id != kullanici.id:
            raise HTTPException(status_code=403, detail="Bu ödünç size ait değil")
        if odunc.durum != "aktif":
            raise HTTPException(status_code=409, detail="İade edilmiş ödünç uzatılamaz")
        if odunc.uzatildi:
            raise HTTPException(status_code=409, detail="Süre yalnız bir kez uzatılabilir")
        if odunc.son_iade_tarihi < simdi_metni(datetime.now()):
            raise HTTPException(status_code=409, detail="Gecikmiş ödünç uzatılamaz")
        bekleyen = self.db.scalar(
            select(Rezervasyon.id)
            .where(
                Rezervasyon.kitap_id == odunc.kitap_id,
                Rezervasyon.durum.in_(("bekliyor", "hazir")),
            )
            .limit(1)
        )
        if bekleyen is not None:
            raise HTTPException(status_code=409, detail="Bu kitap için sırada bekleyen var")
        son = datetime.fromisoformat(odunc.son_iade_tarihi)
        odunc.son_iade_tarihi = simdi_metni(son + timedelta(days=UZATMA_GUN))
        odunc.uzatildi = True
        self.db.commit()
        return odunc

    def listele(
        self, gecikmis: bool, barkod: str | None, sayfa: int, boyut: int
    ) -> tuple[list[Odunc], int]:
        """Kütüphaneci listesi: tüm ödünçler; istenirse yalnız gecikmişler.

        barkod verilirse o nüshanın aktif ödüncü bulunur (iade formu için).
        """
        kosullar = []
        if gecikmis:
            kosullar += [
                Odunc.durum == "aktif",
                Odunc.son_iade_tarihi < simdi_metni(datetime.now()),
            ]
        if barkod:
            kosullar += [
                Odunc.durum == "aktif",
                Odunc.nusha.has(Nusha.barkod == barkod),
            ]
        toplam = self.db.scalar(select(func.count()).select_from(Odunc).where(*kosullar))
        stmt = (
            self._ayrintili_sorgu()
            .where(*kosullar)
            # "aktif" < "iade_edildi": aktifler önce, süresi en yakın olan en üstte.
            .order_by(Odunc.durum, Odunc.son_iade_tarihi, Odunc.id)
            .limit(boyut)
            .offset((sayfa - 1) * boyut)
        )
        return list(self.db.scalars(stmt)), toplam

    def benim(self, kullanici_id: int) -> list[Odunc]:
        stmt = (
            self._ayrintili_sorgu()
            .where(Odunc.kullanici_id == kullanici_id)
            .order_by(Odunc.durum, Odunc.alis_tarihi.desc(), Odunc.id.desc())
        )
        return list(self.db.scalars(stmt))

    def _getir(self, odunc_id: int) -> Odunc:
        odunc = self.db.get(Odunc, odunc_id)
        if odunc is None:
            raise HTTPException(status_code=404, detail="Ödünç kaydı bulunamadı")
        return odunc

    def _ayrintili_sorgu(self):
        # İlişkiler tek sorguda çekilir (N+1 sorgu olmasın).
        return select(Odunc).options(
            joinedload(Odunc.nusha).joinedload(Nusha.kitap), joinedload(Odunc.kullanici)
        )

    def _rezervasyonu_tamamla(self, kitap_id: int, kullanici_id: int) -> None:
        stmt = select(Rezervasyon).where(
            Rezervasyon.kitap_id == kitap_id,
            Rezervasyon.kullanici_id == kullanici_id,
            Rezervasyon.durum.in_(("bekliyor", "hazir")),
        )
        for rezervasyon in self.db.scalars(stmt):
            rezervasyon.durum = "tamamlandi"
