import { useState } from 'react';
import { mesajAl } from '../api/istemci';

/** Düğme/form işlemleri için ortak "bekliyor, hata, başarı mesajı" durumu. */
export function useIslem() {
  const [bekliyor, setBekliyor] = useState(false);
  const [hata, setHata] = useState<string | null>(null);
  const [mesaj, setMesaj] = useState<string | null>(null);

  async function calistir(islem: () => Promise<unknown>, basari?: string): Promise<boolean> {
    setBekliyor(true);
    setHata(null);
    setMesaj(null);
    try {
      await islem();
      setMesaj(basari ?? null);
      return true;
    } catch (h) {
      setHata(mesajAl(h));
      return false;
    } finally {
      setBekliyor(false);
    }
  }

  return { bekliyor, hata, mesaj, calistir };
}
