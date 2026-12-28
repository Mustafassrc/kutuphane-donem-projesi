# Tasarım kararları

## 1. "Bir nüsha, tek aktif ödünç" iki katmanda korunur
Uygulama kodu nüshanın rafta olduğunu denetler ve anlamlı bir 409 döner. Veritabanındaki kısmi
UNIQUE indeks (`durum='aktif'` koşullu) son savunma hattıdır. Düz UNIQUE kullanılamaz, çünkü iade
edilen kayıtlar silinmez ve aynı nüsha tabloda defalarca geçer.
Kod: `modeller.py`, `servisler/odunc_servisi.py`

## 2. Yazma işlemleri `BEGIN IMMEDIATE` ile başlar
"3 ödünç sınırı" ve "tek rezervasyon" kuralları indeksle ifade edilmedi; önce sorgulanıp sonra
yazılıyor. İki istek aynı anda gelirse ikisi de denetimi geçebilir. Kilit denetimden önce alınınca
ikinci istek bekler. Kanıt: `test_es_zamanli_isteklerde_limit_asilmaz` testi, kilit kapatıldığında
üç denemenin üçünde de `[201, 201]` sonucuyla başarısız oldu.
Kod: `veritabani.py` (`yazma_islemi_baslat`)

## 3. Rezervasyon sırasını tek bir fonksiyon yönetir
İade, yeni nüsha, kayıp işaretleme, silme ve iptal işlemlerinin hepsi `sirayi_esitle` çağırır.
Kural: "hazir" rezervasyon sayısı raftaki nüsha sayısını geçemez; boş yer varsa en eski
"bekliyor" olan "hazir" yapılır. Kod: `servisler/sira.py`

## 4. Sırası gelen üyenin nüshası ayrılır
İade edilen nüsha `rafta` olur (Z4), ama "hazir" rezervasyon sayısı kadar nüsha yalnız o üyelere
verilebilir. Böylece sıra atlanamaz.

## 5. Rol istemciden alınmaz
Kayıt her zaman `uye` oluşturur; kütüphaneci yalnız tohum betiğiyle açılır. Arayüzde menü gizlemek
yetki denetimi değildir; her istek sunucuda denetlenir.

## 6. WebSocket token'ı adres satırında değil, ilk mesajda gider
Sorgu parametresindeki token sunucu ve vekil günlüklerine yazılabilirdi.

## 7. API çağrıları `/api` önekiyle yapılır
Ön yüz rotası `/kitaplar/:id` ile API yolu `/kitaplar/{id}` çakışmasın diye. Sunucu yolları
ödevde önerildiği gibi kaldı.

## 8. Türkçe arama ve sıralama
SQLite'ın LIKE ve ORDER BY işlemleri Türkçe harfleri bilmez ("Çalıkuşu" Z'den sonraya düşüyordu).
`tr_kucuk` fonksiyonu ve `turkce` sıralama kuralı bağlantı açılırken SQLite'a tanıtılır.
