# Vialta — Web Sitesi

Vialta (Swiss Alpine Routes) uygulamasının herkese açık destek ve gizlilik sitesi (statik HTML/CSS, GitHub Pages).

## Özel alan adı (DNS ve HTTPS doğrulaması gerekli)

- Hedef ana sayfa: https://vialta.ch/
- Hedef gizlilik: https://vialta.ch/privacy/
- Hedef destek: https://vialta.ch/support/
- Hedef hakkında: https://vialta.ch/about/
- GitHub Pages: `Settings → Pages → Custom domain` alanına `vialta.ch` yazılmalı.
- DNS: `@` için GitHub Pages A kayıtları; `www` için `bulentimat-ai.github.io` CNAME.
- Alan adı ve TLS/DNS doğrulanana kadar mevcut GitHub Pages adresi App Store Connect içinde değiştirilmemeli.

## Kurumsal e-posta adresleri

- Teknik destek: destek@isvicrerotam.com
- Genel bilgi ve gizlilik talepleri: info@isvicrerotam.com
- E-posta kutularının ve MX/SPF/DKIM/DMARC kayıtlarının alan adının e-posta sağlayıcısında ayrıca yapılandırılması gerekir.

Bu depo yalnızca web sitesini içerir; uygulama kaynak kodu burada değildir.
Site çerez, analitik, reklam veya harici komut dosyası kullanmaz.

Yayın: GitHub Pages → `main` dalı, kök dizin (`/`). Derleme adımı yoktur.

## Yapı

- Site yalnızca İngilizcedir. Eski Türkçe adresler (`/tr/`, `/gizlilik/`, `/kosullar/`, `/veri-kaynaklari/`, `/destek/`, `/sss/`, `/iletisim/`, `/hakkinda/`) İngilizce karşılıklarına yönlendirir (`noindex`).
- Tek stil dosyası: `assets/vialta.css`; küçük etkileşim betiği: `assets/vialta.js` (kaydırma animasyonu, galeri düğmeleri, menü). `prefers-reduced-motion` desteklenir.
- Yazı tipi: Space Grotesk (SIL OFL), `assets/fonts/` altında alt kümelenmiş WOFF2 olarak barındırılır.
- Görseller: `assets/img/screens/` (AVIF + WebP, 360/720 px), hero, OG kartı ve ikonlar.

## Görselleri yeniden üretme

```
pip install pillow fonttools brotli
python3 tools/prepare-images.py <ekran-görüntüsü-klasörü> <uygulama-ikonu.png>
```

Betik durum çubuğunu temizler (9:41), pusula ekranındaki konumu sabit bir İsviçre noktasıyla (Gornergrat, Zermatt) değiştirir ve tüm boyutları üretir.

Uygulamanın giriş (onboarding) çizimleri için:

```
python3 tools/prepare-onboarding.py <onboarding-klasörü>
```

Klasörde `hiker.png` ve her kart için bir ekran görüntüsü bulunur (`today`, `plan`, `offline`, `weather`, `compass`, `flyover`, `watch`, `devices`, `safety`). Çıktı: `assets/img/onboarding/`.

## Etkileşim

- Vialta Pro turu ve mevsim seçici: klavyeyle kullanılabilen ARIA sekmeleri (ok tuşları, Home, End). JavaScript yoksa tüm paneller alt alta görünür.
- Sayılar görünür olunca sayarak artar; telefon görselleri imlece doğru hafifçe eğilir; kartlarda imleci izleyen yumuşak bir ışık vardır. Hepsi `prefers-reduced-motion` ile kapanır, dokunmatik ekranlarda eğilme ve ışık yoktur.

**Geçiş notu:** iOS adı Vialta, alt başlığı Swiss Alpine Routes. Android önceki mağaza adını kullanabilir. Eski e-posta adresleri yeni posta kutuları doğrulanana kadar korunmuştur. Swizzonic DNS panelinden `vialta.ch` için kayıtları ayarlayın.
