interface SayfalamaProps {
  sayfa: number;
  toplam: number;
  boyut: number;
  degistir: (sayfa: number) => void;
}

export function Sayfalama({ sayfa, toplam, boyut, degistir }: SayfalamaProps) {
  const sonSayfa = Math.max(1, Math.ceil(toplam / boyut));
  if (sonSayfa === 1 && sayfa === 1) return null;
  return (
    <nav className="sayfalama" aria-label="Sayfalama">
      <button
        type="button"
        className="dugme dugme-ikincil"
        disabled={sayfa <= 1}
        onClick={() => degistir(sayfa - 1)}
      >
        ‹ Önceki
      </button>
      <span>
        Sayfa {sayfa} / {sonSayfa}
      </span>
      <button
        type="button"
        className="dugme dugme-ikincil"
        disabled={sayfa >= sonSayfa}
        onClick={() => degistir(sayfa + 1)}
      >
        Sonraki ›
      </button>
    </nav>
  );
}
