import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { tokenOku } from '../api/istemci';
import { useOturum } from './OturumBaglami';

export interface Bildirim {
  no: number;
  kitapId: number;
  kitapBaslik: string;
}

interface Bildirimler {
  bildirimler: Bildirim[];
  /** Her yeni bildirimde artar; sayfalar verisini yenilemek için izler. */
  sayac: number;
  kapat: (no: number) => void;
}

const BildirimBaglami = createContext<Bildirimler | null>(null);

export function BildirimSaglayici({ children }: { children: ReactNode }) {
  const { kullanici } = useOturum();
  const [bildirimler, setBildirimler] = useState<Bildirim[]>([]);
  const [sayac, setSayac] = useState(0);
  const uyeId = kullanici?.rol === 'uye' ? kullanici.id : null;

  useEffect(() => {
    setBildirimler([]);
    if (uyeId === null) return;
    let soket: WebSocket;
    let zamanlayici: number | undefined;
    let kapandi = false;
    let no = 0;

    function baglan() {
      const protokol = location.protocol === 'https:' ? 'wss' : 'ws';
      soket = new WebSocket(`${protokol}://${location.host}/ws/bildirimler`);
      soket.onopen = () => soket.send(JSON.stringify({ token: tokenOku() }));
      soket.onmessage = (olay) => {
        const veri = JSON.parse(olay.data);
        if (veri.tur !== 'rezervasyon_hazir') return;
        no += 1;
        setBildirimler((liste) => [
          ...liste,
          { no, kitapId: veri.kitapId, kitapBaslik: veri.kitapBaslik },
        ]);
        setSayac((s) => s + 1);
      };
      soket.onclose = (olay) => {
        // 1008: token reddedildi, yeniden deneme.
        if (!kapandi && olay.code !== 1008) zamanlayici = window.setTimeout(baglan, 3000);
      };
    }

    baglan();
    return () => {
      kapandi = true;
      window.clearTimeout(zamanlayici);
      soket.close();
    };
  }, [uyeId]);

  const kapat = (no: number) => setBildirimler((liste) => liste.filter((b) => b.no !== no));

  return <BildirimBaglami value={{ bildirimler, sayac, kapat }}>{children}</BildirimBaglami>;
}

export function useBildirimler(): Bildirimler {
  const deger = useContext(BildirimBaglami);
  if (!deger) throw new Error('useBildirimler, BildirimSaglayici içinde kullanılmalı');
  return deger;
}
