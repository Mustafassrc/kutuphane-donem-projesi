"""Her test kendi geçici SQLite dosyasıyla çalışır."""

import os
from functools import partial

os.environ.setdefault("SECRET_KEY", "test-anahtari-" + "x" * 40)

import bcrypt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.ara_katman import giris_sinirlayici
from app.guvenlik import sifre_ozetle
from app.main import app
from app.modeller import Kullanici
from app.veritabani import Base, get_db, motor_olustur

SIFRE = "Deneme123!"

# Testlerde bcrypt'in en düşük maliyeti yeter; testler çok daha hızlı biter.
bcrypt.gensalt = partial(bcrypt.gensalt, rounds=4)


@pytest.fixture
def oturum_fabrikasi(tmp_path):
    motor = motor_olustur(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(motor)
    yield sessionmaker(motor)
    motor.dispose()


@pytest.fixture
def istemci(oturum_fabrikasi):
    def test_db():
        with oturum_fabrikasi() as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    giris_sinirlayici.sifirla()
    yield TestClient(app)
    app.dependency_overrides.clear()


class Dunya:
    """Testlerde tekrar eden kurulum adımları."""

    def __init__(self, istemci: TestClient, oturum_fabrikasi) -> None:
        self.istemci = istemci
        self.fabrika = oturum_fabrikasi
        self.sayac = 0

    def kullanici(self, ad: str, rol: str = "uye") -> tuple[int, dict[str, str]]:
        with self.fabrika() as db:
            kisi = Kullanici(kullanici_adi=ad, sifre_ozeti=sifre_ozetle(SIFRE), rol=rol)
            db.add(kisi)
            db.commit()
            kimlik = kisi.id
        cevap = self.istemci.post("/auth/token", data={"username": ad, "password": SIFRE})
        return kimlik, {"Authorization": f"Bearer {cevap.json()['access_token']}"}

    def kitap(self, baslik: str = "Temiz Kod", nusha: int = 1, **alanlar) -> dict:
        self.sayac += 1
        govde = {
            "baslik": baslik,
            "yazar": "Robert Martin",
            "isbn": f"97800000{self.sayac:05d}",
            "yayinYili": 2008,
            "kategori": "Yazılım",
        } | alanlar
        kitap = self.istemci.post("/kitaplar", json=govde, headers=self.kutuphaneci[1])
        assert kitap.status_code == 201, kitap.text
        sonuc = kitap.json()
        sonuc["nushalar"] = [self.nusha(sonuc["id"]) for _ in range(nusha)]
        return sonuc

    def nusha(self, kitap_id: int) -> dict:
        self.sayac += 1
        cevap = self.istemci.post(
            f"/kitaplar/{kitap_id}/nushalar",
            json={"barkod": f"B-{self.sayac:04d}"},
            headers=self.kutuphaneci[1],
        )
        assert cevap.status_code == 201, cevap.text
        return cevap.json()

    def odunc(self, kitap: dict, uye_id: int, sira: int = 0):
        return self.istemci.post(
            "/oduncler",
            json={"nushaId": kitap["nushalar"][sira]["id"], "kullaniciId": uye_id},
            headers=self.kutuphaneci[1],
        )

    def iade(self, odunc_id: int):
        return self.istemci.post(f"/oduncler/{odunc_id}/iade", headers=self.kutuphaneci[1])

    def rezerve(self, kitap: dict, baslik_bilgisi: dict):
        return self.istemci.post(
            "/rezervasyonlar", json={"kitapId": kitap["id"]}, headers=baslik_bilgisi
        )


@pytest.fixture
def dunya(istemci, oturum_fabrikasi) -> Dunya:
    d = Dunya(istemci, oturum_fabrikasi)
    d.kutuphaneci = d.kullanici("kutuphaneci", "kutuphaneci")
    d.ayse = d.kullanici("ayse")
    d.mehmet = d.kullanici("mehmet")
    return d
