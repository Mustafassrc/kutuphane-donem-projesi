import { Link, useNavigate, useParams } from 'react-router';
import { kitapGetir, kitapGuncelle, kitapSil, rezerveEt } from '../api/kutuphane';
import { useBildirimler } from '../baglam/BildirimBaglami';
import { useOturum } from '../baglam/OturumBaglami';
import { BasariKutusu, HataKutusu, Yukleniyor } from '../bilesenler/Durumlar';
import { KitapFormu } from '../bilesenler/KitapFormu';
import { NushaTablosu } from '../bilesenler/NushaTablosu';
import { NushaYonetimi } from '../bilesenler/NushaYonetimi';
import { useIslem } from '../kancalar/useIslem';
import { useYukle } from '../kancalar/useYukle';

export function KitapDetaySayfasi() {
  const id = Number(useParams().id);
  const { kullanici } = useOturum();
  const { sayac } = useBildirimler();
  const git = useNavigate();
  const islem = useIslem();
  const durum = useYukle((signal) => kitapGetir(id, signal), [id, sayac]);
  const kitap = durum.veri;

  if (!kitap) {
    return durum.yukleniyor ? (
      <Yukleniyor />
    ) : (
      <HataKutusu mesaj={durum.hata} tekrar={durum.yenile} />
    );
  }

  async function sil() {
    if (!confirm('Kitap, nüshaları ve ödünç geçmişiyle birlikte silinsin mi?')) return;
    if (await islem.calistir(() => kitapSil(id))) git('/');
  }

  return (
    <article>
      <p>
        <Link to="/">‹ Kataloğa dön</Link>
      </p>
      <h1>{kitap.baslik}</h1>
      <dl className="bilgi">
        <dt>Yazar</dt>
        <dd>{kitap.yazar}</dd>
        <dt>Yayın yılı</dt>
        <dd>{kitap.yayinYili}</dd>
        <dt>Kategori</dt>
        <dd>{kitap.kategori}</dd>
        <dt>ISBN</dt>
        <dd>{kitap.isbn}</dd>
        <dt>Rafta</dt>
        <dd>
          {kitap.raftaSayisi} / {kitap.nushaSayisi} nüsha
        </dd>
      </dl>

      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={islem.mesaj} />

      {kitap.raftaSayisi === 0 && kitap.nushalar.some((n) => n.durum === 'oduncte') && (
        <>
          {!kullanici && (
            <p>
              Rezervasyon için <Link to="/giris">giriş yapın</Link>.
            </p>
          )}
          {kullanici?.rol === 'uye' && (
            <button
              type="button"
              className="dugme"
              disabled={islem.bekliyor || islem.mesaj !== null}
              onClick={() => islem.calistir(() => rezerveEt(id), 'Rezervasyonunuz alındı')}
            >
              Rezerve et
            </button>
          )}
        </>
      )}

      <h2>Nüshalar</h2>
      {kullanici?.rol === 'kutuphaneci' ? (
        <>
          <NushaYonetimi kitapId={id} nushalar={kitap.nushalar} degisti={durum.yenile} />
          <h2>Kitap bilgilerini düzenle</h2>
          <KitapFormu
            key={kitap.id}
            ilk={kitap}
            dugmeMetni="Kaydet"
            bekliyor={islem.bekliyor}
            gonder={async (veri) => {
              if (await islem.calistir(() => kitapGuncelle(id, veri), 'Kitap güncellendi')) {
                durum.yenile();
              }
            }}
          />
          <p>
            <button type="button" className="dugme dugme-tehlike" onClick={sil}>
              Kitabı sil
            </button>
          </p>
        </>
      ) : (
        <NushaTablosu nushalar={kitap.nushalar} />
      )}
    </article>
  );
}
