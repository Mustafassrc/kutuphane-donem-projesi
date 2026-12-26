import { useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router';
import { kayitOl } from '../api/kutuphane';
import { useOturum } from '../baglam/OturumBaglami';
import { HataKutusu } from '../bilesenler/Durumlar';
import { useIslem } from '../kancalar/useIslem';

export function KayitSayfasi() {
  const { giris } = useOturum();
  const git = useNavigate();
  const islem = useIslem();
  const [kullaniciAdi, setKullaniciAdi] = useState('');
  const [sifre, setSifre] = useState('');
  const [tekrar, setTekrar] = useState('');
  const uyusmuyor = tekrar !== '' && sifre !== tekrar;

  function gonder(e: FormEvent) {
    e.preventDefault();
    if (sifre !== tekrar) return;
    void islem.calistir(async () => {
      await kayitOl(kullaniciAdi, sifre);
      await giris(kullaniciAdi, sifre);
      git('/', { replace: true });
    });
  }

  return (
    <div className="dar">
      <h1>Kayıt ol</h1>
      <HataKutusu mesaj={islem.hata} />
      <form className="form" onSubmit={gonder}>
        <label>
          Kullanıcı adı
          <input
            value={kullaniciAdi}
            onChange={(e) => setKullaniciAdi(e.target.value)}
            autoComplete="username"
            required
            minLength={3}
            maxLength={30}
            pattern="[A-Za-z0-9_.]+"
          />
          <small>3–30 karakter: İngilizce harf, rakam, nokta, alt çizgi.</small>
        </label>
        <label>
          Şifre
          <input
            type="password"
            value={sifre}
            onChange={(e) => setSifre(e.target.value)}
            autoComplete="new-password"
            required
            minLength={8}
            maxLength={72}
          />
          <small>En az 8 karakter.</small>
        </label>
        <label>
          Şifre (tekrar)
          <input
            type="password"
            value={tekrar}
            onChange={(e) => setTekrar(e.target.value)}
            autoComplete="new-password"
            aria-invalid={uyusmuyor}
            required
          />
          {uyusmuyor && <small className="alan-hatasi">Şifreler uyuşmuyor.</small>}
        </label>
        <button type="submit" className="dugme" disabled={islem.bekliyor}>
          Kayıt ol
        </button>
      </form>
    </div>
  );
}
