"""Rotaların paylaştığı yardımcılar."""

from fastapi import BackgroundTasks

from app.bildirim import bildirim_yoneticisi
from app.modeller import Rezervasyon


def hazir_bildirimi_planla(arka_plan: BackgroundTasks, hazirlar: list[Rezervasyon]) -> None:
    """Cevap gönderildikten sonra sırası gelen üyelere canlı bildirim yollar."""
    for rezervasyon in hazirlar:
        arka_plan.add_task(
            bildirim_yoneticisi.gonder,
            rezervasyon.kullanici_id,
            {
                "tur": "rezervasyon_hazir",
                "kitapId": rezervasyon.kitap_id,
                "kitapBaslik": rezervasyon.kitap_baslik,
            },
        )
