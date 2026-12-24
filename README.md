# KaliDeck

Kali Linux için Python ve PyQt6 ile geliştirilmiş, sade ve koyu temalı (dark mode) keşif (recon) aracı arayüzü.

## Özellikler

- **Asenkron Çalıştırma Motoru (`QProcess`):** Komutlar arayüzü dondurmadan arka planda çalışır.
- **Canlı Çıktı Akışı:** `stdout` (açık yeşil) ve `stderr` (kırmızı) satırları anlık olarak terminale akar ve otomatik en alta kaydırılır (`auto-scroll`).
- **Tıklanabilir Parametre (Flag) Sistemi ve Canlı Bilgi Satırı:** Her araç kartında yatay sarılan (`FlowLayout`) parametre chip'leri, kart içi canlı parametre açıklama satırı, yüksek kontrastlı Türkçe `tooltip` açıklamaları, değer alan flag'ler için gömülü giriş kutuları, birbirini dışlayan seçenek grupları ve elle yazılan **Ekstra flag (opsiyonel)** kutusu bulunur.
- **Parametre Rehberi (`?` Penceresi):** Her kartın sağ üstündeki `?` butonu; aracın Türkçe özetini, `Parametre | Ne İşe Yarar?` tablosunu ve örnek kullanım komutunu koyu temalı bir pencerede gösterir.
- **Canlı Komut Önizleme:** Hedef yazıldıkça veya parametreler değiştirildikçe üst bardaki önizleme çubuğu anlık olarak güncellenir (bir komut çalışırken aktif komut ezilmez).
- **Akıllı Hedef Temizleme (`sanitize_target`):** Aracın hedef türüne göre protokol, yol/port, `@` işareti, tırnak ve gereksiz boşluklar otomatik düzenlenir; `raw` hedef türünde metin/hash hiçbir temizleme yapılmadan gönderilir.
- **Kategori Sekmeleri ve Arama:** 41 araç 7 kategori altında gruplanmıştır (`Yerel Ağ (LAN)` ve `Şifre Kırma & Brute Force` dahil); arama kutusu ad, açıklama, kategori ve flag metinlerinde eşzamanlı filtreleme yapar.
- **Grafiksel Yetkili Çalıştırma (`pkexec`):** `requires_root=True` olan yerel ağ araçları (`arp-scan`, `netdiscover`, `arpspoof`, `aireplay-ng`) otomatik olarak `pkexec` ile başlatılır ve Kali/XFCE altında grafiksel parola penceresi açılır.
- **Güvenli Argüman Oluşturma:** Kabuk (`shell=True`) kullanılmaz. Şablon `shlex.split` ile ayrılır ve tüm flag/hedef değerleri güvenli argv token'ları olarak gönderilir.
- **Kontrollü Durdurma:** `Durdur` butonu önce `terminate()` gönderir; süreç 2 saniye içinde kapanmazsa `kill()` ile güvenli biçimde sonlandırılır.
- **Tek Tıkla Masaüstü Başlatıcı (`pkexec` destekli):** `install_kali.sh` sanal ortamı (`venv`) kurar, izinleri verir ve masaüstü/uygulama menüsü kısayollarını oluşturur.

## Araç Kütüphanesi (41 Araç)

