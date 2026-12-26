// Sunucudaki Pydantic çıktı modellerinin karşılıkları (camelCase).

export type Rol = 'uye' | 'kutuphaneci';

export interface Kullanici {
  id: number;
  kullaniciAdi: string;
  rol: Rol;
}

export interface KitapGirdi {
  baslik: string;
  yazar: string;
  isbn: string;
  yayinYili: number;
  kategori: string;
}

export interface Kitap extends KitapGirdi {
  id: number;
}

export interface KitapOzet extends Kitap {
  nushaSayisi: number;
  raftaSayisi: number;
}

export type NushaDurumu = 'rafta' | 'oduncte' | 'kayip';

export interface Nusha {
  id: number;
  kitapId: number;
  barkod: string;
  durum: NushaDurumu;
}

export interface KitapDetay extends KitapOzet {
  nushalar: Nusha[];
}

export interface Odunc {
  id: number;
  nushaId: number;
  kullaniciId: number;
  alisTarihi: string;
  sonIadeTarihi: string;
  iadeTarihi: string | null;
  durum: 'aktif' | 'iade_edildi';
  uzatildi: boolean;
  gecikmis: boolean;
  kitapId: number;
  kitapBaslik: string;
  barkod: string;
  kullaniciAdi: string;
}

export interface Rezervasyon {
  id: number;
  kitapId: number;
  olusturmaZamani: string;
  durum: 'bekliyor' | 'hazir' | 'iptal' | 'tamamlandi';
  kitapBaslik: string;
}
