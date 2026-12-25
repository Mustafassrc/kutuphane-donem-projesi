"""Rezervasyon sırası: hangi rezervasyonun "hazir" olacağına tek yerden karar verilir."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modeller import Nusha, Rezervasyon


def rafta_nusha_sayisi(db: Session, kitap_id: int) -> int:
    stmt = select(func.count()).select_from(Nusha).where(
        Nusha.kitap_id == kitap_id, Nusha.durum == "rafta"
    )
    return db.scalar(stmt)


def hazir_rezervasyonlar(db: Session, kitap_id: int) -> list[Rezervasyon]:
    stmt = (
        select(Rezervasyon)
        .where(Rezervasyon.kitap_id == kitap_id, Rezervasyon.durum == "hazir")
        .order_by(Rezervasyon.olusturma_zamani, Rezervasyon.id)
    )
    return list(db.scalars(stmt))


def sirayi_esitle(db: Session, kitap_id: int) -> list[Rezervasyon]:
    """"hazir" rezervasyon sayısını raftaki nüsha sayısıyla uyumlu tutar.

    Raf durumunu değiştiren her işlemden sonra, commit'ten önce çağrılır.
    Yeni "hazir" olan rezervasyonları döndürür (bildirim göndermek için).
    """
    db.flush()
    rafta = rafta_nusha_sayisi(db, kitap_id)
    hazirlar = hazir_rezervasyonlar(db, kitap_id)

    # Nüsha kaybolduysa ya da silindiyse en yeni "hazir" olanlar sıraya geri döner.
    for fazla in hazirlar[rafta:]:
        fazla.durum = "bekliyor"

    bos_yer = rafta - len(hazirlar)
    if bos_yer <= 0:
        return []
    stmt = (
        select(Rezervasyon)
        .where(Rezervasyon.kitap_id == kitap_id, Rezervasyon.durum == "bekliyor")
        .order_by(Rezervasyon.olusturma_zamani, Rezervasyon.id)
        .limit(bos_yer)
    )
    yeni_hazirlar = list(db.scalars(stmt))
    for rezervasyon in yeni_hazirlar:
        rezervasyon.durum = "hazir"
    return yeni_hazirlar