| Kategori | Araç | Hedef Türü | Yetki |
| --- | --- | --- | --- |
| Ağ & Keşif | Nmap | `domain_or_ip` | Normal |
| Ağ & Keşif | Traceroute | `domain_or_ip` | Normal |
| Ağ & Keşif | Enum4linux | `domain_or_ip` | Normal |
| Ağ & Keşif | NetExec (nxc) | `domain_or_ip` | Normal |
| Yerel Ağ (LAN) | Ağ Bilgisi (IP & Route) | `none` | Normal |
| Yerel Ağ (LAN) | ARP-Scan (Ağdaki Cihazlar) | `none` | `pkexec` |
| Yerel Ağ (LAN) | Netdiscover (LAN Keşif) | `raw` | `pkexec` |
| Yerel Ağ (LAN) | Nmap Ağ Keşfi (Host Discovery) | `raw` | Normal |
| Yerel Ağ (LAN) | Ağ Arayüz & Wi-Fi Durumu (nmcli) | `none` | Normal |
| Yerel Ağ (LAN) | ARP Spoofing (arpspoof) | `raw` | `pkexec` |
| Yerel Ağ (LAN) | Wi-Fi Deauth (aireplay-ng) | `raw` | `pkexec` |
| Web Tarama | Gobuster (dir) | `url` | Normal |
| Web Tarama | ffuf | `url` | Normal |
| Web Tarama | Nikto | `url` | Normal |
| Web Tarama | WhatWeb | `url` | Normal |
| Web Tarama | HTTP Başlıkları (curl) | `url` | Normal |
| Web Tarama | Wafw00f | `url` | Normal |
| Web Tarama | Httpx | `domain_or_ip` | Normal |
| Zafiyet & Exploit | SQLMap | `url` | Normal |
| Zafiyet & Exploit | WPScan | `url` | Normal |
| Zafiyet & Exploit | Searchsploit | `keyword` | Normal |
| Zafiyet & Exploit | Nuclei | `url` | Normal |
| Zafiyet & Exploit | Dalfox | `url` | Normal |
| Şifre Kırma & Brute Force | fcrackzip | `file` | Normal |
| Şifre Kırma & Brute Force | John the Ripper | `file` | Normal |
| Şifre Kırma & Brute Force | Hashcat | `file` | Normal |
| Şifre Kırma & Brute Force | Hydra | `domain_or_ip` | Normal |
| Şifre Kırma & Brute Force | Medusa | `domain_or_ip` | Normal |
| Şifre Kırma & Brute Force | Hash-Identifier (hashid) | `raw` | Normal |
| DNS & OSINT | Sherlock | `username` | Normal |
| DNS & OSINT | WHOIS Sorgusu | `domain_or_ip` | Normal |
| DNS & OSINT | DNS Kayıtları (dig) | `domain_or_ip` | Normal |
| DNS & OSINT | Subfinder | `domain_or_ip` | Normal |
| DNS & OSINT | theHarvester | `domain_or_ip` | Normal |
| DNS & OSINT | DNSRecon | `domain_or_ip` | Normal |
| Dosya & Forensics | ExifTool | `file` | Normal |
| Dosya & Forensics | Binwalk | `file` | Normal |
| Dosya & Forensics | Strings | `file` | Normal |
| Dosya & Forensics | Steghide | `file` | Normal |
| Dosya & Forensics | zsteg | `file` | Normal |
| Dosya & Forensics | Tshark | `file` | Normal |

## Hedef Türleri ve Akıllı Temizleme

| Hedef Türü | Davranış |
| --- | --- |
| `domain_or_ip` | `http://`, `https://`, kullanıcı bilgisi (`@`), port (`:8080`), yol/sorgu (`/...`) temizlenir; CIDR (`192.168.1.0/24`) ve IPv6 (`[::1]`) korunur. |
| `url` | Protokol yoksa başına otomatik `https://` eklenir; sorgu/hash içermiyorsa sondaki `/` temizlenir. |
| `file` | Çevresindeki tırnaklar temizlenir, `~` genişletilir, dosya varlığı kontrol edilir ve kartta **Gözat...** (`QFileDialog`) butonu gösterilir. |
| `username` | Tüm boşluklar ve baştaki `@` işareti temizlenir; protokol eklenmez. |
| `keyword` | Birden fazla boşluk tek boşluğa indirgenir ve her kelime ayrı argüman olarak geçirilir (`Searchsploit`). |
| `raw` | Hiçbir temizleme yapmadan doğrudan metin/hash gönderilir (`Hash-Identifier`, `Netdiscover`, `arpspoof`, `aireplay-ng`). |
| `none` | Hedef kutusu gerektirmez; alan pasif/bilgilendirici gösterilir ve tek tıkla çalıştırılır (`ip`, `arp-scan`, `nmcli`). |

## Parametre (Flag) Sistemi

- Her araç kartındaki `Parametreler` alanı fareyle üzerine gelindiğinde Türkçe açıklama (`tooltip`) gösterir.
- Değer gerektiren flag'ler (`--top-ports`, `-w`, `-t`, `-x`, `-b`, `-fc`, `-Tuning`, `--crawl`, `--level`, `--risk`, `--timeout`, `-n`) seçildiğinde yanlarındaki giriş kutusu etkinleşir.
- Aynı mantıksal gruptaki seçenekler (`-p-` / `--top-ports`, `-I` / `-T`, `-a 1` / `-a 3`, `--enumerate u` / `--enumerate vp`, `ANY` / `A` / `MX` / `TXT` / `NS`) birbirini dışlar; dilerseniz hiçbirini seçmeden de çalıştırabilirsiniz.
- Kart altındaki **Ekstra flag (opsiyonel)** kutusuna ek parametreler yazılabilir.

## Çıktı Dizini

