import { Link, Route, Routes } from 'react-router';
import { KorumaliRota } from './bilesenler/KorumaliRota';
import { Yerlesim } from './bilesenler/Yerlesim';
import { GirisSayfasi } from './sayfalar/GirisSayfasi';
import { HesabimSayfasi } from './sayfalar/HesabimSayfasi';
import { KatalogSayfasi } from './sayfalar/KatalogSayfasi';
import { KayitSayfasi } from './sayfalar/KayitSayfasi';
import { KitapDetaySayfasi } from './sayfalar/KitapDetaySayfasi';
import { KitapEkleSayfasi } from './sayfalar/KitapEkleSayfasi';
import { KutuphaneciPaneli } from './sayfalar/KutuphaneciPaneli';

export function App() {
  return (
    <Routes>
      <Route element={<Yerlesim />}>
        <Route index element={<KatalogSayfasi />} />
        <Route path="kitaplar/:id" element={<KitapDetaySayfasi />} />
        <Route path="giris" element={<GirisSayfasi />} />
        <Route path="kayit" element={<KayitSayfasi />} />
        <Route
          path="hesabim"
          element={
            <KorumaliRota roller={['uye']}>
              <HesabimSayfasi />
            </KorumaliRota>
          }
        />
        <Route
          path="kutuphaneci"
          element={
            <KorumaliRota roller={['kutuphaneci']}>
              <KutuphaneciPaneli />
            </KorumaliRota>
          }
        />
        <Route
          path="kutuphaneci/kitap-ekle"
          element={
            <KorumaliRota roller={['kutuphaneci']}>
              <KitapEkleSayfasi />
            </KorumaliRota>
          }
        />
        <Route
          path="*"
          element={
            <p>
              Sayfa bulunamadı. <Link to="/">Kataloğa dön</Link>
            </p>
          }
        />
      </Route>
    </Routes>
  );
}
