import { useCallback, useEffect, useState } from 'react';
import { mesajAl } from '../api/istemci';

/**
 * Veri çeker; yükleme ve hata durumunu tutar. Bağımlılıklar değişince eski istek iptal edilir,
 * yenileme sırasında eldeki veri ekranda kalır.
 */
export function useYukle<T>(
  getir: (signal: AbortSignal) => Promise<T>,
  bagimliliklar: readonly unknown[],
) {
  const [durum, setDurum] = useState<{ veri: T | null; hata: string | null; yukleniyor: boolean }>({
    veri: null,
    hata: null,
    yukleniyor: true,
  });
  const [surum, setSurum] = useState(0);

  useEffect(() => {
    const denetleyici = new AbortController();
    setDurum((d) => ({ ...d, hata: null, yukleniyor: true }));
    getir(denetleyici.signal)
      .then((veri) => {
        if (!denetleyici.signal.aborted) setDurum({ veri, hata: null, yukleniyor: false });
      })
      .catch((hata) => {
        if (!denetleyici.signal.aborted) {
          setDurum({ veri: null, hata: mesajAl(hata), yukleniyor: false });
        }
      });
    return () => denetleyici.abort();
  }, [...bagimliliklar, surum]);

  const yenile = useCallback(() => setSurum((s) => s + 1), []);
  return { ...durum, yenile };
}
