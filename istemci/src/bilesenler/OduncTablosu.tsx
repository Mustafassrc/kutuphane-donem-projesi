import type { ReactNode } from 'react';
import { Link } from 'react-router';
import type { Odunc } from '../tipler';
import { tarih } from '../yardimci';

interface OduncTablosuProps {
  oduncler: Odunc[];
  uyeGoster?: boolean;
  islemler: (odunc: Odunc) => ReactNode;
}

export function OduncTablosu({ oduncler, uyeGoster, islemler }: OduncTablosuProps) {
  return (
    <div className="tablo-sarici">
      <table>
        <thead>
          <tr>
            <th scope="col">Kitap</th>
            <th scope="col">Barkod</th>
            {uyeGoster && <th scope="col">Üye</th>}
            <th scope="col">Alış</th>
            <th scope="col">Son iade</th>
            <th scope="col">Durum</th>
            <th scope="col">İşlem</th>
          </tr>
        </thead>
        <tbody>
          {oduncler.map((o) => (
            <tr key={o.id} className={o.gecikmis ? 'gecikmis' : undefined}>
              <td>
                <Link to={`/kitaplar/${o.kitapId}`}>{o.kitapBaslik}</Link>
              </td>
              <td>{o.barkod}</td>
              {uyeGoster && (
                <td>
                  {o.kullaniciAdi} (no: {o.kullaniciId})
                </td>
              )}
              <td>{tarih(o.alisTarihi)}</td>
              <td>{tarih(o.sonIadeTarihi)}</td>
              <td>
                {o.gecikmis ? (
                  <strong className="rozet rozet-tehlike">Gecikmiş</strong>
                ) : o.durum === 'aktif' ? (
                  'Aktif'
                ) : (
                  `İade edildi (${tarih(o.iadeTarihi)})`
                )}
              </td>
              <td>{islemler(o)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
