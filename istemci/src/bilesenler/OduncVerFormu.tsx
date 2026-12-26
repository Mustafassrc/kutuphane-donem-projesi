import { useState, type FormEvent } from 'react';
import { nushaBarkodla, oduncVer } from '../api/kutuphane';
import { useIslem } from '../kancalar/useIslem';
import { tarih } from '../yardimci';
import { BasariKutusu, HataKutusu } from './Durumlar';

export function OduncVerFormu({ degisti }: { degisti: () => void }) {
  const [barkod, setBarkod] = useState('');
  const [uyeNo, setUyeNo] = useState('');
  const [sonuc, setSonuc] = useState<string | null>(null);
  const islem = useIslem();

  async function gonder(e: FormEvent) {
    e.preventDefault();
    setSonuc(null);
    const oldu = await islem.calistir(async () => {
      const nusha = await nushaBarkodla(barkod.trim());
      const odunc = await oduncVer(nusha.id, Number(uyeNo));
      setSonuc(
        `"${odunc.kitapBaslik}" ${odunc.kullaniciAdi} adlı üyeye verildi. ` +
          `Son iade: ${tarih(odunc.sonIadeTarihi)}`,
      );
    });
    if (oldu) {
      setBarkod('');
      degisti();
    }
  }

  return (
    <form className="form" onSubmit={gonder} aria-labelledby="odunc-ver-baslik">
      <h2 id="odunc-ver-baslik">Ödünç ver</h2>
      <HataKutusu mesaj={islem.hata} />
      <BasariKutusu mesaj={sonuc} />
      <label>
        Barkod
        <input value={barkod} onChange={(e) => setBarkod(e.target.value)} required />
      </label>
      <label>
        Üye numarası
        <input
          type="number"
          min={1}
          value={uyeNo}
          onChange={(e) => setUyeNo(e.target.value)}
          required
        />
      </label>
      <button type="submit" className="dugme" disabled={islem.bekliyor}>
        Ödünç ver
      </button>
    </form>
  );
}
