from app.ara_katman import giris_sinirlayici


def test_kayit_uye_olusturur_ve_sifre_donmez(istemci):
    cevap = istemci.post(
        "/auth/kayit",
        json={"kullaniciAdi": "yeni_uye", "sifre": "Sifre1234", "rol": "kutuphaneci"},
    )
    assert cevap.status_code == 201
    # İstemci rol gönderse bile dikkate alınmaz; özet cevapta yoktur.
    assert cevap.json() == {"id": 1, "kullaniciAdi": "yeni_uye", "rol": "uye"}


def test_ayni_kullanici_adi_409(istemci):
    govde = {"kullaniciAdi": "ayse", "sifre": "Sifre1234"}
    istemci.post("/auth/kayit", json=govde)
    assert istemci.post("/auth/kayit", json=govde).status_code == 409


def test_kisa_sifre_422(istemci):
    cevap = istemci.post("/auth/kayit", json={"kullaniciAdi": "ayse", "sifre": "123"})
    assert cevap.status_code == 422


def test_giris_ve_ben(dunya):
    cevap = dunya.istemci.get("/auth/ben", headers=dunya.ayse[1])
    assert cevap.json()["kullaniciAdi"] == "ayse"


def test_tokensiz_401_bozuk_token_401(istemci):
    assert istemci.get("/auth/ben").status_code == 401
    bozuk = {"Authorization": "Bearer uydurma"}
    assert istemci.get("/auth/ben", headers=bozuk).status_code == 401


def test_bes_hatali_giristen_sonra_429(dunya):
    giris_sinirlayici.sifirla()
    form = {"username": "ayse", "password": "yanlis-sifre"}
    kodlar = [dunya.istemci.post("/auth/token", data=form).status_code for _ in range(6)]
    assert kodlar == [401] * 5 + [429]


def test_guvenlik_basliklari(istemci):
    basliklar = istemci.get("/kitaplar").headers
    assert basliklar["x-content-type-options"] == "nosniff"
    assert basliklar["x-frame-options"] == "DENY"
    assert "default-src 'none'" in basliklar["content-security-policy"]