`binwalk -e` veya `sherlock --csv` gibi dosya üreten araçların proje klasörünü kirletmemesi için komutlar varsayılan olarak `~/KaliDeck-output` dizininde çalıştırılır. Farklı bir dizin kullanmak için `KALIDECK_OUTPUT_DIR` ortam değişkenini ayarlayabilirsiniz.

## Klasör Yapısı

```text
KaliDeck/
├── main.py                # Uygulama giriş noktası
├── requirements.txt       # PyQt6 bağımlılığı
├── install_kali.sh        # Kali Linux otomatik kurulum scripti
├── run_kalideck.sh        # venv / pkexec başlatıcı scripti
├── KaliDeck.desktop       # Masaüstü kısayol şablonu
├── .gitattributes         # LF satır sonu zorlaması (.sh, .desktop, .py...)
├── .gitignore             # venv/, __pycache__/, .vscode/, KaliDeck-output/ hariç tutma
├── assets/
│   └── kalideck.svg       # Uygulama simgesi
├── core/
│   ├── runner.py          # QProcess tabanlı asenkron komut çalıştırma motoru
│   └── tools_config.py    # 41 araç, flag tanımları, pkexec, hedef temizleme ve komut üretimi
└── ui/
    ├── main_window.py     # Ana pencere, canlı terminal, arama ve kategori sekmeleri
    ├── tool_card.py       # Kategori rozetli, flag chip destekli araç kartı
    ├── flow_layout.py     # Yatay sarılan FlowLayout / FlowWidget
    └── styles.py          # Koyu tema QSS stil tanımları
```

## Windows'ta Geliştirme → GitHub

Proje `.gitattributes` ile `.sh`, `.desktop`, `.py`, `.md`, `.txt` ve `.svg` dosyalarını GitHub'a her zaman **LF** satır sonu formatında gönderir.

```powershell
git add .
git commit -m "KaliDeck güncellemesi"
git remote add origin <GITHUB_REPO_URL>
git push -u origin main
```

## Kali Linux'ta Kurulum

```bash
git clone <GITHUB_REPO_URL> ~/KaliDeck
cd ~/KaliDeck
bash install_kali.sh
```

> Scripti `sudo` ile **çalıştırmayın**; normal kullanıcı olarak başlatın (`apt` adımlarında gerektiğinde `sudo` şifresi sorulur).

### Kurulan Kali Araç Paketleri

`install_kali.sh` (varsayılan olarak, `--no-tools` verilmezse) şu paketleri kurar; depoda bulunmayanları uyarıyla atlar:

```text
nmap gobuster whois dnsutils curl traceroute dirb wordlists
ffuf nikto whatweb sqlmap wpscan exploitdb sherlock subfinder
enum4linux netexec iproute2 arp-scan netdiscover network-manager
dsniff aircrack-ng wafw00f nuclei dalfox httpx-toolkit fcrackzip
john hashcat hydra medusa hashid steghide tshark theharvester
dnsrecon libimage-exiftool-perl binwalk binutils
```

### `install_kali.sh` Seçenekleri

| Seçenek | Açıklama |
| --- | --- |
| `--skip-apt` | Sistem paketlerini (`apt`) yüklemeden devam eder. |
| `--no-tools` | Keşif CLI araçlarını kurmaz. |
| `--root-shortcut` | Masaüstüne ayrıca `pkexec` ile başlayan `KaliDeck (Root)` kısayolu ekler. |
| `--desktop-only` | Yalnızca çalıştırma izinlerini ve `.desktop` kısayollarını yeniler. |
| `-h`, `--help` | Yardım mesajını gösterir. |

### Kullanım ve Root Yetkisi

- **Normal başlatma:** Masaüstündeki **KaliDeck** simgesine çift tıklayın veya uygulama menüsünden açın (terminalden: `./run_kalideck.sh`).
- **Root yetkisiyle başlatma (`pkexec`):** Nmap `-O` veya Traceroute `-I/-T` gibi yetki gerektiren işlemler için simgeye / uygulama menüsü girişine sağ tıklayıp **Root Yetkisiyle Başlat (pkexec)** seçin, `--root-shortcut` ile ayrı kısayol oluşturun ya da terminalden `./run_kalideck.sh --root` çalıştırın. Root modunda pencere başlığı `KaliDeck [root]` olarak görünür.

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
- **Çift tıklayınca açılmıyor:** Başlatıcı günlüğünü kontrol edin: `~/.cache/kalideck/launcher.log`.
- **Gobuster/ffuf wordlist:** Varsayılan olarak `/usr/share/wordlists/dirb/common.txt` kullanılır (`dirb` / `wordlists` paketiyle gelir).
