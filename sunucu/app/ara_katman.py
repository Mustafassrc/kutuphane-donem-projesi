"""Güvenlik başlıkları ve giriş denemesi sınırlayıcısı."""

import time
from collections import defaultdict, deque
from threading import Lock

from fastapi import Request

GUVENLIK_BASLIKLARI = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


async def guvenlik_basliklari_ekle(request: Request, sonraki):
    cevap = await sonraki(request)
    cevap.headers.update(GUVENLIK_BASLIKLARI)
    # /docs sayfası dış kaynaktan betik yüklediği için CSP orada uygulanmaz.
    if request.url.path not in ("/docs", "/redoc"):
        cevap.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    return cevap


class DenemeSinirlayici:
    """Aynı IP'den belirli sürede en çok N başarısız giriş (kayan pencere)."""

    def __init__(self) -> None:
        self.denemeler: defaultdict[str, deque[float]] = defaultdict(deque)
        self.kilit = Lock()

    def bekleme_suresi(self, anahtar: str, sinir: int, pencere: int) -> int:
        """Sınır dolmuşsa beklenmesi gereken saniyeyi, dolmamışsa 0 döndürür."""
        simdi = time.monotonic()
        with self.kilit:
            kuyruk = self.denemeler[anahtar]
            while kuyruk and simdi - kuyruk[0] >= pencere:
                kuyruk.popleft()
            if len(kuyruk) < sinir:
                return 0
            return int(pencere - (simdi - kuyruk[0])) + 1

    def basarisiz_kaydet(self, anahtar: str) -> None:
        with self.kilit:
            self.denemeler[anahtar].append(time.monotonic())

    def sifirla(self) -> None:
        with self.kilit:
            self.denemeler.clear()


giris_sinirlayici = DenemeSinirlayici()
