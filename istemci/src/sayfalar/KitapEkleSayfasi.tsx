import { useNavigate } from 'react-router';
import { kitapEkle } from '../api/kutuphane';
import { HataKutusu } from '../bilesenler/Durumlar';
import { KitapFormu } from '../bilesenler/KitapFormu';
import { useIslem } from '../kancalar/useIslem';

export function KitapEkleSayfasi() {
  const git = useNavigate();
  const islem = useIslem();
  return (
    <>
      <h1>Kitap ekle</h1>
      <p>Kitabı kaydettikten sonra açılan sayfadan nüshalarını ekleyebilirsiniz.</p>
      <HataKutusu mesaj={islem.hata} />
      <KitapFormu
        dugmeMetni="Kitabı ekle"
        bekliyor={islem.bekliyor}
        gonder={(veri) =>
          islem.calistir(async () => {
            const { id } = await kitapEkle(veri);
            git(`/kitaplar/${id}`);
          })
        }
      />
    </>
  );
}
