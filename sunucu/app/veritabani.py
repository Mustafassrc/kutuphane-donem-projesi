"""SQLAlchemy motoru, oturum ve SQLite'a özgü ayarlar."""

from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.ayarlar import ayarlari_getir


class Base(DeclarativeBase):
    pass


def tr_kucuk(metin: str | None) -> str | None:
    """Türkçe harfleri doğru küçültür (SQLite'ın LIKE'ı yalnız ASCII bilir)."""
    if metin is None:
        return None
    return metin.replace("I", "ı").replace("İ", "i").lower()


TR_ALFABE = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
# Harfleri alfabedeki sıralarına göre, rakam ve noktalamadan sonraya yerleştirir.
TR_SIRA = {harf: 1000 + sira for sira, harf in enumerate(TR_ALFABE)}


def tr_karsilastir(a: str, b: str) -> int:
    """Türkçe alfabe sırası: SQLite tek başına Ç, İ, Ş harflerini Z'den sonraya atar."""
    x, y = ([TR_SIRA.get(harf, ord(harf)) for harf in tr_kucuk(m)] for m in (a, b))
    return (x > y) - (x < y)


def motor_olustur(url: str) -> Engine:
    motor = create_engine(url, connect_args={"check_same_thread": False, "timeout": 10})

    @event.listens_for(motor, "connect")
    def sqlite_hazirla(baglanti, _kayit) -> None:
        # SQLite yabancı anahtarları varsayılan olarak denetlemez.
        baglanti.execute("PRAGMA foreign_keys=ON")
        baglanti.create_function("tr_kucuk", 1, tr_kucuk, deterministic=True)
        baglanti.create_collation("turkce", tr_karsilastir)

    return motor


def yazma_islemi_baslat(db: Session) -> None:
    """Yazma kilidini denetimlerden ÖNCE alır.

    "Önce sorgula, sonra ekle" kuralları (ödünç limiti, tek rezervasyon) iki eşzamanlı
    istekte delinebilir. BEGIN IMMEDIATE ile ikinci istek, birincisi commit edene kadar
    bekler ve güncel veriyi görür.
    """
    db.execute(text("BEGIN IMMEDIATE"))


motor = motor_olustur(ayarlari_getir().veritabani_url)
OturumFabrikasi = sessionmaker(motor)


def get_db() -> Iterator[Session]:
    with OturumFabrikasi() as db:
        yield db
