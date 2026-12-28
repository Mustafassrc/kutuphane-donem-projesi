# Kampüs Kütüphanesi Ödünç ve Rezervasyon Sistemi

Web Programlama (IST4017) dönem projesi, Proje 1. Ziyaretçiler katalogda arama yapar, üyeler
rezervasyon yapıp ödünçlerini izler, kütüphaneci ödünç verir, iade alır ve gecikmeleri takip eder.

**Yığın:** React 19 + TypeScript + Vite + react-router · FastAPI + SQLAlchemy 2 + SQLite ·
bcrypt + PyJWT

## Kurulum

Gerekenler: Python 3.12, Node.js 22 ya da 24, npm.

### Sunucu

```bash
cd sunucu
python3.12 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # çıkan değeri .env'deki SECRET_KEY'e yazın
python -m app.tohum                # örnek veri
uvicorn app.main:app --reload      # http://127.0.0.1:8000  (API belgesi: /docs)
```

### İstemci (ikinci bir terminalde)

```bash
cd istemci
npm install
npm run dev                        # http://localhost:5173
```

### Tek komutla (macOS/Linux, kurulumdan sonra)

```bash
./baslat.sh                        # ikisini birlikte başlatır, Ctrl+C ile durur
```

## Deneme hesapları

| Rol | Kullanıcı adı | Şifre | Üye no |
|---|---|---|---|
| Kütüphaneci | `kutuphaneci` | `Kutuphane123!` | – |
| Üye (gecikmiş ödüncü ve rezervasyonu var) | `ayse` | `Uye12345!` | 2 |
| Üye | `mehmet` | `Uye12345!` | 3 |
| Üye (gecikmiş ödüncü var) | `zeynep` | `Uye12345!` | 4 |

Kayıt ekranından açılan hesaplar her zaman **üye** olur; kütüphaneci yalnız tohum verisiyle oluşur.
Veriyi baştan yüklemek için: `python -m app.tohum --sifirla`

## Testler

```bash
cd sunucu && pytest                              # 41 test
cd istemci && npx tsc --noEmit && npm run build
```

## Uç noktalar

| Metot | Yol | Erişim |
|---|---|---|
| POST | `/auth/kayit`, `/auth/token` | Herkes |
| GET | `/auth/ben` | Giriş yapan |
| GET | `/kitaplar?kategori=&q=&sayfa=&boyut=` | Herkes |
| GET | `/kitaplar/kategoriler`, `/kitaplar/{id}` | Herkes |
| POST, PUT, DELETE | `/kitaplar`, `/kitaplar/{id}` | Kütüphaneci |
| POST | `/kitaplar/{id}/nushalar` | Kütüphaneci |
| PUT, DELETE | `/nushalar/{id}` | Kütüphaneci |
| GET | `/nushalar/barkod/{barkod}` | Kütüphaneci |
| POST | `/oduncler`, `/oduncler/{id}/iade` | Kütüphaneci |
| GET | `/oduncler?gecikmis=&barkod=&sayfa=&boyut=` | Kütüphaneci |
| GET | `/oduncler/benim` | Üye |
| POST | `/oduncler/{id}/uzat` | Ödüncün sahibi ya da kütüphaneci |
| POST | `/rezervasyonlar` | Üye |
| GET | `/rezervasyonlar/benim` | Üye |
| DELETE | `/rezervasyonlar/{id}` | Sahibi (204), başkası 403 |
| WS | `/ws/bildirimler` | Giriş yapan (token ilk mesajda) |

Ön yüz bu yolları `/api` önekiyle çağırır; Vite (ya da nginx) öneki atıp sunucuya iletir.

## Ek puan maddeleri ve nasıl denenir

**E1 — Canlı bildirim (WebSocket).** İki ayrı tarayıcı penceresi açın (biri gizli pencere).
Birinde `ayse`, diğerinde `kutuphaneci` ile girin. Kütüphaneci panelinde **İade al** formuna
`KTU-001-1` yazın. Ayşe'nin açık sekmesine sayfa yenilemeden "Sıranız geldi" bildirimi düşer.

**E2 — docker compose.**

```bash
cp .env.example .env               # SECRET_KEY değerini doldurun
docker compose up --build -d
docker compose exec sunucu python -m app.tohum
# http://localhost:8080
```

**E3 — Güvenlik sertleştirme.** `ayse` için 5 kez yanlış şifre girin; 6. denemede 429 döner.
`curl -i http://127.0.0.1:8000/kitaplar` ile güvenlik başlıkları görülür. Arama metni en çok
100 karakterdir. Tehdit modeli: [docs/tehdit-modeli.md](docs/tehdit-modeli.md)

**E4 — Metin araması.** Katalogda `ince` yazın: "İnce Memed" bulunur (Türkçe harf duyarlı).

**E5 — Süre uzatma.** `ayse` → Hesabım → "Lineer Cebir" → **7 gün uzat**. İkinci kez, gecikmiş
ödünçte ya da sırada bekleyen varken uzatılamaz.

## Bilinen eksikler

- Canlı bildirim bağlantıları ve giriş sınırlayıcı bellekte tutulur; tek sunucu süreciyle çalışır,
  yeniden başlatınca sıfırlanır.
- Raftaki nüsha sıradaki üyeye ayrılmışsa üçüncü bir üye o kitabı ne alabilir ne de rezerve
  edebilir (Z6: rafta nüsha varken rezervasyon 409).
- Veritabanı taşıma (migration) aracı yok; model değişirse `.db` dosyası silinmeli.
- Kitap ya da nüsha silinirse ona ait ödünç geçmişi de silinir (ödünçteyken silinemez).
- Token `localStorage`'da tutulur (bkz. tehdit modeli). Şifre sıfırlama yoktur.
