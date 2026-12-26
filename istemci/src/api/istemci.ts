/** fetch sarmalayıcısı: token ekler, hata mesajlarını Türkçeleştirir. */

export const OTURUM_BITTI = 'oturum-bitti';
const TOKEN_ANAHTARI = 'kutuphane-token';

export const tokenOku = () => localStorage.getItem(TOKEN_ANAHTARI);
export const tokenYaz = (token: string) => localStorage.setItem(TOKEN_ANAHTARI, token);
export const tokenSil = () => localStorage.removeItem(TOKEN_ANAHTARI);

export class ApiHatasi extends Error {
  durum: number;

  constructor(durum: number, mesaj: string) {
    super(mesaj);
    this.durum = durum;
  }
}

interface Secenekler {
  metot?: 'GET' | 'POST' | 'PUT' | 'DELETE';
  govde?: unknown;
  form?: Record<string, string>;
  signal?: AbortSignal;
}

function hataMesaji(durum: number, veri: unknown): string {
  const detay = (veri as { detail?: unknown } | null)?.detail;
  if (typeof detay === 'string') return detay;
  if (Array.isArray(detay)) {
    // 422: hangi alanların geçersiz olduğunu söyle.
    const alanlar = detay.map((d: { loc: string[] }) => d.loc[d.loc.length - 1]);
    return `Geçersiz giriş: ${alanlar.join(', ')}`;
  }
  return `İstek başarısız oldu (${durum})`;
}

export async function istekAyrintili<T>(
  yol: string,
  { metot = 'GET', govde, form, signal }: Secenekler = {},
): Promise<{ veri: T; basliklar: Headers }> {
  const basliklar: Record<string, string> = {};
  const token = tokenOku();
  if (token) basliklar.Authorization = `Bearer ${token}`;
  if (govde !== undefined) basliklar['Content-Type'] = 'application/json';

  let cevap: Response;
  try {
    cevap = await fetch(`/api${yol}`, {
      method: metot,
      headers: basliklar,
      body: form ? new URLSearchParams(form) : govde !== undefined ? JSON.stringify(govde) : undefined,
      signal,
    });
  } catch (hata) {
    if (signal?.aborted) throw hata;
    throw new ApiHatasi(0, 'Sunucuya ulaşılamadı');
  }

  const veri = cevap.status === 204 ? undefined : await cevap.json().catch(() => null);
  if (!cevap.ok) {
    if (cevap.status === 401 && token) window.dispatchEvent(new Event(OTURUM_BITTI));
    throw new ApiHatasi(cevap.status, hataMesaji(cevap.status, veri));
  }
  return { veri: veri as T, basliklar: cevap.headers };
}

export async function istek<T>(yol: string, secenekler?: Secenekler): Promise<T> {
  return (await istekAyrintili<T>(yol, secenekler)).veri;
}

export const mesajAl = (hata: unknown) =>
  hata instanceof Error ? hata.message : 'Beklenmeyen bir hata oluştu';
