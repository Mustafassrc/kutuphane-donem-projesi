# Kısa tehdit modeli

Korunan varlıklar: kullanıcı hesapları, ödünç ve rezervasyon kayıtları, katalog.

| Tehdit | Önlem | Kalan risk |
|---|---|---|
| Şifre deneme (brute force) | IP başına 60 saniyede 5 hatalı giriş, sonra 429 | Dağıtık deneme; sayaç bellekte |
| Kullanıcı adı tahmini (giriş) | Aynı hata mesajı; kullanıcı yoksa da bcrypt çalışır | Kayıt ekranı alınmış adı 409 ile bildirir |
| Veritabanı sızması | Şifreler bcrypt ile özetlenir, cevaplarda özet dönmez | Zayıf şifreler |
| Sahte ya da süresi dolmuş token | İmza ve `exp` zorunlu; anahtar `.env`'de, en az 32 karakter | Token 2 saat boyunca iptal edilemez |
| Yetki yükseltme | Rol sunucuda veritabanından okunur; kayıtta rol alınmaz | – |
| Başkasının kaydına erişim | Rezervasyon iptali ve süre uzatmada sahiplik denetimi (403) | – |
| SQL enjeksiyonu | SQLAlchemy parametreli sorgular; aramada `autoescape` | – |
| XSS | React metni kaçışlar; `dangerouslySetInnerHTML` yok; docker'da CSP | Token `localStorage`'da: XSS olursa okunabilir |
| Tıklama tuzağı, MIME tahmini | `X-Frame-Options`, `nosniff`, CSP | – |
| Aşırı büyük sorgu | `q` en çok 100 karakter, `boyut` en çok 50/100 | Genel istek sınırı yok |
| Eşzamanlı istekle kural delme | `BEGIN IMMEDIATE` ve kısmi UNIQUE indeks | – |
| İletişimin dinlenmesi | Kapsam dışı: gerçek dağıtımda HTTPS gerekir | Yerelde HTTP |
