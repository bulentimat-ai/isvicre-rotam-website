# Vialta — Web Sitesi

Vialta (Swiss Alpine Routes) uygulamasının herkese açık destek ve gizlilik sitesi (statik HTML/CSS, GitHub Pages).

## Özel alan adı (DNS ve HTTPS doğrulaması gerekli)

- Hedef ana sayfa: https://vialta.ch/
- Hedef gizlilik: https://vialta.ch/gizlilik/
- Hedef destek: https://vialta.ch/destek/
- Hedef hakkında: https://vialta.ch/hakkinda/
- GitHub Pages: `Settings → Pages → Custom domain` alanına `vialta.ch` yazılmalı.
- DNS: `@` için GitHub Pages A kayıtları; `www` için `bulentimat-ai.github.io` CNAME.
- Alan adı ve TLS/DNS doğrulanana kadar mevcut GitHub Pages adresi App Store Connect içinde değiştirilmemeli.

## Kurumsal e-posta adresleri

- Teknik destek: destek@isvicrerotam.com
- Genel bilgi ve gizlilik talepleri: info@isvicrerotam.com
- E-posta kutularının ve MX/SPF/DKIM/DMARC kayıtlarının alan adının e-posta sağlayıcısında ayrıca yapılandırılması gerekir.

Bu depo yalnızca web sitesini içerir; uygulama kaynak kodu burada değildir.
Site çerez, analitik, reklam veya harici komut dosyası kullanmaz.

Yayın: GitHub Pages → `main` dalı, kök dizin (`/`).

**Geçiş notu:** iOS adı Vialta, alt başlığı Swiss Alpine Routes. Android önceki mağaza adını kullanabilir. Eski e-posta adresleri yeni posta kutuları doğrulanana kadar korunmuştur. Swizzonic DNS panelinden `vialta.ch` için kayıtları ayarlayın.
