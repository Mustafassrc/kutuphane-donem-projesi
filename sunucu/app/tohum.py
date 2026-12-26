"""Örnek veri yükler: python -m app.tohum  (var olan veriyi silmek için --sifirla)"""

import sys
from datetime import datetime, timedelta

from sqlalchemy import select

from app.guvenlik import sifre_ozetle
from app.modeller import Kitap, Kullanici, Nusha, Odunc, Rezervasyon
from app.veritabani import Base, OturumFabrikasi, motor

# Yalnız deneme içindir; gerçek kurulumda değiştirin.
HESAPLAR = [
    ("kutuphaneci", "Kutuphane123!", "kutuphaneci"),
    ("ayse", "Uye12345!", "uye"),
    ("mehmet", "Uye12345!", "uye"),
    ("zeynep", "Uye12345!", "uye"),
]

KITAPLAR = [
    ("Temiz Kod", "Robert C. Martin", 2008, "Bilgisayar & Yazılım"),
    ("Algoritmalara Giriş", "Thomas H. Cormen", 2009, "Bilgisayar & Yazılım"),
    ("Veritabanı Sistemleri", "Ramez Elmasri", 2016, "Bilgisayar & Yazılım"),
    ("Bilgisayar Ağları", "Andrew S. Tanenbaum", 2011, "Bilgisayar & Yazılım"),
    ("İşletim Sistemi Kavramları", "Abraham Silberschatz", 2018, "Bilgisayar & Yazılım"),
    ("Tasarım Desenleri", "Erich Gamma", 1994, "Bilgisayar & Yazılım"),
    ("Olasılık ve İstatistik", "Sheldon Ross", 2014, "Matematik"),
    ("Lineer Cebir", "Gilbert Strang", 2016, "Matematik"),
    ("Kalkülüs", "James Stewart", 2015, "Matematik"),
    ("Ayrık Matematik", "Kenneth Rosen", 2018, "Matematik"),
    ("İnce Memed", "Yaşar Kemal", 1955, "Roman"),
    ("Tutunamayanlar", "Oğuz Atay", 1972, "Roman"),
    ("Kürk Mantolu Madonna", "Sabahattin Ali", 1943, "Roman"),
    ("Saatleri Ayarlama Enstitüsü", "Ahmet Hamdi Tanpınar", 1961, "Roman"),
    ("Çalıkuşu", "Reşat Nuri Güntekin", 1922, "Roman"),
    ("Nutuk", "Mustafa Kemal Atatürk", 1927, "Tarih"),
    ("Sapiens", "Yuval Noah Harari", 2011, "Tarih"),
    ("Tüfek, Mikrop ve Çelik", "Jared Diamond", 1997, "Tarih"),
    ("Kozmos", "Carl Sagan", 1980, "Bilim"),
    ("Zamanın Kısa Tarihi", "Stephen Hawking", 1988, "Bilim"),
    ("Gen Bencildir", "Richard Dawkins", 1976, "Bilim"),
]


def tohumla() -> bool:
    """Veritabanı boşsa doldurur. Doldurduysa True döner."""
    Base.metadata.create_all(motor)
    with OturumFabrikasi() as db:
        if db.scalar(select(Kullanici.id).limit(1)) is not None:
            return False

        kullanicilar = {
            ad: Kullanici(kullanici_adi=ad, sifre_ozeti=sifre_ozetle(sifre), rol=rol)
            for ad, sifre, rol in HESAPLAR
        }
        db.add_all(kullanicilar.values())

        kitaplar = {}
        for sira, (baslik, yazar, yil, kategori) in enumerate(KITAPLAR, start=1):
            kitap = Kitap(
                baslik=baslik,
                yazar=yazar,
                isbn=f"97800000{sira:05d}",  # örnek (gerçek olmayan) ISBN
                yayin_yili=yil,
                kategori=kategori,
            )
            adet = 1 if sira % 3 == 0 else 2
            kitap.nushalar = [Nusha(barkod=f"KTU-{sira:03d}-{n}") for n in range(1, adet + 1)]
            kitaplar[baslik] = kitap
        db.add_all(kitaplar.values())
        db.flush()

        simdi = datetime.now()

        def odunc(baslik: str, nusha_no: int, uye: str, gun_once: int) -> None:
            nusha = kitaplar[baslik].nushalar[nusha_no]
            nusha.durum = "oduncte"
            alis = simdi - timedelta(days=gun_once)
            db.add(
                Odunc(
                    nusha_id=nusha.id,
                    kullanici_id=kullanicilar[uye].id,
                    alis_tarihi=alis.isoformat(timespec="seconds"),
                    son_iade_tarihi=(alis + timedelta(days=14)).isoformat(timespec="seconds"),
                )
            )

        odunc("Temiz Kod", 0, "mehmet", 3)
        odunc("Temiz Kod", 1, "zeynep", 20)  # gecikmiş
        odunc("Veritabanı Sistemleri", 0, "ayse", 18)  # gecikmiş
        odunc("Lineer Cebir", 0, "ayse", 2)

        # "Temiz Kod"un rafta nüshası kalmadı: Ayşe sırada bekliyor.
        db.add(
            Rezervasyon(
                kitap_id=kitaplar["Temiz Kod"].id,
                kullanici_id=kullanicilar["ayse"].id,
                olusturma_zamani=simdi.isoformat(),
            )
        )
        db.commit()
    return True


if __name__ == "__main__":
    if "--sifirla" in sys.argv:
        Base.metadata.drop_all(motor)
    if tohumla():
        print("Örnek veri yüklendi. Hesaplar:")
        for ad, sifre, rol in HESAPLAR:
            print(f"  {ad:12} {sifre:15} ({rol})")
    else:
        print("Veritabanında zaten veri var. Sıfırlamak için: python -m app.tohum --sifirla")
