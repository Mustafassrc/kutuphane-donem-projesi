import type { ReactNode } from 'react';
import { Navigate, useLocation } from 'react-router';
import { useOturum } from '../baglam/OturumBaglami';
import type { Rol } from '../tipler';
import { Yukleniyor } from './Durumlar';

/** Yalnız görünümü düzenler; asıl yetki denetimi sunucudadır. */
export function KorumaliRota({ roller, children }: { roller: Rol[]; children: ReactNode }) {
  const { kullanici, hazirlaniyor } = useOturum();
  const konum = useLocation();

  if (hazirlaniyor) return <Yukleniyor />;
  if (!kullanici) return <Navigate to="/giris" state={{ donus: konum.pathname }} replace />;
  if (!roller.includes(kullanici.rol)) {
    return (
      <p className="kutu kutu-hata" role="alert">
        Bu sayfaya erişim yetkiniz yok.
      </p>
    );
  }
  return children;
}
