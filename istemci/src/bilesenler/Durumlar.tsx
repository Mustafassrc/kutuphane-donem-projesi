/** Yükleme, hata, boş liste ve başarı durumları için ortak bileşenler. */

export const Yukleniyor = () => (
  <p className="durum" role="status">
    Yükleniyor…
  </p>
);

export function HataKutusu({ mesaj, tekrar }: { mesaj: string | null; tekrar?: () => void }) {
  if (!mesaj) return null;
  return (
    <div className="kutu kutu-hata" role="alert">
      <span>{mesaj}</span>
      {tekrar && (
        <button type="button" className="dugme dugme-ikincil" onClick={tekrar}>
          Tekrar dene
        </button>
      )}
    </div>
  );
}

export function BasariKutusu({ mesaj }: { mesaj: string | null }) {
  if (!mesaj) return null;
  return (
    <div className="kutu kutu-basari" role="status">
      {mesaj}
    </div>
  );
}

export const BosDurum = ({ mesaj }: { mesaj: string }) => <p className="durum">{mesaj}</p>;
