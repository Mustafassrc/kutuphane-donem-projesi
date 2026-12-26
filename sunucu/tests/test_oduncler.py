from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier

import pytest
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.modeller import Odunc
from app.semalar import OduncGirdi
from app.servisler.odunc_servisi import OduncServisi


def gecmise_al(dunya, odunc_id: int, gun: int = 1) -> None:
    with dunya.fabrika() as db:
        odunc = db.get(Odunc, odunc_id)
        odunc.son_iade_tarihi = (datetime.now() - timedelta(days=gun)).isoformat(
            timespec="seconds"
        )
        db.commit()


def test_odunc_14_gunluk_ve_nusha_oduncte(dunya):
    kitap = dunya.kitap()
    cevap = dunya.odunc(kitap, dunya.ayse[0])
    assert cevap.status_code == 201
    veri = cevap.json()
    fark = datetime.fromisoformat(veri["sonIadeTarihi"]) - datetime.fromisoformat(
        veri["alisTarihi"]
    )
    assert fark == timedelta(days=14)
    detay = dunya.istemci.get(f"/kitaplar/{kitap['id']}").json()
    assert detay["nushalar"][0]["durum"] == "oduncte"


def test_ayni_nusha_iki_kez_409(dunya):
    kitap = dunya.kitap()
    dunya.odunc(kitap, dunya.ayse[0])
    assert dunya.odunc(kitap, dunya.mehmet[0]).status_code == 409


def test_veritabani_kismi_indeksi_ikinci_aktif_odunc_reddeder(dunya):
    kitap = dunya.kitap()
    dunya.odunc(kitap, dunya.ayse[0])
    with dunya.fabrika() as db:
        db.add(Odunc(nusha_id=kitap["nushalar"][0]["id"], kullanici_id=dunya.mehmet[0],
                     alis_tarihi="x", son_iade_tarihi="y"))
        with pytest.raises(IntegrityError):
            db.commit()


def test_dorduncu_odunc_409(dunya):
    kodlar = [dunya.odunc(dunya.kitap(f"K{i}"), dunya.ayse[0]).status_code for i in range(4)]
    assert kodlar == [201, 201, 201, 409]


def test_es_zamanli_isteklerde_limit_asilmaz(dunya):
    uye_id = dunya.ayse[0]
    for i in range(2):
        dunya.odunc(dunya.kitap(f"K{i}"), uye_id)
    nushalar = [dunya.kitap(f"Y{i}")["nushalar"][0]["id"] for i in range(2)]
    bariyer = Barrier(2)

    def ver(nusha_id):
        with dunya.fabrika() as db:
            bariyer.wait()
            try:
                OduncServisi(db).odunc_ver(OduncGirdi(nusha_id=nusha_id, kullanici_id=uye_id))
                return 201
            except HTTPException as hata:
                return hata.status_code

    with ThreadPoolExecutor(max_workers=2) as havuz:
        sonuclar = sorted(havuz.map(ver, nushalar))
    assert sonuclar == [201, 409]


def test_olmayan_nusha_ve_uye_404(dunya):
    kitap = dunya.kitap()
    assert dunya.odunc(kitap, 999).status_code == 404
    assert dunya.odunc(kitap, dunya.kutuphaneci[0]).status_code == 404
    cevap = dunya.istemci.post(
        "/oduncler", json={"nushaId": 999, "kullaniciId": dunya.ayse[0]},
        headers=dunya.kutuphaneci[1],
    )
    assert cevap.status_code == 404


def test_uye_odunc_veremez_ve_listeyi_goremez_403(dunya):
    kitap = dunya.kitap()
    govde = {"nushaId": kitap["nushalar"][0]["id"], "kullaniciId": dunya.ayse[0]}
    assert dunya.istemci.post("/oduncler", json=govde, headers=dunya.ayse[1]).status_code == 403
    assert dunya.istemci.get("/oduncler", headers=dunya.ayse[1]).status_code == 403
    assert dunya.istemci.post("/oduncler/1/iade", headers=dunya.ayse[1]).status_code == 403


