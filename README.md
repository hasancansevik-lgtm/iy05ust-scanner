# İY 0.5 ÜST Scanner — başlangıç sürümü

Bu paket Android'e kurulabilen bir PWA arayüzüdür. Ayarları cihazda saklar. **Canlı fikstür, oran, istatistik, olasılık modeli, otomatik tarama ve sonuç senkronizasyonu henüz bağlı değildir.** Arayüz özellikle sahte maç/tahmin üretmez.

## Yayına alma (ücretsiz başlangıç)
1. ZIP'i açıp içindeki dosyaları bir GitHub deposuna yükleyin.
2. GitHub deposunda **Settings → Pages** bölümünü açın.
3. **Deploy from a branch** seçin; `main` ve `/ (root)` seçip kaydedin.
4. GitHub'ın verdiği HTTPS adresini Android Chrome'da açın.
5. Chrome menüsü → **Ana ekrana ekle** veya **Uygulamayı yükle**.

## Canlı tarama için gerekenler
- Fikstür ve maç/ilk yarı istatistikleri sağlayıcısı.
- Minimum 1.30 oran filtresi için güvenilir oran sağlayıcısı (ücretsiz planlar sınırlı olabilir).
- API anahtarlarını tarayıcıya koymamak için sunucu tarafı ara katman.
- Zamanlanmış tarama, tahminlerin kalıcı saklanması ve maç sonuçlarının otomatik eşleştirilmesi.
- %85 olasılık iddiası için geçmiş veride geriye dönük test ve kalibrasyon. Bu oran garanti değildir.

## Varsayılan ayarlar
- İlk yarı 0.5 üst
- Minimum olasılık: %85
- Örneklem: son 30 maç
- Günlük üst limit: 5
- Minimum oran: 1.30
- Tahmin takibi: ilk 100 kayıt
