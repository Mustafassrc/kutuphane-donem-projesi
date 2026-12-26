import { useState, type FormEvent } from 'react';
import { Link, useLocation, useNavigate } from 'react-router';
import { useOturum } from '../baglam/OturumBaglami';
import { HataKutusu } from '../bilesenler/Durumlar';
import { useIslem } from '../kancalar/useIslem';

export function GirisSayfasi() {
  const { giris } = useOturum();
  const git = useNavigate();
  const konum = useLocation();
  const islem = useIslem();
  const [kullaniciAdi, setKullaniciAdi] = useState('');
  const [sifre, setSifre] = useState('');

  function gonder(e: FormEvent) {
    e.preventDefault();
    void islem.calistir(async () => {
      const kullanici = await giris(kullaniciAdi, sifre);
      const varsayilan = kullanici.rol === 'kutuphaneci' ? '/kutuphaneci' : '/';
      git((konum.state as { donus?: string } | null)?.donus ?? varsayilan, { replace: true });
    });
  }

  return (
    <div className="dar">
      <h1>Giriş</h1>
      <HataKutusu mesaj={islem.hata} />
      <form className="form" onSubmit={gonder}>
        <label>
          Kullanıcı adı
          <input
            value={kullaniciAdi}
            onChange={(e) => setKullaniciAdi(e.target.value)}
            autoComplete="username"
            required
          />
        </label>
        <label>
          Şifre
          <input
            type="password"
            value={sifre}
            onChange={(e) => setSifre(e.target.value)}
            autoComplete="current-password"
            required
          />
        </label>
        <button type="submit" className="dugme" disabled={islem.bekliyor}>
          Giriş yap
        </button>
      </form>
      <p>
        Hesabınız yok mu? <Link to="/kayit">Kayıt olun</Link>
      </p>
    </div>
  );
}
