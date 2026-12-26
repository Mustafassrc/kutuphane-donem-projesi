import { Link } from 'react-router';
import {
  oduncleriminiGetir,
  rezervasyonIptal,
  rezervasyonlarimiGetir,
  sureUzat,
} from '../api/kutuphane';
import { useBildirimler } from '../baglam/BildirimBaglami';
import { useOturum } from '../baglam/OturumBaglami';
import { BasariKutusu, BosDurum, HataKutusu, Yukleniyor } from '../bilesenler/Durumlar';
import { OduncTablosu } from '../bilesenler/OduncTablosu';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';
import type { Rezervasyon } from '../tipler';
import { tarih } from '../yardimci';

const REZERVASYON_ADI: Record<Rezervasyon['durum'], string> = {
  bekliyor: 'Sırada bekliyor',
  hazir: 'Hazır — kütüphaneden alabilirsiniz',
  iptal: 'İptal edildi',
  tamamlandi: 'Tamamlandı',
};

export function HesabimSayfasi() {
  const { kullanici } = useOturum();
  const { sayac } = useBildirimler();
  const oduncler = useYukle(oduncleriminiGetir, [sayac]);
  const rezervasyonlar = useYukle(rezervasyonlarimiGetir, [sayac]);
  const islem = useIslem();

  return (
    <>
      <h1>Hesabım</h1>
      <p>
        Üye numaranız: <strong>{kullanici?.id}</strong> (ödünç alırken kütüphaneciye söyleyin)
      </p>
      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={islem.mesaj} />

      <h2>Ödünçlerim</h2>
      <HataKutusu mesaj={oduncler.hata} tekrar={oduncler.yenile} />
      {oduncler.yukleniyor && <Yukleniyor />}
      {oduncler.veri?.length === 0 && <BosDurum mesaj="Henüz ödünç aldığınız kitap yok." />}
      {!!oduncler.veri?.length && (
        <OduncTablosu
          oduncler={oduncler.veri}
          islemler={(o) =>
            o.durum === 'aktif' &&
            !o.uzatildi &&
            !o.gecikmis && (
              <button
                type="button"
                className="dugme dugme-ikincil"
                disabled={islem.bekliyor}
                onClick={async () => {
                  if (await islem.calistir(() => sureUzat(o.id), 'Süre 7 gün uzatıldı')) {
                    oduncler.yenile();
                  }
                }}
              >
                7 gün uzat
              </button>
            )
          }
        />
      )}

      <h2>Rezervasyonlarım</h2>
      <HataKutusu mesaj={rezervasyonlar.hata} tekrar={rezervasyonlar.yenile} />
      {rezervasyonlar.yukleniyor && <Yukleniyor />}
      {rezervasyonlar.veri?.length === 0 && <BosDurum mesaj="Rezervasyonunuz yok." />}
      <ul className="liste">
        {rezervasyonlar.veri?.map((r) => (
          <li key={r.id} className={r.durum === 'hazir' ? 'hazir' : undefined}>
            <span>
              <Link to={`/kitaplar/${r.kitapId}`}>{r.kitapBaslik}</Link> —{' '}
              {REZERVASYON_ADI[r.durum]} ({tarih(r.olusturmaZamani)})
            </span>
            {(r.durum === 'bekliyor' || r.durum === 'hazir') && (
              <button
                type="button"
                className="dugme dugme-ikincil"
                disabled={islem.bekliyor}
                onClick={async () => {
                  if (await islem.calistir(() => rezervasyonIptal(r.id), 'Rezervasyon iptal edildi')) {
                    rezervasyonlar.yenile();
                  }
                }}
              >
                İptal et
              </button>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}
