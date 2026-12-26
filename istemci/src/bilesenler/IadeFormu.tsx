import { useState, type FormEvent } from 'react';
import { ApiHatasi } from '../api/istemci';
import { barkodunOduncu, iadeAl } from '../api/kutuphane';
import { useIslem } from '../kancalar/useIslem';
import { BasariKutusu, HataKutusu } from './Durumlar';

export function IadeFormu({ degisti }: { degisti: () => void }) {
  const [barkod, setBarkod] = useState('');
  const [sonuc, setSonuc] = useState<string | null>(null);
  const islem = useIslem();

  async function gonder(e: FormEvent) {
    e.preventDefault();
    setSonuc(null);
    const oldu = await islem.calistir(async () => {
      const [odunc] = await barkodunOduncu(barkod.trim());
      if (!odunc) throw new ApiHatasi(404, 'Bu barkodun aktif ödüncü yok');
      await iadeAl(odunc.id);
      setSonuc(`"${odunc.kitapBaslik}" ${odunc.kullaniciAdi} adlı üyeden iade alındı.`);
    });
    if (oldu) {
      setBarkod('');
      degisti();
    }
  }

  return (
    <form className="form" onSubmit={gonder} aria-labelledby="iade-baslik">
      <h2 id="iade-baslik">İade al</h2>
      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={sonuc} />
      <label>
        Barkod
        <input value={barkod} onChange={(e) => setBarkod(e.target.value)} required />
      </label>
      <button type="submit" className="dugme" disabled={islem.bekliyor}>
        İade al
      </button>
    </form>
  );
}
