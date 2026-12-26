import { useState, type FormEvent } from 'react';
import type { KitapGirdi } from '../tipler';

interface KitapFormuProps {
  ilk?: KitapGirdi;
  dugmeMetni: string;
  bekliyor: boolean;
  gonder: (veri: KitapGirdi) => void;
}

export function KitapFormu({ ilk, dugmeMetni, bekliyor, gonder }: KitapFormuProps) {
  const [alanlar, setAlanlar] = useState({
    baslik: ilk?.baslik ?? '',
    yazar: ilk?.yazar ?? '',
    isbn: ilk?.isbn ?? '',
    yayinYili: ilk ? String(ilk.yayinYili) : '',
    kategori: ilk?.kategori ?? '',
  });

  const bagla = (ad: keyof typeof alanlar) => ({
    value: alanlar[ad],
    required: true,
    onChange: (e: { target: { value: string } }) =>
      setAlanlar((a) => ({ ...a, [ad]: e.target.value })),
  });

  function gonderildi(e: FormEvent) {
    e.preventDefault();
    gonder({ ...alanlar, yayinYili: Number(alanlar.yayinYili) });
  }

  return (
    <form className="form" onSubmit={gonderildi}>
      <label>
        Başlık
        <input {...bagla('baslik')} maxLength={200} />
      </label>
      <label>
        Yazar
        <input {...bagla('yazar')} maxLength={120} />
      </label>
      <label>
        ISBN
        <input {...bagla('isbn')} minLength={10} maxLength={17} />
      </label>
      <label>
        Yayın yılı
        <input {...bagla('yayinYili')} type="number" min={1450} max={2100} />
      </label>
      <label>
        Kategori
        <input {...bagla('kategori')} maxLength={50} />
      </label>
      <button type="submit" className="dugme" disabled={bekliyor}>
        {dugmeMetni}
      </button>
    </form>
  );
}
