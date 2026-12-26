import { Link, NavLink, Outlet } from 'react-router';
import { useBildirimler } from '../baglam/BildirimBaglami';
import { useOturum } from '../baglam/OturumBaglami';

export function Yerlesim() {
  const { kullanici, cikis } = useOturum();
  const { bildirimler, kapat } = useBildirimler();

  return (
    <>
      <a className="atla" href="#icerik">
        İçeriğe geç
      </a>
      <header className="ust">
        <div className="ust-ic">
          <Link to="/" className="marka">
            Kampüs Kütüphanesi
          </Link>
          <nav aria-label="Ana menü">
            <NavLink to="/" end>
              Katalog
            </NavLink>
            {kullanici?.rol === 'uye' && <NavLink to="/hesabim">Hesabım</NavLink>}
            {kullanici?.rol === 'kutuphaneci' && (
              <>
                <NavLink to="/kutuphaneci" end>
                  Ödünç paneli
                </NavLink>
                <NavLink to="/kutuphaneci/kitap-ekle">Kitap ekle</NavLink>
              </>
            )}
            {kullanici ? (
              <button type="button" className="baglanti" onClick={cikis}>
                Çıkış ({kullanici.kullaniciAdi})
              </button>
            ) : (
              <>
                <NavLink to="/giris">Giriş</NavLink>
                <NavLink to="/kayit">Kayıt ol</NavLink>
              </>
            )}
          </nav>
        </div>
      </header>

      <div className="bildirimler" aria-live="polite">
        {bildirimler.map((b) => (
          <div key={b.no} className="bildirim">
            <span>
              Sıranız geldi: <Link to={`/kitaplar/${b.kitapId}`}>{b.kitapBaslik}</Link> sizin için
              ayrıldı.
            </span>
            <button type="button" aria-label="Bildirimi kapat" onClick={() => kapat(b.no)}>
              ×
            </button>
          </div>
        ))}
      </div>

      <main id="icerik" className="icerik">
        <Outlet />
      </main>
    </>
  );
}
