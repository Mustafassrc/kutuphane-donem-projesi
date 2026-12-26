def test_ziyaretci_katalogu_gorur(dunya):
    kitap = dunya.kitap(nusha=2)
    liste = dunya.istemci.get("/kitaplar")
    assert liste.status_code == 200
    assert liste.json()[0]["raftaSayisi"] == 2
    detay = dunya.istemci.get(f"/kitaplar/{kitap['id']}").json()
    assert len(detay["nushalar"]) == 2


def test_olmayan_kitap_404(istemci):
    assert istemci.get("/kitaplar/999").status_code == 404


def test_uye_kitap_ekleyemez_403_tokensiz_401(dunya):
    govde = {"baslik": "A", "yazar": "B", "isbn": "9780000000001", "yayinYili": 2000,
             "kategori": "C"}
    assert dunya.istemci.post("/kitaplar", json=govde, headers=dunya.ayse[1]).status_code == 403
    assert dunya.istemci.post("/kitaplar", json=govde).status_code == 401


def test_ayni_isbn_ve_ayni_barkod_409(dunya):
    kitap = dunya.kitap(isbn="9780000000001")
    ayni = {"baslik": "A", "yazar": "B", "isbn": "978-000-000-000-1", "yayinYili": 2000,
            "kategori": "C"}
    basliklar = dunya.kutuphaneci[1]
    assert dunya.istemci.post("/kitaplar", json=ayni, headers=basliklar).status_code == 409
    barkod = {"barkod": kitap["nushalar"][0]["barkod"]}
    cevap = dunya.istemci.post(
        f"/kitaplar/{kitap['id']}/nushalar", json=barkod, headers=basliklar
    )
    assert cevap.status_code == 409


def test_kategori_filtresi_ve_sayfalama(dunya):
    for i in range(5):
        dunya.kitap(f"Kitap {i}", nusha=0, kategori="Bilgisayar & Yazılım")
    dunya.kitap("Roman", nusha=0, kategori="Roman")
    parametreler = {"kategori": "Bilgisayar & Yazılım", "boyut": 2, "sayfa": 3}
    cevap = dunya.istemci.get("/kitaplar", params=parametreler)
    assert [k["baslik"] for k in cevap.json()] == ["Kitap 4"]
    assert cevap.headers["x-toplam-kayit"] == "5"
    assert dunya.istemci.get("/kitaplar/kategoriler").json() == ["Bilgisayar & Yazılım", "Roman"]


def test_arama_turkce_harf_ve_joker_karakter(dunya):
    dunya.kitap("İnce Memed", nusha=0, yazar="Yaşar Kemal")
    dunya.kitap("Kozmos", nusha=0, yazar="Carl Sagan")

    def ara(q):
        return [k["baslik"] for k in dunya.istemci.get("/kitaplar", params={"q": q}).json()]

    assert ara("ince") == ["İnce Memed"]
    assert ara("YAŞAR") == ["İnce Memed"]
    assert ara("%") == []  # joker değil, düz karakter


def test_cok_uzun_arama_422(istemci):
    assert istemci.get("/kitaplar", params={"q": "a" * 101}).status_code == 422


def test_oduncteki_kitap_ve_nusha_silinemez(dunya):
    kitap = dunya.kitap()
    odunc = dunya.odunc(kitap, dunya.ayse[0]).json()
    basliklar = dunya.kutuphaneci[1]
    nusha_id = kitap["nushalar"][0]["id"]
    assert dunya.istemci.delete(f"/kitaplar/{kitap['id']}", headers=basliklar).status_code == 409
    assert dunya.istemci.delete(f"/nushalar/{nusha_id}", headers=basliklar).status_code == 409
    dunya.iade(odunc["id"])
    assert dunya.istemci.delete(f"/kitaplar/{kitap['id']}", headers=basliklar).status_code == 204


def test_kitap_guncelleme_ve_barkodla_arama(dunya):
    kitap = dunya.kitap()
    basliklar = dunya.kutuphaneci[1]
    govde = {"baslik": "Yeni Ad", "yazar": "Y", "isbn": kitap["isbn"], "yayinYili": 2010,
             "kategori": "Roman"}
    cevap = dunya.istemci.put(f"/kitaplar/{kitap['id']}", json=govde, headers=basliklar)
    assert cevap.json()["baslik"] == "Yeni Ad"
    barkod = kitap["nushalar"][0]["barkod"]
    bulunan = dunya.istemci.get(f"/nushalar/barkod/{barkod}", headers=basliklar)
    assert bulunan.json()["kitapBaslik"] == "Yeni Ad"


def test_basliklar_turkce_alfabeye_gore_siralanir(dunya):
    for baslik in ["Zaman", "İnce Memed", "Çalıkuşu", "Ayrık", "Şiir", "Cebir", "Irmak"]:
        dunya.kitap(baslik, nusha=0)
    basliklar = [k["baslik"] for k in dunya.istemci.get("/kitaplar").json()]
    assert basliklar == ["Ayrık", "Cebir", "Çalıkuşu", "Irmak", "İnce Memed", "Şiir", "Zaman"]
