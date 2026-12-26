import { useEffect, useState, type FormEvent } from 'react';
import { useSearchParams } from 'react-router';
import { kategorileriGetir, kitaplariGetir, SAYFA_BOYUTU } from '../api/kutuphane';
import { BosDurum, HataKutusu, Yukleniyor } from '../bilesenler/Durumlar';
import { KitapKarti } from '../bilesenler/KitapKarti';
import { Sayfalama } from '../bilesenler/Sayfalama';
import { useYukle } from '../kancalar/useYukle';

export function KatalogSayfasi() {
  // Süzgeçler URL'de: sayfa yenilense ya da bağlantı paylaşılsa da görünüm korunur.
  const [parametreler, setParametreler] = useSearchParams();
  const kategori = parametreler.get('kategori') ?? '';
  const q = parametreler.get('q') ?? '';
  const sayfa = Math.max(1, Math.floor(Number(parametreler.get('sayfa'))) || 1);
  const [arama, setArama] = useState(q);
  useEffect(() => setArama(q), [q]);

  const kategoriler = useYukle(kategorileriGetir, []);
  const durum = useYukle(
    (signal) => kitaplariGetir({ kategori, q, sayfa }, signal),
    [kategori, q, sayfa],
  );

  function suz(yeni: { kategori?: string; q?: string; sayfa?: number }) {
    const hepsi = { kategori, q, sayfa: 1, ...yeni };
    const sonraki = new URLSearchParams();
    if (hepsi.kategori) sonraki.set('kategori', hepsi.kategori);
    if (hepsi.q) sonraki.set('q', hepsi.q);
    if (hepsi.sayfa > 1) sonraki.set('sayfa', String(hepsi.sayfa));
    setParametreler(sonraki);
  }

  function ara(e: FormEvent) {
    e.preventDefault();
    suz({ q: arama.trim() });
  }

  return (
    <>
      <h1>Katalog</h1>
      <form className="form form-satir" onSubmit={ara} role="search">
        <label>
          Başlık ya da yazar
          <input
            type="search"
            value={arama}
            maxLength={100}
            onChange={(e) => setArama(e.target.value)}
          />
        </label>
        <label>
          Kategori
          <select value={kategori} onChange={(e) => suz({ kategori: e.target.value })}>
            <option value="">Tümü</option>
            {kategoriler.veri?.map((k) => <option key={k}>{k}</option>)}
          </select>
        </label>
        <button type="submit" className="dugme">
          Ara
        </button>
      </form>

      <HataKutusu mesaj={durum.hata} tekrar={durum.yenile} />
      {durum.yukleniyor && <Yukleniyor />}
      {durum.veri && (
        <>
          {durum.veri.kitaplar.length === 0 ? (
            <BosDurum mesaj="Bu ölçütlere uyan kitap bulunamadı." />
          ) : (
            <ul className="izgara">
              {durum.veri.kitaplar.map((kitap) => (
                <KitapKarti key={kitap.id} kitap={kitap} />
              ))}
            </ul>
          )}
          <Sayfalama
            sayfa={sayfa}
            boyut={SAYFA_BOYUTU}
            toplam={durum.veri.toplam}
            degistir={(yeni) => suz({ sayfa: yeni })}
          />
        </>
      )}
    </>
  );
}
