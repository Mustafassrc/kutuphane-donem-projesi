import { useState, type FormEvent } from 'react';
import { nushaEkle, nushaGuncelle, nushaSil } from '../api/kutuphane';
import { useIslem } from '../kancalar/useIslem';
import type { Nusha } from '../tipler';
import { BasariKutusu, HataKutusu } from './Durumlar';
import { NushaTablosu } from './NushaTablosu';

interface NushaYonetimiProps {
  kitapId: number;
  nushalar: Nusha[];
  degisti: () => void;
}

export function NushaYonetimi({ kitapId, nushalar, degisti }: NushaYonetimiProps) {
  const [barkod, setBarkod] = useState('');
  const islem = useIslem();

  async function yap(istek: () => Promise<unknown>, mesaj: string) {
    const oldu = await islem.calistir(istek, mesaj);
    if (oldu) degisti();
    return oldu;
  }

  async function ekle(e: FormEvent) {
    e.preventDefault();
    if (await yap(() => nushaEkle(kitapId, barkod), 'Nüsha eklendi')) setBarkod('');
  }

  return (
    <>
      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={islem.mesaj} />
      <NushaTablosu
        nushalar={nushalar}
        islemler={(nusha) =>
          nusha.durum !== 'oduncte' && (
            <div className="dugmeler">
              <button
                type="button"
                className="dugme dugme-ikincil"
                disabled={islem.bekliyor}
                onClick={() =>
                  yap(
                    () => nushaGuncelle(nusha, nusha.durum === 'rafta' ? 'kayip' : 'rafta'),
                    'Nüsha güncellendi',
                  )
                }
              >
                {nusha.durum === 'rafta' ? 'Kayıp işaretle' : 'Rafa al'}
              </button>
              <button
                type="button"
                className="dugme dugme-tehlike"
                disabled={islem.bekliyor}
                onClick={() => {
                  if (confirm(`${nusha.barkod} silinsin mi? Ödünç geçmişi de silinir.`)) {
                    void yap(() => nushaSil(nusha.id), 'Nüsha silindi');
                  }
                }}
              >
                Sil
              </button>
            </div>
          )
        }
      />
      <form className="form form-satir" onSubmit={ekle}>
        <label>
          Yeni nüsha barkodu
          <input
            value={barkod}
            onChange={(e) => setBarkod(e.target.value)}
            required
            minLength={3}
            maxLength={30}
          />
        </label>
        <button type="submit" className="dugme" disabled={islem.bekliyor}>
          Nüsha ekle
        </button>
      </form>
    </>
  );
}
