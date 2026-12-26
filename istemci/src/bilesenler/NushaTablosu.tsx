import type { ReactNode } from 'react';
import type { Nusha, NushaDurumu } from '../tipler';
import { BosDurum } from './Durumlar';

const DURUM_ADI: Record<NushaDurumu, string> = {
  rafta: 'Rafta',
  oduncte: 'Ödünçte',
  kayip: 'Kayıp',
};

export function NushaTablosu({
  nushalar,
  islemler,
}: {
  nushalar: Nusha[];
  islemler?: (nusha: Nusha) => ReactNode;
}) {
  if (nushalar.length === 0) return <BosDurum mesaj="Bu kitabın henüz nüshası yok." />;
  return (
    <div className="tablo-sarici">
      <table>
        <thead>
          <tr>
            <th scope="col">Barkod</th>
            <th scope="col">Durum</th>
            {islemler && <th scope="col">İşlem</th>}
          </tr>
        </thead>
        <tbody>
          {nushalar.map((nusha) => (
            <tr key={nusha.id}>
              <td>{nusha.barkod}</td>
              <td>{DURUM_ADI[nusha.durum]}</td>
              {islemler && <td>{islemler(nusha)}</td>}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
