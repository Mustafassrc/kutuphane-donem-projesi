import { useState } from 'react';
import { iadeAl, oduncleriGetir, sureUzat } from '../api/kutuphane';
import { BasariKutusu, BosDurum, HataKutusu, Yukleniyor } from '../bilesenler/Durumlar';
import { IadeFormu } from '../bilesenler/IadeFormu';
import { OduncTablosu } from '../bilesenler/OduncTablosu';
import { OduncVerFormu } from '../bilesenler/OduncVerFormu';
import { Sayfalama } from '../bilesenler/Sayfalama';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';

export function KutuphaneciPaneli() {
  const [gecikmis, setGecikmis] = useState(true);
  const [sayfa, setSayfa] = useState(1);
  const durum = useYukle(
    (signal) => oduncleriGetir(gecikmis, sayfa, signal),
    [gecikmis, sayfa],
  );
  const islem = useIslem();

  async function yap(istek: () => Promise<unknown>, mesaj: string) {
    if (await islem.calistir(istek, mesaj)) durum.yenile();
  }

  function sec(yalnizGecikmis: boolean) {
    setGecikmis(yalnizGecikmis);
    setSayfa(1);
  }

  return (
    <>
      <h1>Ödünç paneli</h1>
      <div className="iki-sutun">
        <OduncVerFormu degisti={durum.yenile} />
        <IadeFormu degisti={durum.yenile} />
      </div>

      <h2>{gecikmis ? 'Gecikmiş ödünçler' : 'Tüm ödünçler'}</h2>
      <div className="dugmeler" role="group" aria-label="Liste türü">
        <button
          type="button"
          className="dugme dugme-ikincil"
          aria-pressed={gecikmis}
          onClick={() => sec(true)}
        >
          Gecikmişler
        </button>
        <button
          type="button"
          className="dugme dugme-ikincil"
          aria-pressed={!gecikmis}
          onClick={() => sec(false)}
        >
          Tümü
        </button>
      </div>

      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={islem.mesaj} />
      <HataKutusu mesaj={durum.hata} tekrar={durum.yenile} />
      {durum.yukleniyor && <Yukleniyor />}
      {durum.veri?.oduncler.length === 0 && (
        <BosDurum mesaj={gecikmis ? 'Gecikmiş ödünç yok.' : 'Henüz ödünç kaydı yok.'} />
      )}
      {!!durum.veri?.oduncler.length && (
        <OduncTablosu
          uyeGoster
          oduncler={durum.veri.oduncler}
          islemler={(o) =>
            o.durum === 'aktif' && (
              <div className="dugmeler">
                <button
                  type="button"
                  className="dugme"
                  disabled={islem.bekliyor}
                  onClick={() => yap(() => iadeAl(o.id), 'İade alındı')}
                >
                  İade al
                </button>
                {!o.uzatildi && !o.gecikmis && (
                  <button
                    type="button"
                    className="dugme dugme-ikincil"
                    disabled={islem.bekliyor}
                    onClick={() => yap(() => sureUzat(o.id), 'Süre 7 gün uzatıldı')}
                  >
                    Uzat
                  </button>
                )}
              </div>
            )
          }
        />
      )}
      {durum.veri && (
        <Sayfalama sayfa={sayfa} boyut={20} toplam={durum.veri.toplam} degistir={setSayfa} />
      )}
    </>
  );
}
