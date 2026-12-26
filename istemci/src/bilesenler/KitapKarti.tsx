import { Link } from 'react-router';
import type { KitapOzet } from '../tipler';

export function KitapKarti({ kitap }: { kitap: KitapOzet }) {
  const varMi = kitap.raftaSayisi > 0;
  return (
    <li className="kart">
      <span className="kart-kategori">{kitap.kategori}</span>
      <h2>
        <Link to={`/kitaplar/${kitap.id}`}>{kitap.baslik}</Link>
      </h2>
      <p>
        {kitap.yazar} · {kitap.yayinYili}
      </p>
      <span className={`rozet ${varMi ? 'rozet-iyi' : 'rozet-uyari'}`}>
        {varMi ? `Rafta ${kitap.raftaSayisi} nüsha` : 'Rafta nüsha yok'}
      </span>
    </li>
  );
}
