# ReconDeck

Kali Linux için Python ve PyQt6 ile geliştirilmiş, sade ve koyu temalı (dark mode) keşif (recon) aracı arayüzü.

## Özellikler

- **Asenkron Çalıştırma Motoru (`QProcess`):** Komutlar arayüzü dondurmadan arka planda çalışır.
- **Canlı Çıktı Akışı:** `stdout` (açık yeşil) ve `stderr` (kırmızı) satırları anlık olarak terminale akar ve otomatik en alta kaydırılır (`auto-scroll`).
- **Güvenli Argüman Oluşturma:** Kabuk (`shell=True`) kullanılmaz. Komut şablonu `shlex.split` ile ayrılır ve `{target}` her zaman tek bir argüman olarak yerleştirilir.
- **Kontrollü Durdurma:** `Durdur` butonu önce `terminate()` gönderir; süreç 2 saniye içinde kapanmazsa `kill()` ile güvenli biçimde sonlandırılır.
- **Durum Göstergesi:** Komut çalışırken üst barda Braille spinner (`⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏`) ve `Çalışıyor...` etiketi görünür, `Durdur` butonu etkinleşir ve aynı anda ikinci bir komut başlatılması engellenir.
- **Tek Tıkla Masaüstü Başlatıcı (`pkexec` destekli):** `install_kali.sh` sanal ortamı (`venv`) kurar, izinleri verir ve masaüstü/uygulama menüsü kısayollarını oluşturur.

## Klasör Yapısı

```text
KaliDeck/
├── main.py                # Uygulama giriş noktası
├── requirements.txt       # PyQt6 bağımlılığı
├── install_kali.sh        # Kali Linux otomatik kurulum scripti
├── run_recondeck.sh       # venv / pkexec başlatıcı scripti
├── ReconDeck.desktop      # Masaüstü kısayol şablonu
├── .gitattributes         # LF satır sonu zorlaması (.sh, .desktop, .py...)
├── .gitignore             # venv/, __pycache__/, .vscode/ hariç tutma
├── assets/
│   └── recondeck.svg      # Uygulama simgesi
├── core/
│   ├── runner.py          # QProcess tabanlı asenkron komut çalıştırma motoru
│   └── tools_config.py    # Araç listesi, hedef doğrulama ve güvenli komut üretimi
└── ui/
    ├── main_window.py     # Ana pencere, canlı terminal alanı ve Braille spinner
    ├── tool_card.py       # Yeniden kullanılabilir araç kartı bileşeni
    └── styles.py          # Koyu tema QSS stil tanımları
```

## Windows'ta Geliştirme → GitHub

Proje `.gitattributes` ile `.sh`, `.desktop`, `.py`, `.md`, `.txt` ve `.svg` dosyalarını GitHub'a her zaman **LF** satır sonu formatında gönderir (Windows'ta `core.autocrlf=true` olsa bile).

```powershell
git add .
git commit -m "ReconDeck ilk sürüm"
git remote add origin <GITHUB_REPO_URL>
git push -u origin main
```

## Kali Linux'ta Kurulum

```bash
git clone <GITHUB_REPO_URL> ~/ReconDeck
cd ~/ReconDeck
bash install_kali.sh
```

> Scripti `sudo` ile **çalıştırmayın**; normal kullanıcı olarak başlatın (`apt` adımlarında gerektiğinde `sudo` şifresi sorulur).

### `install_kali.sh` Seçenekleri

| Seçenek | Açıklama |
| --- | --- |
| `--skip-apt` | Sistem paketlerini (`apt`) yüklemeden devam eder. |
| `--no-tools` | Keşif CLI araçlarını (`nmap`, `gobuster`, `whois` vb.) kurmaz. |
| `--root-shortcut` | Masaüstüne ayrıca `pkexec` ile başlayan `ReconDeck (Root)` kısayolu ekler. |
| `--desktop-only` | Yalnızca çalıştırma izinlerini ve `.desktop` kısayollarını yeniler. |
| `-h`, `--help` | Yardım mesajını gösterir. |

### Kullanım ve Root Yetkisi

- **Normal başlatma:** Masaüstündeki **ReconDeck** simgesine çift tıklayın veya uygulama menüsünden açın (terminalden: `./run_recondeck.sh`).
- **Root yetkisiyle başlatma (`pkexec`):** Nmap SYN/OS taraması gibi yetki gerektiren işlemler için simgeye / uygulama menüsü girişine sağ tıklayıp **Root Yetkisiyle Başlat (pkexec)** seçin, `--root-shortcut` ile ayrı kısayol oluşturun ya da terminalden `./run_recondeck.sh --root` çalıştırın. Root modunda pencere başlığı `ReconDeck [root]` olarak görünür.

### Güncelleme ve Klasör Taşıma

```bash
git pull
bash install_kali.sh --skip-apt
```

Proje klasörünü başka bir konuma taşırsanız kısayolları yenilemek için:

```bash
bash install_kali.sh --desktop-only
```

## Windows'ta Doğrudan Çalıştırma

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

## Sorun Giderme (Kali Linux)

- **"Güvenilmeyen başlatıcı" (Untrusted application launcher) uyarısı:** Masaüstündeki `.desktop` simgesine sağ tıklayıp **Allow Launching / Başlatmaya İzin Ver** seçin.
- **`$'\r': command not found` hatası:** Dosya CRLF ile indiyse `sed -i 's/\r$//' install_kali.sh && bash install_kali.sh` çalıştırın.
- **Qt `xcb` eklentisi yüklenemedi hatası:** `sudo apt install -y libxcb-cursor0` ile eksik kütüphaneyi kurun.
- **Çift tıklayınca açılmıyor:** Başlatıcı günlüğünü kontrol edin: `~/.cache/recondeck/launcher.log`.
- **Gobuster wordlist:** `Gobuster Dizin` şablonu `/usr/share/wordlists/dirb/common.txt` dosyasını kullanır (Kali'de `dirb` / `wordlists` paketiyle gelir).
