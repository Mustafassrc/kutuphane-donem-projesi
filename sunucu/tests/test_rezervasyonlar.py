import pytest
from starlette.websockets import WebSocketDisconnect


def dolu_kitap(dunya) -> tuple[dict, dict]:
    """Tek nüshası Mehmet'te olan kitap."""
    kitap = dunya.kitap()
    odunc = dunya.odunc(kitap, dunya.mehmet[0]).json()
    return kitap, odunc


def durumlar(dunya, basliklar) -> list[str]:
    cevap = dunya.istemci.get("/rezervasyonlar/benim", headers=basliklar)
    return [r["durum"] for r in cevap.json()]


def test_tokensiz_rezervasyon_401(istemci):
    assert istemci.post("/rezervasyonlar", json={"kitapId": 1}).status_code == 401


def test_kutuphaneci_rezervasyon_yapamaz_403(dunya):
    kitap, _ = dolu_kitap(dunya)
    assert dunya.rezerve(kitap, dunya.kutuphaneci[1]).status_code == 403


def test_rafta_nusha_varken_409(dunya):
    assert dunya.rezerve(dunya.kitap(), dunya.ayse[1]).status_code == 409


def test_ikinci_aktif_rezervasyon_409(dunya):
    kitap, _ = dolu_kitap(dunya)
    assert dunya.rezerve(kitap, dunya.ayse[1]).status_code == 201
    assert dunya.rezerve(kitap, dunya.ayse[1]).status_code == 409


def test_elindeki_kitabi_rezerve_edemez_409(dunya):
    kitap, _ = dolu_kitap(dunya)
    assert dunya.rezerve(kitap, dunya.mehmet[1]).status_code == 409


def test_baskasinin_rezervasyonunu_iptal_403(dunya):
    kitap, _ = dolu_kitap(dunya)
    rez = dunya.rezerve(kitap, dunya.ayse[1]).json()
    yol = f"/rezervasyonlar/{rez['id']}"
    assert dunya.istemci.delete(yol, headers=dunya.mehmet[1]).status_code == 403
    assert dunya.istemci.delete(yol, headers=dunya.ayse[1]).status_code == 204
    assert dunya.istemci.delete(yol, headers=dunya.ayse[1]).status_code == 409
    assert durumlar(dunya, dunya.ayse[1]) == ["iptal"]


def test_iade_sirayi_hazir_yapar_ve_nusha_ayrilir(dunya):
    kitap, odunc = dolu_kitap(dunya)
    zeynep = dunya.kullanici("zeynep")
    dunya.rezerve(kitap, dunya.ayse[1])
    dunya.rezerve(kitap, zeynep[1])

    dunya.iade(odunc["id"])
    assert durumlar(dunya, dunya.ayse[1]) == ["hazir"]
    assert durumlar(dunya, zeynep[1]) == ["bekliyor"]
    # Ayrılmış nüsha sırada olmayana verilmez, sırası gelene verilir.
    assert dunya.odunc(kitap, zeynep[0]).status_code == 409
    assert dunya.odunc(kitap, dunya.ayse[0]).status_code == 201
    assert durumlar(dunya, dunya.ayse[1]) == ["tamamlandi"]


def test_hazir_iptal_edilince_sira_ilerler(dunya):
    kitap, odunc = dolu_kitap(dunya)
    zeynep = dunya.kullanici("zeynep")
    ilk = dunya.rezerve(kitap, dunya.ayse[1]).json()
    dunya.rezerve(kitap, zeynep[1])
    dunya.iade(odunc["id"])
    dunya.istemci.delete(f"/rezervasyonlar/{ilk['id']}", headers=dunya.ayse[1])
    assert durumlar(dunya, zeynep[1]) == ["hazir"]


def test_yeni_nusha_hazir_yapar_kayip_nusha_geri_alir(dunya):
    kitap, _ = dolu_kitap(dunya)
    dunya.rezerve(kitap, dunya.ayse[1])
    nusha = dunya.nusha(kitap["id"])
    assert durumlar(dunya, dunya.ayse[1]) == ["hazir"]
    govde = {"barkod": nusha["barkod"], "durum": "kayip"}
    dunya.istemci.put(f"/nushalar/{nusha['id']}", json=govde, headers=dunya.kutuphaneci[1])
    assert durumlar(dunya, dunya.ayse[1]) == ["bekliyor"]


def test_iade_edilince_websocket_bildirimi_gelir(dunya):
    kitap, odunc = dolu_kitap(dunya)
    dunya.rezerve(kitap, dunya.ayse[1])
    token = dunya.ayse[1]["Authorization"].split()[1]
    with dunya.istemci.websocket_connect("/ws/bildirimler") as soket:
        soket.send_json({"token": token})
        assert soket.receive_json() == {"tur": "baglandi"}
        dunya.iade(odunc["id"])
        assert soket.receive_json() == {
            "tur": "rezervasyon_hazir",
            "kitapId": kitap["id"],
            "kitapBaslik": "Temiz Kod",
        }


def test_websocket_gecersiz_tokeni_kapatir(istemci):
    with istemci.websocket_connect("/ws/bildirimler") as soket:
        soket.send_json({"token": "uydurma"})
        with pytest.raises(WebSocketDisconnect) as hata:
            soket.receive_json()
    assert hata.value.code == 1008