def test_iade_kaydi_saklar_ve_nusha_rafa_doner(dunya):
    kitap = dunya.kitap()
    odunc = dunya.odunc(kitap, dunya.ayse[0]).json()
    cevap = dunya.iade(odunc["id"])
    assert cevap.status_code == 200
    assert cevap.json()["durum"] == "iade_edildi"
    assert cevap.json()["iadeTarihi"] is not None
    detay = dunya.istemci.get(f"/kitaplar/{kitap['id']}").json()
    assert detay["nushalar"][0]["durum"] == "rafta"
    assert dunya.iade(odunc["id"]).status_code == 409
    # Aynı nüsha yeniden verilebilir: kısmi indeks eski kayıtları saymaz.
    assert dunya.odunc(kitap, dunya.mehmet[0]).status_code == 201


def test_benim_yalniz_kendi_oduncleri(dunya):
    dunya.odunc(dunya.kitap("A"), dunya.ayse[0])
    dunya.odunc(dunya.kitap("M"), dunya.mehmet[0])
    cevap = dunya.istemci.get("/oduncler/benim", headers=dunya.ayse[1])
    assert [o["kitapBaslik"] for o in cevap.json()] == ["A"]


def test_gecikmis_listesi(dunya):
    geciken = dunya.odunc(dunya.kitap("Geciken"), dunya.ayse[0]).json()
    dunya.odunc(dunya.kitap("Zamanında"), dunya.mehmet[0])
    gecmise_al(dunya, geciken["id"])
    cevap = dunya.istemci.get(
        "/oduncler", params={"gecikmis": True}, headers=dunya.kutuphaneci[1]
    )
    assert [(o["kitapBaslik"], o["gecikmis"]) for o in cevap.json()] == [("Geciken", True)]


def test_sure_bir_kez_7_gun_uzar(dunya):
    odunc = dunya.odunc(dunya.kitap(), dunya.ayse[0]).json()
    yol = f"/oduncler/{odunc['id']}/uzat"
    cevap = dunya.istemci.post(yol, headers=dunya.ayse[1])
    assert cevap.status_code == 200
    fark = datetime.fromisoformat(cevap.json()["sonIadeTarihi"]) - datetime.fromisoformat(
        odunc["sonIadeTarihi"]
    )
    assert fark == timedelta(days=7)
    assert dunya.istemci.post(yol, headers=dunya.ayse[1]).status_code == 409


def test_uzatma_baskasi_403_gecikmis_409_sirada_bekleyen_409(dunya):
    kitap = dunya.kitap()
    odunc = dunya.odunc(kitap, dunya.ayse[0]).json()
    yol = f"/oduncler/{odunc['id']}/uzat"
    assert dunya.istemci.post(yol, headers=dunya.mehmet[1]).status_code == 403
    dunya.rezerve(kitap, dunya.mehmet[1])
    assert dunya.istemci.post(yol, headers=dunya.ayse[1]).status_code == 409

    geciken = dunya.odunc(dunya.kitap("B"), dunya.ayse[0]).json()
    gecmise_al(dunya, geciken["id"])
    cevap = dunya.istemci.post(f"/oduncler/{geciken['id']}/uzat", headers=dunya.ayse[1])
    assert cevap.status_code == 409


def test_barkodla_aktif_odunc_bulunur(dunya):
    kitap = dunya.kitap()
    eski = dunya.odunc(kitap, dunya.ayse[0]).json()
    dunya.iade(eski["id"])
    yeni = dunya.odunc(kitap, dunya.mehmet[0]).json()
    cevap = dunya.istemci.get(
        "/oduncler", params={"barkod": yeni["barkod"]}, headers=dunya.kutuphaneci[1]
    )
    assert [o["id"] for o in cevap.json()] == [yeni["id"]]
