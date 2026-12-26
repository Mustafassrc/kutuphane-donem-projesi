import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { OTURUM_BITTI, tokenOku, tokenSil, tokenYaz } from '../api/istemci';
import { benKimim, girisYap } from '../api/kutuphane';
import type { Kullanici } from '../tipler';

interface Oturum {
  kullanici: Kullanici | null;
  hazirlaniyor: boolean;
  giris: (kullaniciAdi: string, sifre: string) => Promise<Kullanici>;
  cikis: () => void;
}

const OturumBaglami = createContext<Oturum | null>(null);

export function OturumSaglayici({ children }: { children: ReactNode }) {
  const [kullanici, setKullanici] = useState<Kullanici | null>(null);
  const [hazirlaniyor, setHazirlaniyor] = useState(() => tokenOku() !== null);

  function cikis() {
    tokenSil();
    setKullanici(null);
  }

  // Sayfa yenilenince saklanan token ile oturum geri yüklenir.
  useEffect(() => {
    if (tokenOku()) {
      benKimim()
        .then(setKullanici)
        .catch(() => undefined)
        .finally(() => setHazirlaniyor(false));
    }
    window.addEventListener(OTURUM_BITTI, cikis);
    return () => window.removeEventListener(OTURUM_BITTI, cikis);
  }, []);

  async function giris(kullaniciAdi: string, sifre: string) {
    const { access_token } = await girisYap(kullaniciAdi, sifre);
    tokenYaz(access_token);
    const ben = await benKimim();
    setKullanici(ben);
    return ben;
  }

  return <OturumBaglami value={{ kullanici, hazirlaniyor, giris, cikis }}>{children}</OturumBaglami>;
}

export function useOturum(): Oturum {
  const oturum = useContext(OturumBaglami);
  if (!oturum) throw new Error('useOturum, OturumSaglayici içinde kullanılmalı');
  return oturum;
}
