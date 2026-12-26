/** Sunucu uç noktalarının her biri için bir fonksiyon. */
import type {
  KitapDetay,
  KitapGirdi,
  KitapOzet,
  Kullanici,
  Nusha,
  Odunc,
  Rezervasyon,
} from '../tipler';
import { istek, istekAyrintili } from './istemci';

export const SAYFA_BOYUTU = 12;

// Kimlik
export const girisYap = (kullaniciAdi: string, sifre: string) =>
  istek<{ access_token: string }>('/auth/token', {
    metot: 'POST',
    form: { username: kullaniciAdi, password: sifre },
  });
export const kayitOl = (kullaniciAdi: string, sifre: string) =>
  istek<Kullanici>('/auth/kayit', { metot: 'POST', govde: { kullaniciAdi, sifre } });
export const benKimim = () => istek<Kullanici>('/auth/ben');

// Katalog
export async function kitaplariGetir(
  suzgec: { kategori: string; q: string; sayfa: number },
  signal?: AbortSignal,
) {
  // URLSearchParams "&" gibi karakterleri doğru kodlar.
  const sorgu = new URLSearchParams({ sayfa: String(suzgec.sayfa), boyut: String(SAYFA_BOYUTU) });
  if (suzgec.kategori) sorgu.set('kategori', suzgec.kategori);
  if (suzgec.q) sorgu.set('q', suzgec.q);
  const { veri, basliklar } = await istekAyrintili<KitapOzet[]>(`/kitaplar?${sorgu}`, { signal });
  return { kitaplar: veri, toplam: Number(basliklar.get('X-Toplam-Kayit') ?? veri.length) };
}
export const kategorileriGetir = (signal?: AbortSignal) =>
  istek<string[]>('/kitaplar/kategoriler', { signal });
export const kitapGetir = (id: number, signal?: AbortSignal) =>
  istek<KitapDetay>(`/kitaplar/${id}`, { signal });
export const kitapEkle = (govde: KitapGirdi) =>
  istek<{ id: number }>('/kitaplar', { metot: 'POST', govde });
export const kitapGuncelle = (id: number, govde: KitapGirdi) =>
  istek<void>(`/kitaplar/${id}`, { metot: 'PUT', govde });
export const kitapSil = (id: number) => istek<void>(`/kitaplar/${id}`, { metot: 'DELETE' });
export const nushaEkle = (kitapId: number, barkod: string) =>
  istek<Nusha>(`/kitaplar/${kitapId}/nushalar`, { metot: 'POST', govde: { barkod } });
export const nushaGuncelle = (nusha: Nusha, durum: 'rafta' | 'kayip') =>
  istek<Nusha>(`/nushalar/${nusha.id}`, {
    metot: 'PUT',
    govde: { barkod: nusha.barkod, durum },
  });
export const nushaSil = (id: number) => istek<void>(`/nushalar/${id}`, { metot: 'DELETE' });
export const nushaBarkodla = (barkod: string) =>
  istek<Nusha & { kitapBaslik: string }>(`/nushalar/barkod/${encodeURIComponent(barkod)}`);

// Ödünç
export const oduncVer = (nushaId: number, kullaniciId: number) =>
  istek<Odunc>('/oduncler', { metot: 'POST', govde: { nushaId, kullaniciId } });
export const iadeAl = (oduncId: number) =>
  istek<Odunc>(`/oduncler/${oduncId}/iade`, { metot: 'POST' });
export const sureUzat = (oduncId: number) =>
  istek<Odunc>(`/oduncler/${oduncId}/uzat`, { metot: 'POST' });
export async function oduncleriGetir(gecikmis: boolean, sayfa: number, signal?: AbortSignal) {
  const sorgu = new URLSearchParams({ gecikmis: String(gecikmis), sayfa: String(sayfa) });
  const { veri, basliklar } = await istekAyrintili<Odunc[]>(`/oduncler?${sorgu}`, { signal });
  return { oduncler: veri, toplam: Number(basliklar.get('X-Toplam-Kayit') ?? veri.length) };
}
export const barkodunOduncu = (barkod: string) =>
  istek<Odunc[]>(`/oduncler?${new URLSearchParams({ barkod })}`);
export const oduncleriminiGetir = (signal?: AbortSignal) =>
  istek<Odunc[]>('/oduncler/benim', { signal });

// Rezervasyon
export const rezerveEt = (kitapId: number) =>
  istek<Rezervasyon>('/rezervasyonlar', { metot: 'POST', govde: { kitapId } });
export const rezervasyonIptal = (id: number) =>
  istek<void>(`/rezervasyonlar/${id}`, { metot: 'DELETE' });
export const rezervasyonlarimiGetir = (signal?: AbortSignal) =>
  istek<Rezervasyon[]>('/rezervasyonlar/benim', { signal });
