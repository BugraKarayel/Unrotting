# Unrotting (Windows)

Windows 11 için sistem genelinde dikey kısa video engelleyici. Tepsi (system tray) uygulaması olarak çalışır.
Tarayıcı eklentisi değildir; `extension\` klasöründen bağımsızdır.

## Özellikler

- **Tarayıcı URL izleyici:** Etkin tarayıcı penceresinin adres çubuğunu UI Automation ile ~500 ms'de bir okur.
  Şu adresler açılırsa sekme kapatılır (Ctrl+W) ve "Unrotting: kısa video engellendi" bildirimi gösterilir:
  `youtube.com/shorts/`, `instagram.com/reels` ve `/reel/`, `facebook.com/reel` ve `/reels`, `tiktok.com` (tamamı).
  Desteklenen tarayıcılar: Chrome, Edge, Firefox, Brave, Opera, Zen Browser (`zen.exe`), Helium (`helium.exe` veya Chromium tabanlı `chrome.exe`).
- **Uygulama sonlandırıcı:** `TikTok.exe`, `Instagram.exe`, `Facebook.exe` süreçleri (ve tarayıcı olmayan, başlığı tam olarak
  TikTok/Instagram/Facebook olan pencerelerin süreçleri) açık ve ilgili anahtar etkinse sonlandırılır.
- **Hosts engeli (isteğe bağlı):** `tiktok.com`, `www.`, `m.`, `vm.` için `0.0.0.0` kayıtları ekler/kaldırır, DNS önbelleğini temizler.
- **Tepsi menüsü:** YouTube Shorts / Instagram Reels / Facebook Reels / TikTok açma-kapama, "Başlangıçta çalıştır", hosts engeli, "Çıkış".
- Ayarlar: `%APPDATA%\Unrotting\config.json` (hepsi varsayılan olarak açık).
- Tek örnek koruması (adlandırılmış mutex): ikinci kez başlatılırsa hemen kapanır.

## Çalıştırma (geliştirme)

```powershell
cd windows-app
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\pythonw run.py      # konsolsuz; hata görmek için python run.py
```

Testler: `.\.venv\Scripts\python -m pytest tests`

## Derleme

```powershell
.\build.ps1
```

Çıktı: `dist\Unrotting.exe` (tek dosya, pencere açmayan, üretilmiş simgeli exe).

## Hosts ile TikTok engeli

Tepsi menüsünde "TikTok'u hosts ile engelle (yönetici)" seçilince uygulama UAC isteğiyle yönetici olarak kendini
`--hosts add|remove` argümanıyla yeniden başlatır. Eklenen blok `# >>> Unrotting BEGIN` ve `# <<< Unrotting END` arasındadır;
menü öğesini tekrar seçmek bloğu kaldırır. Menü durumu hosts dosyasından okunur.

## Sınırlamalar

- Sayfa içindeki Shorts/Reels raflarını veya önerilerini **gizleyemez**; yalnızca bu sayfalar **açıldığında** sekmeyi kapatır.
- Yalnızca **etkin (ön plandaki)** tarayıcı penceresindeki **etkin sekme** denetlenir; arka plandaki sekmeler kontrol edilmez.
- Adres çubuğuna yazı yazılırken (odak adres çubuğundayken) sekme kapatılmaz; sayfa yüklenip odak sayfaya geçince kapatılır.
- Sekme, tarayıcıya Ctrl+W gönderilerek kapatılır; tek sekmeli pencerede pencere kapanır.
- Chrome/Edge adres çubuğu yolu gizleyecek şekilde ayarlandıysa (yalnızca alan adı gösteriliyorsa) YouTube/Instagram/Facebook yolları görülemez; TikTok yine engellenir.
- Zen Browser adres çubuğu URL'yi alan adına kısaltır; bu durumda yol, sekme belgesinin (Document) değerinden okunur.
- Uygulama sonlandırıcı, Store (UWP) uygulamalarını `ApplicationFrameHost` arkasında çalıştıkları için yalnızca kendi süreç adı (ör. `TikTok.exe`) varsa yakalayabilir.
- Windows bildirimleri, Odak Yardımı / Rahatsız Etme modunda görünmeyebilir.
- Firefox ailesinde UI Automation erişilebilirlik ağacı bazen ilk açılışta gecikmeli oluşur; ilk saniyelerde okuma boş dönebilir.
