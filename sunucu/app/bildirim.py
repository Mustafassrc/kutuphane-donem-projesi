"""Açık WebSocket bağlantılarını tutar ve üyeye canlı bildirim gönderir.

Bağlantılar bellekte tutulduğu için tek sunucu süreciyle çalışır.
"""

from collections import defaultdict

from fastapi import WebSocket


class BildirimYoneticisi:
    def __init__(self) -> None:
        self.baglantilar: defaultdict[int, set[WebSocket]] = defaultdict(set)

    def ekle(self, kullanici_id: int, soket: WebSocket) -> None:
        self.baglantilar[kullanici_id].add(soket)

    def cikar(self, kullanici_id: int, soket: WebSocket) -> None:
        self.baglantilar[kullanici_id].discard(soket)
        if not self.baglantilar[kullanici_id]:
            del self.baglantilar[kullanici_id]

    async def gonder(self, kullanici_id: int, mesaj: dict) -> None:
        for soket in list(self.baglantilar.get(kullanici_id, ())):
            try:
                await soket.send_json(mesaj)
            except Exception:  # kopmuş bağlantı: listeden at
                self.cikar(kullanici_id, soket)


bildirim_yoneticisi = BildirimYoneticisi()
