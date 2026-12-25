# athena-launcher-builds

ATHENA Launcher'ın Windows, macOS ve Linux kurulum dosyaları burada derlenir. Kaynak kod burada değil.

İndirme sayfası: https://launcher.athenastudios.com.tr

Yeni sürüm otomatik çıkar: launcher'ın sürümü yükseltilip ana dala alındığında en geç 15 dakika içinde
derlenir, buraya Release olarak eklenir ve indirme sayfasına konur.

Release'ler: `v<sürüm>` bilgisayar sürümleri (Windows, macOS, Linux), `android-v<sürüm>` Android APK.

`video-tools*` release'leri Mappet'in video ekranlarının kullandığı araçlardır (ffmpeg, yt-dlp, quickjs). Kendiliğinden
yenilenir: imza doğrulanır, yeni sürüm bir süre bekletilir, denenir, sonra listeye girer (`video-araclari/`).
