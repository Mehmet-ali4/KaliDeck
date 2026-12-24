"""KaliDeck keşif araçları yapılandırması, hedef temizleme/doğrulama ve güvenli komut üretimi."""

from __future__ import annotations

import os
import re
import shlex
from typing import Any

CATEGORY_ALL = "Tümü"
CAT_NETWORK = "Ağ & Keşif"
CAT_LAN = "Yerel Ağ (LAN)"
CAT_WEB = "Web Tarama"
CAT_VULN = "Zafiyet & Exploit"
CAT_CRACK = "Şifre Kırma & Brute Force"
CAT_OSINT = "DNS & OSINT"
CAT_FILE = "Dosya & Forensics"

CATEGORIES: list[str] = [
    CATEGORY_ALL,
    CAT_NETWORK,
    CAT_LAN,
    CAT_WEB,
    CAT_VULN,
    CAT_CRACK,
    CAT_OSINT,
    CAT_FILE,
]

TARGET_DOMAIN_OR_IP = "domain_or_ip"
TARGET_URL = "url"
TARGET_FILE = "file"
TARGET_USERNAME = "username"
TARGET_KEYWORD = "keyword"
TARGET_RAW = "raw"
TARGET_NONE = "none"

DEFAULT_WORDLIST = "/usr/share/wordlists/dirb/common.txt"
ROCKYOU_WORDLIST = "/usr/share/wordlists/rockyou.txt"
PREVIEW_TARGET = "HEDEF"

_CIDR_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}/\d{1,2}$")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")


def _flag(
    flag: str,
    desc: str,
    default: bool = False,
    label: str | None = None,
    needs_value: bool = False,
    value: str = "",
    sep: str = " ",
    group: str | None = None,
    after_target: bool = False,
    value_after_target: bool = False,
    before_target: bool = False,
    placeholder: str = "",
) -> dict[str, Any]:
    return {
        "flag": flag,
        "label": flag if label is None else label,
        "desc": desc,
        "default": default,
        "needs_value": needs_value,
        "value": value,
        "sep": sep,
        "group": group,
        "after_target": after_target,
        "value_after_target": value_after_target,
        "before_target": before_target,
        "placeholder": placeholder,
    }


TOOLS: list[dict[str, Any]] = [
    # --- Ağ & Keşif ---
    {
        "id": "nmap",
        "name": "Nmap",
        "category": CAT_NETWORK,
        "description": "Ağ keşfi, port taraması ve servis/versiyon tespiti yapar.",
        "summary": "Nmap, hedef ağdaki aktif sistemleri, açık TCP/UDP portlarını ve çalışan servislerin versiyon bilgilerini tespit etmek için kullanılan temel ağ keşif aracıdır.",
        "example_target": "192.168.1.1",
        "example_flags": ["-sV", "-T4", "--top-ports"],
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.1 veya example.com",
        "command": "nmap {flags} {extra} {target}",
        "flags": [
            _flag("-sC", "Varsayılan NSE scriptlerini çalıştırır."),
            _flag("-sV", "Açık portlardaki servis ve versiyonları tespit eder."),
            _flag("-p-", "Tüm 65535 TCP portunu tarar.", group="ports"),
            _flag("-Pn", "Host keşfi (ping) atmadan doğrudan tarar."),
            _flag("-T4", "Hızlı tarama zamanlaması kullanır.", default=True),
            _flag("-O", "İşletim sistemi tespiti yapar (root gerekir)."),
            _flag(
                "--top-ports",
                "En yaygın N portu tarar.",
                default=True,
                needs_value=True,
                value="100",
                group="ports",
            ),
        ],
    },
    {
        "id": "traceroute",
        "name": "Traceroute",
        "category": CAT_NETWORK,
        "description": "Hedefe giden ağ rotasını ve atlama noktalarını izler.",
        "summary": "Traceroute, paketlerin hedef sisteme ulaşırken geçtiği yönlendiricileri (hop) ve her atlamadaki gecikme sürelerini göstererek ağ topolojisini analiz etmenizi sağlar.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com veya 8.8.8.8",
        "command": "traceroute {flags} {extra} {target}",
        "flags": [
            _flag("-I", "ICMP echo paketleri kullanır (root gerekir).", group="method"),
            _flag("-T", "TCP SYN paketleri kullanır (root gerekir).", group="method"),
            _flag("-n", "IP adreslerini DNS ile çözümlemeden hızlı gösterir.", default=True),
        ],
    },
    {
        "id": "enum4linux",
        "name": "Enum4linux",
        "category": CAT_NETWORK,
        "description": "Windows/Samba sistemlerinde SMB bilgilerini toplar.",
        "summary": "Enum4linux, Windows ve Samba sunucularından kullanıcı hesapları, paylaşımlar, gruplar ve parola politikaları gibi SMB bilgilerini numaralandırmak için kullanılır.",
        "example_target": "192.168.1.10",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.10",
        "command": "enum4linux {flags} {extra} {target}",
        "flags": [
            _flag("-a", "Tüm temel SMB taramalarını çalıştırır.", default=True),
            _flag("-U", "Kullanıcı listesini sorgular."),
            _flag("-S", "Paylaşım (share) listesini sorgular."),
        ],
    },
    {
        "id": "netexec",
        "name": "NetExec (nxc)",
        "category": CAT_NETWORK,
        "description": "SMB, SSH ve ağ servislerinde hızlı keşif ve oturum testi yapar.",
        "summary": "NetExec (eski adıyla CrackMapExec), kurumsal ağlarda SMB ve SSH gibi servisler üzerinden aktif sistemleri, paylaşımları ve kimlik doğrulama ayarlarını test etmek için kullanılır.",
        "example_target": "192.168.1.10",
        "example_flags": ["smb", "--shares", '-u "" -p ""'],
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.10 veya 192.168.1.0/24",
        "command": "nxc {flags} {target} {post_flags} {extra}",
        "flags": [
            _flag(
                "smb",
                "SMB protokolü üzerinden hedef sistemi ve paylaşımları analiz eder.",
                default=True,
                group="proto",
            ),
            _flag(
                "ssh",
                "SSH protokolü üzerinden bağlantı ve kimlik doğrulama kontrolü yapar.",
                group="proto",
            ),
            _flag(
                "--shares",
                "Hedef sistemdeki paylaşılan klasörleri ve erişim izinlerini listeler.",
                after_target=True,
            ),
            _flag(
                '-u "" -p ""',
                "Kullanıcı adı ve parola olmadan anonim / boş oturum açmayı dener.",
                after_target=True,
            ),
        ],
    },
    # --- Yerel Ağ (LAN) ---
    {
        "id": "ip_info",
        "name": "Ağ Bilgisi (IP & Route)",
        "category": CAT_LAN,
        "description": "Ağ arayüzleri, IP adresleri, gateway ve ARP tablosunu gösterir.",
        "summary": "ip aracı, bağlı olunan ağ arayüzlerinin durumunu ve IP adreslerini, varsayılan ağ geçidini (modem) ve bilinen cihazların ARP/MAC tablosunu hızlıca incelemenizi sağlar.",
        "target_type": TARGET_NONE,
        "requires_root": False,
        "placeholder": "Hedef gerektirmez — doğrudan Başlat'a tıklayın",
        "command": "ip {flags} {extra}",
        "flags": [
            _flag(
                "-br -c a",
                "Kısa ve renkli ağ arayüzü ve IP adresi listesini gösterir.",
                default=True,
                group="ip_cmd",
            ),
            _flag(
                "route",
                "Ağ geçidi (modem IP) ve yönlendirme rotalarını gösterir.",
                group="ip_cmd",
            ),
            _flag(
                "neigh",
                "Yerel ağdaki bilinen cihazların ARP / MAC tablosunu gösterir.",
                group="ip_cmd",
            ),
        ],
    },
    {
        "id": "arp_scan",
        "name": "ARP-Scan (Ağdaki Cihazlar)",
        "category": CAT_LAN,
        "description": "ARP istekleriyle bağlı yerel ağdaki tüm cihazları ve MAC'lerini bulur.",
        "summary": "arp-scan, aynı LAN/Wi-Fi segmentindeki aktif cihazlara ARP paketleri göndererek IP adresi, MAC adresi ve üretici (vendor) bilgisini yüksek doğrulukla listeler.",
        "target_type": TARGET_NONE,
        "requires_root": True,
        "placeholder": "Hedef gerektirmez — bağlı yerel ağı otomatik tarar",
        "command": "arp-scan {flags} {extra}",
        "flags": [
            _flag(
                "--localnet",
                "Bağlı olunan yerel ağı otomatik hesaplayıp tarar.",
                default=True,
            ),
            _flag("--ignoredups", "Tekrarlanan ARP yanıtlarını gizler."),
            _flag(
                "-I eth0",
                "Taramada eth0 kablolu ağ arayüzünü kullanır.",
                group="iface",
            ),
            _flag(
                "-I wlan0",
                "Taramada wlan0 kablosuz ağ arayüzünü kullanır.",
                group="iface",
            ),
        ],
    },
    {
        "id": "netdiscover",
        "name": "Netdiscover (LAN Keşif)",
        "category": CAT_LAN,
        "description": "ARP tabanlı aktif/pasif yerel ağ cihazı ve üretici keşfi yapar.",
        "summary": "Netdiscover, belirtilen alt ağda (ör. 192.168.1.0/24) aktif ARP keşfi yaparak bağlı cihazların IP, MAC ve donanım üreticisi bilgilerini canlı olarak listeler.",
        "example_target": "192.168.1.0/24",
        "target_type": TARGET_RAW,
        "requires_root": True,
        "placeholder": "192.168.1.0/24",
        "command": "netdiscover -P -r {target} {flags} {extra}",
        "flags": [
            _flag("-N", "Çıktıdaki üst başlık ve özet satırını gizler."),
            _flag("-f", "Hızlı yerel ağ tarama modunu etkinleştirir."),
        ],
    },
    {
        "id": "nmap_lan",
        "name": "Nmap Ağ Keşfi (Host Discovery)",
        "category": CAT_LAN,
        "description": "Port taramadan yerel ağdaki aktif cihazları hızlıca tespit eder.",
        "summary": "Nmap Host Discovery modu, alt ağdaki cihazları port taraması yapmadan sadece erişilebilirlik/ARP ping kontrolleriyle hızlıca keşfetmek için kullanılır.",
        "example_target": "192.168.1.0/24",
        "example_flags": ["-sn", "-T4", "-n"],
        "target_type": TARGET_RAW,
        "requires_root": False,
        "split_target": True,
        "placeholder": "192.168.1.0/24",
        "command": "nmap {flags} {extra} {target}",
        "flags": [
            _flag(
                "-sn",
                "Port taramadan sadece ağdaki aktif cihazları bulur.",
                default=True,
            ),
            _flag("-PR", "ARP ping paketleriyle hızlı yerel ağ keşfi yapar."),
            _flag("-T4", "Hızlı tarama zamanlaması kullanır."),
            _flag("-n", "IP adresleri için ters DNS çözümlemesi yapmaz."),
        ],
    },
    {
        "id": "nmcli_info",
        "name": "Ağ Arayüz & Wi-Fi Durumu (nmcli)",
        "category": CAT_LAN,
        "description": "NetworkManager üzerinden arayüz, bağlantı ve Wi-Fi listesini gösterir.",
        "summary": "nmcli, Kali/Linux sistemindeki aktif ağ bağlantılarını, arayüz DNS ve ağ geçidi bilgilerini ve çevredeki Wi-Fi ağlarını terminalden görüntülemenizi sağlar.",
        "target_type": TARGET_NONE,
        "requires_root": False,
        "placeholder": "Hedef gerektirmez — doğrudan Başlat'a tıklayın",
        "command": "nmcli {flags} {extra}",
        "flags": [
            _flag(
                "device show",
                "Tüm ağ arayüzü, DNS ve gateway detaylarını gösterir.",
                default=True,
                group="nmcli_cmd",
            ),
            _flag(
                "connection show --active",
                "Aktif ağ ve VPN bağlantılarını listeler.",
                group="nmcli_cmd",
            ),
            _flag(
                "device wifi list",
                "Çevredeki kablosuz Wi-Fi ağlarını, kanal ve sinyal gücünü listeler.",
                group="nmcli_cmd",
            ),
        ],
    },
    {
        "id": "arpspoof",
        "name": "ARP Spoofing (arpspoof)",
        "category": CAT_LAN,
        "description": "Hedef cihaz ile ağ geçidi arasında ARP zehirleme testi yapar.",
        "summary": "arpspoof (dsniff), yetkili yerel ağ testlerinde hedef cihaz ve modem arasındaki ARP trafiğini yönlendirmek veya kesintiye uğratmak için kullanılır.",
        "note": "Hedef kutusuna önce kesilecek cihazın IP'si, boşluk bırakılarak ağ geçidi (modem/telefon) IP'si yazılır. Durdurulana kadar hedef cihazın internet trafiğini keser/yönlendirir.",
        "example_target": "192.168.1.50 192.168.1.1",
        "example_flags": ["-i eth0", "-t", "-r"],
        "preview_target": "<HEDEF_IP> <GATEWAY_IP>",
        "target_type": TARGET_RAW,
        "requires_root": True,
        "split_target": True,
        "placeholder": "<HEDEF_IP> <GATEWAY_IP>",
        "command": "arpspoof {flags} {extra} {target}",
        "flags": [
            _flag(
                "-i eth0",
                "eth0 kablolu ağ arayüzünü kullanır.",
                default=True,
                group="iface",
            ),
            _flag(
                "-i wlan0",
                "wlan0 kablosuz ağ arayüzünü kullanır.",
                group="iface",
            ),
            _flag(
                "-t",
                "Hedef cihaz IP adresini belirtir (<HEDEF_IP> <GATEWAY_IP>).",
                default=True,
                before_target=True,
            ),
            _flag(
                "-r",
                "Hedef cihaz ve modem arasında çift yönlü ARP spoofing yapar.",
            ),
        ],
    },
    {
        "id": "aireplay_deauth",
        "name": "Wi-Fi Deauth (aireplay-ng)",
        "category": CAT_LAN,
        "description": "Monitor modundaki adaptörle Wi-Fi deauthentication paketi gönderir.",
        "summary": "aireplay-ng (aircrack-ng), monitor modundaki harici bir kablosuz adaptör (wlan0mon) üzerinden yetkili testlerde hedef erişim noktasına veya cihaza deauth paketleri gönderir.",
        "note": "Monitor Mode destekleyen bir harici Wi-Fi adaptörü (wlan0mon) gerektirir; cihazı Wi-Fi ağından düşürmek için kullanılır.",
        "example_target": "wlan0mon",
        "example_flags": ["--deauth 0", "-a"],
        "example_values": {"-a": "AA:BB:CC:11:22:33"},
        "target_type": TARGET_RAW,
        "requires_root": True,
        "placeholder": "wlan0mon",
        "command": "aireplay-ng {flags} {extra} {target}",
        "flags": [
            _flag(
                "--deauth 0",
                "Durdurulana kadar sürekli bağlantı koparma (deauth) paketi gönderir.",
                default=True,
                group="deauth",
            ),
            _flag(
                "--deauth 10",
                "Hedefe 10 adet bağlantı koparma (deauth) paketi gönderir.",
                group="deauth",
            ),
            _flag(
                "-a",
                "Hedef modem / erişim noktası (AP) MAC adresini belirtir.",
                label="-a",
                needs_value=True,
                value="",
                placeholder="MODEM_MAC",
            ),
            _flag(
                "-c",
                "Yalnızca belirli bir hedef istemci cihazın MAC adresini hedefler.",
                label="-c",
                needs_value=True,
                value="",
                placeholder="CIHAZ_MAC",
            ),
        ],
    },
    # --- Web Tarama ---
    {
        "id": "gobuster",
        "name": "Gobuster (dir)",
        "category": CAT_WEB,
        "description": "Hedef web sunucusunda gizli dizin ve dosya arar.",
        "summary": "Gobuster, kelime listesi (wordlist) kullanarak web uygulamalarındaki gizli dizinleri, yönetim panellerini ve erişilebilir dosyaları hızlı biçimde keşfetmek için kullanılır.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "gobuster dir -u {target} {flags} {extra}",
        "flags": [
            _flag(
                "-w",
                "Kullanılacak wordlist dosyası.",
                default=True,
                needs_value=True,
                value=DEFAULT_WORDLIST,
            ),
            _flag("-k", "SSL sertifika hatalarını yoksayar."),
            _flag("-r", "HTTP yönlendirmelerini takip eder."),
            _flag(
                "-t",
                "Eşzamanlı iş parçacığı (thread) sayısını belirler.",
                default=True,
                needs_value=True,
                value="50",
            ),
            _flag(
                "-x",
                "Aranacak dosya uzantılarını belirtir.",
                needs_value=True,
                value="php,html,txt",
            ),
            _flag(
                "-b",
                "Belirtilen HTTP durum kodlarını (kara liste) gizler.",
                needs_value=True,
                value="404,403",
            ),
        ],
    },
    {
        "id": "ffuf",
        "name": "ffuf",
        "category": CAT_WEB,
        "description": "Yüksek hızlı web dizin ve parametre fuzzing aracı.",
        "summary": "ffuf (Fuzz Faster U Fool), web sunucularında dizin, dosya ve parametre fuzzing işlemlerini çok yüksek hızda gerçekleştirmek ve durum kodu filtrelemek için kullanılır.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "ffuf -u {target}/FUZZ {flags} {extra}",
        "flags": [
            _flag(
                "-w",
                "Kullanılacak wordlist dosyası.",
                default=True,
                needs_value=True,
                value=DEFAULT_WORDLIST,
            ),
            _flag("-ic", "Wordlist içindeki yorum satırlarını yoksayar.", default=True),
            _flag("-recursion", "Bulunan alt dizinlere özyinelemeli girer."),
            _flag(
                "-fc",
                "Belirtilen HTTP durum kodlarını filtreler.",
                default=True,
                needs_value=True,
                value="404",
            ),
            _flag(
                "-t",
                "Eşzamanlı iş parçacığı (thread) sayısını belirler.",
                needs_value=True,
                value="50",
            ),
        ],
    },
    {
        "id": "nikto",
        "name": "Nikto",
        "category": CAT_WEB,
        "description": "Web sunucusu yapılandırma hatalarını ve bilinen zafiyetleri tarar.",
        "summary": "Nikto, web sunucularındaki tehlikeli dosya ve betikleri, güncel olmayan bileşenleri ve hatalı güvenlik yapılandırmalarını otomatik olarak tarayan kapsamlı bir web güvenlik aracıdır.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "nikto -h {target} {flags} {extra}",
        "flags": [
            _flag("-ssl", "Hedef portta SSL/TLS bağlantısını zorlar."),
            _flag(
                "-Tuning",
                "Tarama test gruplarını seçer (123: hızlı zafiyet taraması).",
                needs_value=True,
                value="123",
            ),
            _flag("-no404", "404 sayfa tahminini kapatır."),
        ],
    },
    {
        "id": "whatweb",
        "name": "WhatWeb",
        "category": CAT_WEB,
        "description": "Web sitesinin kullandığı teknoloji, CMS ve sunucu bilgisini bulur.",
        "summary": "WhatWeb, hedef web sitesinin kullandığı içerik yönetim sistemlerini (CMS), web sunucularını, JavaScript kütüphanelerini ve yazılım sürümlerini parmak izi analiziyle tespit eder.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "whatweb {flags} {extra} {target}",
        "flags": [
            _flag(
                "-a 1",
                "Pasif ve hızlı teknoloji tespiti yapar.",
                default=True,
                label="-a 1",
                group="aggr",
            ),
            _flag(
                "-a 3",
                "Agresif teknoloji tespiti yapar (daha fazla istek gönderir).",
                label="-a 3",
                group="aggr",
            ),
            _flag("-v", "Detaylı çıktı gösterir."),
        ],
    },
    {
        "id": "curl",
        "name": "HTTP Başlıkları (curl)",
        "category": CAT_WEB,
        "description": "Sunucunun döndürdüğü HTTP yanıt başlıklarını gösterir.",
        "summary": "curl, hedef URL'ye istek göndererek sunucu türü, yönlendirmeler, çerezler ve güvenlik başlıkları (CSP, HSTS vb.) gibi HTTP yanıt detaylarını hızlıca incelemenizi sağlar.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "curl -s {flags} {extra} {target}",
        "flags": [
            _flag("-I", "Yalnızca HTTP yanıt başlıklarını çeker.", default=True),
            _flag("-L", "HTTP yönlendirmelerini takip eder.", default=True),
            _flag("-k", "SSL sertifika doğrulamasını atlar."),
            _flag("-v", "Detaylı bağlantı ve TLS bilgisi gösterir."),
        ],
    },
    {
        "id": "wafw00f",
        "name": "Wafw00f",
        "category": CAT_WEB,
        "description": "Hedef web sitesinin arkasındaki WAF güvenlik duvarını tespit eder.",
        "summary": "Wafw00f, hedef uygulamaya özel HTTP istekleri gönderip yanıt imzalarını analiz ederek Cloudflare, Akamai veya ModSecurity gibi WAF çözümlerini belirler.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "wafw00f {flags} {extra} {target}",
        "flags": [
            _flag(
                "-a",
                "İlk eşleşmede durmadan tüm WAF türlerini tek tek test eder.",
                default=True,
            ),
            _flag("-v", "İstek ve tespit adımlarına dair detaylı çıktı gösterir."),
        ],
    },
    {
        "id": "httpx",
        "name": "Httpx",
        "category": CAT_WEB,
        "description": "Web sunucularını yoklayıp durum kodu, başlık ve teknoloji toplar.",
        "summary": "ProjectDiscovery Httpx, alan adı veya IP hedeflerinde aktif HTTP/HTTPS servislerini yoklayarak durum kodu, sayfa başlığı ve kullanılan teknolojileri hızlıca raporlar.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com veya 192.168.1.10",
        "command": "httpx -u {target} {flags} {extra}",
        "flags": [
            _flag(
                "-status-code",
                "Yanıttaki HTTP durum kodunu (200, 301, 403 vb.) gösterir.",
                default=True,
            ),
            _flag("-title", "Web sayfasının HTML başlığını (<title>) çeker.", default=True),
            _flag(
                "-tech-detect",
                "Kullanılan web sunucusu, framework ve teknolojileri tespit eder.",
                default=True,
            ),
            _flag("-silent", "Banner'ı gizleyip yalnızca sonuç satırlarını yazdırır."),
        ],
    },
    # --- Zafiyet & Exploit ---
    {
        "id": "sqlmap",
        "name": "SQLMap",
        "category": CAT_VULN,
        "description": "SQL enjeksiyon zafiyetlerini otomatik tespit ve istismar eder.",
        "summary": "SQLMap, web uygulamalarındaki parametre ve formlarda SQL enjeksiyon açıklarını otomatik olarak tespit etmek, doğrulamak ve yetkili testlerde veritabanı yapısını incelemek için kullanılır.",
        "example_target": "https://example.com/item.php?id=1",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com/item.php?id=1",
        "command": "sqlmap -u {target} {flags} {extra}",
        "flags": [
            _flag("--batch", "Sorulara otomatik varsayılan yanıt verir.", default=True),
            _flag("--dbs", "Erişilebilen veritabanlarını listeler."),
            _flag("--current-db", "Mevcut veritabanı adını çeker."),
            _flag("--forms", "Sayfadaki HTML formlarını otomatik tarar."),
            _flag(
                "--crawl",
                "Belirtilen derinlikte bağlantıları tarar.",
                needs_value=True,
                value="2",
                sep="=",
            ),
            _flag("--random-agent", "Rastgele HTTP User-Agent kullanır.", default=True),
            _flag(
                "--level",
                "Test derinliğini ayarlar (1-5).",
                needs_value=True,
                value="3",
                sep="=",
            ),
            _flag(
                "--risk",
                "Test risk seviyesini ayarlar (1-3).",
                needs_value=True,
                value="2",
                sep="=",
            ),
        ],
    },
    {
        "id": "wpscan",
        "name": "WPScan",
        "category": CAT_VULN,
        "description": "WordPress sitelerinde eklenti, tema ve kullanıcı zafiyetleri arar.",
        "summary": "WPScan, WordPress tabanlı sitelerde bilinen eklenti, tema ve çekirdek zafiyetlerini tespit etmek ve kullanıcı hesaplarını numaralandırmak için geliştirilmiş özel güvenlik tarayıcısıdır.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "wpscan --url {target} {flags} {extra}",
        "flags": [
            _flag(
                "--enumerate u",
                "WordPress kullanıcı adlarını numaralandırır.",
                group="enum",
            ),
            _flag(
                "--enumerate vp",
                "Zafiyetli eklentileri (vulnerable plugins) tespit eder.",
                default=True,
                group="enum",
            ),
            _flag("--random-user-agent", "Rastgele tarayıcı kimliği kullanır.", default=True),
        ],
    },
    {
        "id": "searchsploit",
        "name": "Searchsploit",
        "category": CAT_VULN,
        "description": "Yerel Exploit-DB arşivinde yazılım ve sürüm arar.",
        "summary": "Searchsploit, çevrimdışı Exploit-DB veritabanında belirli bir yazılım adı veya sürümü için yayımlanmış açıkları ve PoC kodlarını hızlıca aramanızı sağlar.",
        "example_target": "apache 2.4",
        "target_type": TARGET_KEYWORD,
        "placeholder": "apache 2.4",
        "command": "searchsploit {flags} {extra} {target}",
        "flags": [
            _flag("--www", "Exploit-DB web bağlantılarını gösterir."),
            _flag("-j", "Sonuçları JSON biçiminde döndürür."),
        ],
    },
    {
        "id": "nuclei",
        "name": "Nuclei",
        "category": CAT_VULN,
        "description": "Şablon tabanlı hızlı zafiyet ve yanlış yapılandırma tarayıcısı.",
        "summary": "Nuclei, YAML tabanlı güncel topluluk şablonlarını kullanarak web uygulamaları, API'ler ve servislerde bilinen CVE'leri ve yapılandırma açıklarını yüksek hızda tarar.",
        "example_target": "https://example.com",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com",
        "command": "nuclei -u {target} {flags} {extra}",
        "flags": [
            _flag(
                "-severity",
                "Sadece belirtilen önem derecesindeki (ör. critical,high) zafiyetleri tarar.",
                default=True,
                needs_value=True,
                value="critical,high",
            ),
            _flag(
                "-silent",
                "Başlangıç bilgisini gizleyip yalnızca tespit edilen bulguları gösterir.",
            ),
            _flag(
                "-rl",
                "Saniyede gönderilecek maksimum istek sayısını (rate-limit) sınırlar.",
                default=True,
                needs_value=True,
                value="50",
            ),
        ],
    },
    {
        "id": "dalfox",
        "name": "Dalfox",
        "category": CAT_VULN,
        "description": "Otomatik XSS keşfi ve parametre analiz aracı.",
        "summary": "Dalfox, web URL'lerindeki parametreleri ve DOM kaynaklarını analiz ederek Reflected ve DOM tabanlı XSS zafiyetlerini hızlı biçimde tespit ve doğrulama amacıyla kullanılır.",
        "example_target": "https://example.com/search.php?q=test",
        "target_type": TARGET_URL,
        "placeholder": "https://example.com/search.php?q=test",
        "command": "dalfox url {target} {flags} {extra}",
        "flags": [
            _flag(
                "--silence",
                "Banner ve ilerleme mesajlarını gizleyip yalnızca bulguları gösterir.",
            ),
            _flag(
                "--skip-bav",
                "Hızlı XSS taraması için ek analiz testlerini (BAV) atlar.",
                default=True,
            ),
            _flag(
                "--mining-dom",
                "Sayfa kaynağındaki DOM tabanlı XSS parametrelerini keşfeder ve tarar.",
                default=True,
            ),
        ],
    },
    # --- Şifre Kırma & Brute Force ---
    {
        "id": "fcrackzip",
        "name": "fcrackzip",
        "category": CAT_CRACK,
        "description": "Şifreli ZIP arşivlerinde sözlük veya kaba kuvvetle şifre arar.",
        "summary": "fcrackzip, parola korumalı ZIP arşivlerinin şifresini hızlıca test etmek için kullanılan, RockYou gibi kelime listeleri ve unzip doğrulaması destekleyen bir araçtır.",
        "example_target": "/home/kali/sifreli.zip",
        "target_type": TARGET_FILE,
        "placeholder": "Şifreli ZIP dosyasını seçin",
        "command": "fcrackzip {flags} {extra} {target}",
        "flags": [
            _flag("-u", "Bulunan aday şifreyi unzip ile deneyerek doğrular.", default=True),
            _flag(
                "-D",
                "Sözlük (wordlist) tabanlı parola deneme modunu etkinleştirir.",
                default=True,
            ),
            _flag(
                "-p",
                "RockYou veya seçilen kelime listesi dosyasını kullanır.",
                default=True,
                needs_value=True,
                value=ROCKYOU_WORDLIST,
            ),
            _flag("-v", "Arşiv ve parola deneme sürecine dair detaylı çıktı gösterir."),
        ],
    },
    {
        "id": "john",
        "name": "John the Ripper",
        "category": CAT_CRACK,
        "description": "Hash dosyalarında CPU tabanlı şifre kırma ve analiz yapar.",
        "summary": "John the Ripper, çok sayıda hash ve arşiv formatını destekleyen, sözlük saldırıları ve kural tabanlı dönüşümlerle zayıf parolaları tespit eden klasik şifre kırma aracıdır.",
        "example_target": "/home/kali/hashes.txt",
        "target_type": TARGET_FILE,
        "placeholder": "Hash dosyasını seçin",
        "command": "john {flags} {extra} {target}",
        "flags": [
            _flag(
                "--wordlist",
                "Belirtilen kelime listesiyle (ör. RockYou) şifre kırma uygular.",
                default=True,
                needs_value=True,
                value=ROCKYOU_WORDLIST,
                sep="=",
                group="mode",
            ),
            _flag(
                "--show",
                "Hedef dosya için daha önce kırılmış şifreleri gösterir.",
                group="mode",
            ),
            _flag(
                "--format",
                "Hash formatını (ör. raw-md5) açıkça zorlar.",
                needs_value=True,
                value="raw-md5",
                sep="=",
            ),
        ],
    },
    {
        "id": "hashcat",
        "name": "Hashcat",
        "category": CAT_CRACK,
        "description": "GPU/CPU hızlandırmalı yüksek performanslı hash kırma aracı.",
        "summary": "Hashcat, yüzlerce özet ve şifreli arşiv formatı için GPU/CPU gücüyle yüksek hızlı sözlük ve kaba kuvvet saldırıları gerçekleştiren gelişmiş parola kurtarma aracıdır.",
        "example_target": "/home/kali/hashes.txt",
        "target_type": TARGET_FILE,
        "placeholder": "Hash dosyasını seçin",
        "command": "hashcat {flags} {target} {post_flags} {extra}",
        "flags": [
            _flag(
                "-m 0",
                "MD5 hash kırma modunu (-m 0) seçer.",
                default=True,
                group="hash_mode",
            ),
            _flag("-m 100", "SHA1 hash kırma modunu (-m 100) seçer.", group="hash_mode"),
            _flag(
                "-m 17200",
                "PKZIP şifreli arşiv kırma modunu (-m 17200) seçer.",
                group="hash_mode",
            ),
            _flag(
                "-a 0",
                "Belirtilen kelime listesiyle sözlük (wordlist) saldırısı uygular.",
                default=True,
                needs_value=True,
                value=ROCKYOU_WORDLIST,
                group="action",
                value_after_target=True,
            ),
            _flag(
                "--show",
                "Daha önce kırılmış olan hash sonuçlarını gösterir.",
                group="action",
            ),
        ],
    },
    {
        "id": "hydra",
        "name": "Hydra",
        "category": CAT_CRACK,
        "description": "SSH, FTP ve ağ servislerinde paralel parola denemesi yapar.",
        "summary": "THC-Hydra, SSH, FTP, HTTP ve veritabanı gibi ağ protokolleri üzerinde hızlı ve paralel kimlik doğrulama / parola gücü testleri yapmak için kullanılan brute-force aracıdır.",
        "example_target": "192.168.1.10",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.10 veya example.com",
        "command": "hydra {flags} {extra} {target} {post_flags}",
        "flags": [
            _flag(
                "-l",
                "Denenecek tekil kullanıcı adını belirler.",
                default=True,
                needs_value=True,
                value="admin",
            ),
            _flag(
                "-P",
                "Denenecek parola listesi (wordlist) dosyasını belirler.",
                default=True,
                needs_value=True,
                value=ROCKYOU_WORDLIST,
            ),
            _flag(
                "-t",
                "Eşzamanlı paralel bağlantı sayısını belirler.",
                default=True,
                needs_value=True,
                value="4",
            ),
            _flag("-V", "Her kullanıcı adı ve parola denemesini ekranda canlı gösterir."),
            _flag(
                "ssh",
                "Hedefin SSH servisine yönelik parola denemesi yapar.",
                default=True,
                after_target=True,
                group="service",
            ),
        ],
    },
    {
        "id": "medusa",
        "name": "Medusa",
        "category": CAT_CRACK,
        "description": "Modüler ve hızlı paralel ağ giriş deneme aracı.",
        "summary": "Medusa, çoklu servis modülleri (SSH, FTP, SMB vb.) ve thread tabanlı paralellik ile hedef sistemlerdeki kimlik doğrulama servislerini test eden hızlı bir brute-force aracıdır.",
        "example_target": "192.168.1.10",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.10",
        "command": "medusa -h {target} {flags} {extra}",
        "flags": [
            _flag(
                "-u",
                "Denenecek tekil kullanıcı adını belirler.",
                default=True,
                needs_value=True,
                value="admin",
            ),
            _flag(
                "-P",
                "Denenecek parola listesi (wordlist) dosyasını belirler.",
                default=True,
                needs_value=True,
                value=ROCKYOU_WORDLIST,
            ),
            _flag(
                "-M",
                "Hedeflenecek servis modülünü (ör. ssh, ftp, smbnt) seçer.",
                default=True,
                needs_value=True,
                value="ssh",
            ),
            _flag(
                "-t",
                "Eşzamanlı çalışacak iş parçacığı (thread) sayısını belirler.",
                default=True,
                needs_value=True,
                value="4",
            ),
        ],
    },
    {
        "id": "hashid",
        "name": "Hash-Identifier (hashid)",
        "category": CAT_CRACK,
        "description": "Verilen hash değerinin olası algoritmasını ve modlarını belirler.",
        "summary": "Hash-Identifier (hashid / haiti), girilen ham özet (hash) metninin MD5, SHA1, bcrypt gibi hangi algoritmaya ait olabileceğini belirleyip Hashcat ve John format karşılıklarını listeler.",
        "example_target": "5d41402abc4b2a76b9719d911017c592",
        "target_type": TARGET_RAW,
        "placeholder": "5d41402abc4b2a76b9719d911017c592",
        "command": "hashid {flags} {extra} {target}",
        "flags": [
            _flag(
                "-m",
                "Tespit edilen özet türü için Hashcat mod numarasını (-m) gösterir.",
                default=True,
            ),
            _flag(
                "-j",
                "Tespit edilen özet türü için John the Ripper format adını gösterir.",
                default=True,
            ),
        ],
    },
    # --- DNS & OSINT ---
    {
        "id": "sherlock",
        "name": "Sherlock",
        "category": CAT_OSINT,
        "description": "Kullanıcı adını yüzlerce sosyal ağ ve sitede arar.",
        "summary": "Sherlock, verilen bir kullanıcı adının yüzlerce sosyal medya platformu ve web sitesinde kayıtlı olup olmadığını kontrol eden bir OSINT (açık kaynak istihbaratı) aracıdır.",
        "example_target": "kullaniciadi",
        "target_type": TARGET_USERNAME,
        "placeholder": "kullaniciadi",
        "command": "sherlock {flags} {extra} {target}",
        "flags": [
            _flag("--print-found", "Sadece bulunan hesapları gösterir.", default=True),
            _flag(
                "--timeout",
                "Site başına bekleme süresini (saniye) belirler.",
                default=True,
                needs_value=True,
                value="10",
            ),
            _flag("--nsfw", "NSFW sitelerini de aramaya dahil eder."),
            _flag("--tor", "İstekleri Tor ağı üzerinden gönderir."),
            _flag("--csv", "Sonuçları CSV dosyası olarak kaydeder."),
        ],
    },
    {
        "id": "whois",
        "name": "WHOIS Sorgusu",
        "category": CAT_OSINT,
        "description": "Alan adı kayıt, sahip ve nameserver bilgilerini getirir.",
        "summary": "WHOIS, alan adları ve IP blokları hakkında kayıt kuruluşu, tarih bilgileri, iletişim kayıtları ve yetkili nameserver sunucularını sorgulamak için kullanılır.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "whois {flags} {extra} {target}",
        "flags": [
            _flag("-H", "Kayıt kuruluşlarının yasal uyarı ve feragatname metinlerini gizler."),
            _flag("-I", "Önce IANA sunucusunu sorgulayarak yetkili WHOIS sunucusunu izler."),
            _flag("--verbose", "Sorgu ve yönlendirme adımlarını ayrıntılı gösterir."),
        ],
    },
    {
        "id": "dig",
        "name": "DNS Kayıtları (dig)",
        "category": CAT_OSINT,
        "description": "Hedefin DNS kayıtlarını tür bazında sorgular.",
        "summary": "dig (Domain Information Groper), bir alan adına ait A, MX, TXT, NS gibi DNS kayıtlarını doğrudan sorgulayıp teknik yanıtları analiz etmek için kullanılan güçlü bir DNS aracıdır.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "dig {target} {flags} {extra}",
        "flags": [
            _flag("ANY", "Tüm mevcut DNS kayıtlarını ister.", group="qtype"),
            _flag("A", "IPv4 adres kayıtlarını sorgular.", default=True, group="qtype"),
            _flag("MX", "Mail sunucusu kayıtlarını sorgular.", group="qtype"),
            _flag("TXT", "TXT (SPF/DMARC/doğrulama) kayıtlarını sorgular.", group="qtype"),
            _flag("NS", "Yetkili name server kayıtlarını sorgular.", group="qtype"),
            _flag("+short", "Yalnızca kısa sonuç satırlarını gösterir."),
        ],
    },
    {
        "id": "subfinder",
        "name": "Subfinder",
        "category": CAT_OSINT,
        "description": "Pasif kaynaklarla alan adına ait alt alan adlarını keşfeder.",
        "summary": "Subfinder, hedef alan adına aktif trafik göndermeden çeşitli pasif kaynaklar ve API'ler aracılığıyla geçerli alt alan adlarını (subdomain) hızlıca keşfetmek için kullanılır.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "subfinder -d {target} {flags} {extra}",
        "flags": [
            _flag("-silent", "Yalnızca bulunan subdomainleri yazdırır.", default=True),
            _flag("-all", "Tüm mevcut pasif kaynakları kullanır."),
        ],
    },
    {
        "id": "theharvester",
        "name": "theHarvester",
        "category": CAT_OSINT,
        "description": "E-posta, alt alan adı, IP ve kişi bilgilerini OSINT ile toplar.",
        "summary": "theHarvester, keşif aşamasında hedef kuruluşa ait e-posta adresleri, alt alan adları, sunucu adları ve IP adreslerini açık kaynak veri sağlayıcılarından toplar.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "theHarvester -d {target} {flags} {extra}",
        "flags": [
            _flag(
                "-b all",
                "Desteklenen tüm açık kaynak veri sağlayıcılarını tarar.",
                group="source",
            ),
            _flag(
                "-b duckduckgo",
                "API anahtarı gerektirmeden DuckDuckGo arama kaynağını kullanır.",
                default=True,
                group="source",
            ),
            _flag(
                "-l",
                "Toplanacak maksimum sonuç sayısını sınırlar.",
                default=True,
                needs_value=True,
                value="100",
            ),
        ],
    },
    {
        "id": "dnsrecon",
        "name": "DNSRecon",
        "category": CAT_OSINT,
        "description": "Standart DNS sorgusu, Zone Transfer ve brute-force keşfi yapar.",
        "summary": "DNSRecon, alan adı kayıtlarını ayrıntılı numaralandırmak, yetkili sunucularda Zone Transfer (AXFR) zafiyetini test etmek ve kelime listesiyle subdomain keşfetmek için kullanılır.",
        "example_target": "example.com",
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "dnsrecon -d {target} {flags} {extra}",
        "flags": [
            _flag(
                "-t std",
                "SOA, NS, A, AAAA, MX ve TXT gibi standart DNS kayıtlarını sorgular.",
                default=True,
                group="scan_type",
            ),
            _flag(
                "-t axfr",
                "Yetkili DNS sunucularında Zone Transfer (AXFR) zafiyetini test eder.",
                group="scan_type",
            ),
            _flag(
                "-t brt",
                "Kelime listesiyle alt alan adı (subdomain) brute-force taraması yapar.",
                group="scan_type",
            ),
        ],
    },
    # --- Dosya & Forensics ---
    {
        "id": "exiftool",
        "name": "ExifTool",
        "category": CAT_FILE,
        "description": "Görsel ve belge dosyalarındaki meta verileri inceler.",
        "summary": "ExifTool, fotoğraf, PDF ve diğer belge dosyalarının içine gömülü kamera modeli, GPS konumu, yazar adı ve oluşturulma tarihi gibi meta verileri okumak ve analiz etmek için kullanılır.",
        "example_target": "/home/kali/fotograf.jpg",
        "target_type": TARGET_FILE,
        "placeholder": "İncelenecek dosya yolunu seçin",
        "command": "exiftool {flags} {extra} {target}",
        "flags": [
            _flag("-a", "Tekrarlanan meta veri etiketlerini de gösterir."),
            _flag("-u", "Bilinmeyen etiketleri çıktıda gösterir."),
        ],
    },
    {
        "id": "binwalk",
        "name": "Binwalk",
        "category": CAT_FILE,
        "description": "Firmware ve ikili dosyalarda gömülü içerik analiz eder.",
        "summary": "Binwalk, firmware imajları ve ikili (binary) dosyalar içinde gizlenmiş dosya sistemlerini, sıkıştırılmış arşivleri ve gömülü dosyaları imza analiziyle bulup çıkarmak için kullanılır.",
        "example_target": "/home/kali/firmware.bin",
        "target_type": TARGET_FILE,
        "placeholder": "Firmware veya ikili dosya seçin",
        "command": "binwalk {flags} {extra} {target}",
        "flags": [
            _flag("-e", "Gömülü dosyaları otomatik olarak çıkarır."),
            _flag("-M", "Çıkarılan dosyaları özyinelemeli tarar (-e ile birlikte kullanılır)."),
        ],
    },
    {
        "id": "strings",
        "name": "Strings",
        "category": CAT_FILE,
        "description": "İkili dosyalar içindeki okunabilir metin dizelerini ayıklar.",
        "summary": "Strings, yürütülebilir veya ikili dosyalar içerisindeki okunabilir ASCII/Unicode metinleri ayıklayarak sabit URL'ler, anahtar kelimeler veya hata mesajları hakkında hızlı ipuçları sunar.",
        "example_target": "/home/kali/uygulama.bin",
        "target_type": TARGET_FILE,
        "placeholder": "Dosya yolunu seçin",
        "command": "strings {flags} {extra} {target}",
        "flags": [
            _flag(
                "-n",
                "Gösterilecek en kısa metin uzunluğunu belirler.",
                default=True,
                needs_value=True,
                value="8",
            ),
        ],
    },
    {
        "id": "steghide",
        "name": "Steghide",
        "category": CAT_FILE,
        "description": "Görsel ve ses dosyalarındaki gizli (steganografik) verileri inceler.",
        "summary": "Steghide, JPEG, BMP, WAV ve AU dosyalarının içine gizlenmiş verileri tespit etmek, kapasite bilgisini okumak ve bilinen veya boş parola ile dışa aktarmak için kullanılır.",
        "example_target": "/home/kali/gizli.jpg",
        "target_type": TARGET_FILE,
        "placeholder": "JPEG / BMP / WAV dosyasını seçin",
        "command": "steghide {flags} {target} {post_flags} {extra}",
        "flags": [
            _flag(
                "extract -sf",
                "Dosyadaki gizli veriyi çalışma dizinine çıkarır.",
                default=True,
                group="subcmd",
            ),
            _flag(
                "info",
                "Dosya hakkındaki kapasite ve steganografi bilgisini gösterir.",
                group="subcmd",
            ),
            _flag(
                '-p ""',
                "Parola istemini atlayarak boş şifre ile deneme yapar.",
                default=True,
                after_target=True,
            ),
        ],
    },
    {
        "id": "zsteg",
        "name": "zsteg",
        "category": CAT_FILE,
        "description": "PNG ve BMP görsellerde LSB steganografi verisi arar.",
        "summary": "zsteg, sıkıştırmasız PNG ve BMP görsellerinin renk kanalları ve en düşük anlamlı bitlerinde (LSB) saklanmış gizli metinleri veya gömülü dosyaları otomatik tarar.",
        "example_target": "/home/kali/gorsel.png",
        "target_type": TARGET_FILE,
        "placeholder": "PNG veya BMP görselini seçin",
        "command": "zsteg {flags} {extra} {target}",
        "flags": [
            _flag(
                "-a",
                "Tüm bit ve renk kanalı yöntemleriyle kapsamlı tarama yapar.",
                default=True,
            ),
            _flag("-v", "Tespit edilen gizli veri blokları hakkında detaylı çıktı gösterir."),
        ],
    },
    {
        "id": "tshark",
        "name": "Tshark",
        "category": CAT_FILE,
        "description": "PCAP ağ yakalama dosyalarını filtreleyerek terminalde analiz eder.",
        "summary": "Tshark (Wireshark'ın komut satırı sürümü), kaydedilmiş PCAP/PCAPNG trafik dosyalarını HTTP, DNS veya TCP filtreleriyle hızlıca incelemek ve paket ayrıntılarını dökmek için kullanılır.",
        "example_target": "/home/kali/trafik.pcap",
        "example_flags": ["-Y http"],
        "target_type": TARGET_FILE,
        "placeholder": "PCAP / PCAPNG dosyasını seçin",
        "command": "tshark -r {target} {flags} {extra}",
        "flags": [
            _flag(
                "-Y http",
                "Sadece HTTP protokol trafiğini filtreleyerek gösterir.",
                group="filter",
            ),
            _flag(
                "-Y dns",
                "Sadece DNS sorgu ve yanıt paketlerini gösterir.",
                group="filter",
            ),
            _flag(
                "-Y tcp",
                "Sadece TCP paketlerini filtreleyerek listeler.",
                group="filter",
            ),
            _flag(
                "-V",
                "Paketlerin tüm protokol katmanı detaylarını tam olarak gösterir.",
            ),
        ],
    },
]

for _idx, _tool in enumerate(TOOLS):
    _tool.setdefault("accent", "green" if _idx % 2 == 0 else "blue")
    _tool.setdefault("requires_root", False)


def is_root_user() -> bool:
    """Uygulama halihazırda root yetkisiyle çalışıyorsa True döner."""
    return hasattr(os, "geteuid") and os.geteuid() == 0


def sanitize_target(target_type: str, raw: str) -> str:
    """Hedef girdisini aracın beklediği biçime göre temizler."""
    if target_type == TARGET_NONE:
        return ""
    if target_type == TARGET_RAW:
        return raw if raw.strip() else ""

    s = raw.strip()
    if not s:
        return ""

    if target_type == TARGET_DOMAIN_OR_IP:
        if _CIDR_RE.match(s):
            return s
        s = _SCHEME_RE.sub("", s)
        for sep in ("/", "?", "#"):
            idx = s.find(sep)
            if idx != -1:
                s = s[:idx]
        if "@" in s:
            s = s.rsplit("@", 1)[-1]
        if s.startswith("["):
            end_bracket = s.find("]")
            if end_bracket != -1:
                s = s[1:end_bracket]
        elif s.count(":") == 1:
            host, _port = s.split(":", 1)
            s = host
        return s.strip()

    if target_type == TARGET_URL:
        if not _SCHEME_RE.match(s):
            s = "https://" + s.lstrip("/")
        if "?" not in s and "#" not in s:
            match = _SCHEME_RE.match(s)
            scheme = match.group(0) if match else ""
            rest = s[len(scheme):]
            if "/" in rest:
                host, path = rest.split("/", 1)
                path = path.rstrip("/")
                s = f"{scheme}{host}/{path}" if path else f"{scheme}{host}"
        return s.strip()

    if target_type == TARGET_FILE:
        if len(s) >= 2 and s[0] == s[-1] and s[0] in ('"', "'"):
            s = s[1:-1]
        return os.path.expanduser(s.strip())

    if target_type == TARGET_USERNAME:
        return "".join(s.split()).lstrip("@")

    if target_type == TARGET_KEYWORD:
        return " ".join(s.split())

    return s


def validate_target(target_type: str, target: str) -> str | None:
    """Temizlenmiş hedef girdisini doğrular. Hata varsa Türkçe mesaj, geçerliyse None döner."""
    if target_type == TARGET_NONE:
        return None

    empty_messages = {
        TARGET_DOMAIN_OR_IP: "Lütfen bir hedef (IP / domain) girin.",
        TARGET_URL: "Lütfen bir URL girin.",
        TARGET_FILE: "Lütfen bir dosya seçin.",
        TARGET_USERNAME: "Lütfen bir kullanıcı adı girin.",
        TARGET_KEYWORD: "Lütfen bir arama terimi girin.",
        TARGET_RAW: "Lütfen bir metin veya hash değeri girin.",
    }
    if not target:
        return empty_messages.get(target_type, "Lütfen bir hedef girin.")

    if target_type == TARGET_RAW:
        return None

    if target_type in (TARGET_DOMAIN_OR_IP, TARGET_URL, TARGET_USERNAME):
        if any(ch.isspace() for ch in target):
            return "Hedef boşluk içeremez."

    if target_type == TARGET_KEYWORD:
        if any(word.startswith("-") for word in target.split()):
            return "Hedef '-' ile başlayamaz."
    elif target.startswith("-"):
        return "Hedef '-' ile başlayamaz."

    if target_type == TARGET_FILE and not os.path.isfile(target):
        return f"Dosya bulunamadı: {target}"

    return None


def parse_extra(extra: str) -> list[str]:
    """Kullanıcının elle yazdığı ekstra flag metnini argüman listesine ayırır."""
    cleaned = extra.strip()
    if not cleaned:
        return []
    return shlex.split(cleaned)


def flag_to_args(flag_def: dict[str, Any], value: str = "") -> list[str]:
    """Tek bir flag tanımını güvenli argv token listesine dönüştürür."""
    flag = str(flag_def["flag"])
    if flag_def.get("needs_value"):
        val = value.strip()
        if flag_def.get("sep", " ") == "=":
            return [f"{flag}={val}"]
        return [flag, val]
    return shlex.split(flag)


def default_selection(tool: dict[str, Any]) -> list[tuple[dict[str, Any], str]]:
    """Aracın varsayılan olarak seçili flag listesini döndürür."""
    return [
        (flag_def, str(flag_def.get("value", "")))
        for flag_def in tool.get("flags", [])
        if flag_def.get("default")
    ]


def build_args(
    tool: dict[str, Any],
    target: str,
    selected: list[tuple[dict[str, Any], str]] | None = None,
    extra: str = "",
    use_pkexec: bool = True,
) -> list[str]:
    """Şablonu token'lara ayırıp flag, ekstra ve hedef değerlerini güvenli argv olarak birleştirir."""
    active_flags = default_selection(tool) if selected is None else selected
    extra_args = parse_extra(extra)
    target_type = tool.get("target_type", TARGET_DOMAIN_OR_IP)

    pre_args: list[str] = []
    before_target_args: list[str] = []
    post_args: list[str] = []
    for flag_def, value in active_flags:
        if flag_def.get("after_target"):
            post_args.extend(flag_to_args(flag_def, value))
        elif flag_def.get("before_target"):
            before_target_args.extend(flag_to_args(flag_def, value))
        elif flag_def.get("value_after_target"):
            pre_args.extend(shlex.split(str(flag_def["flag"])))
            val = value.strip()
            if val:
                post_args.append(val)
        else:
            pre_args.extend(flag_to_args(flag_def, value))

    args: list[str] = []
    before_target_placed = False
    has_post_placeholder = False
    for token in shlex.split(tool["command"]):
        if token == "{flags}":
            args.extend(pre_args)
        elif token == "{post_flags}":
            has_post_placeholder = True
            args.extend(post_args)
        elif token == "{extra}":
            args.extend(extra_args)
        elif token == "{target}":
            if before_target_args and not before_target_placed:
                args.extend(before_target_args)
                before_target_placed = True
            if target_type != TARGET_NONE and target:
                if target_type == TARGET_KEYWORD or tool.get("split_target"):
                    args.extend(target.split())
                else:
                    args.append(target)
        elif "{target}" in token:
            if before_target_args and not before_target_placed:
                args.extend(before_target_args)
                before_target_placed = True
            if target_type != TARGET_NONE and target:
                args.append(token.replace("{target}", target))
        else:
            args.append(token)

    if before_target_args and not before_target_placed:
        args.extend(before_target_args)
    if post_args and not has_post_placeholder:
        args.extend(post_args)

    if (
        use_pkexec
        and bool(tool.get("requires_root"))
        and not is_root_user()
        and args
        and args[0] != "pkexec"
    ):
        args = ["pkexec", *args]
    return args


def build_command(
    tool: dict[str, Any],
    target: str,
    selected: list[tuple[dict[str, Any], str]] | None = None,
    extra: str = "",
    use_pkexec: bool = True,
) -> str:
    """Önizleme ve terminal kaydı için güvenli argüman listesini komut metnine dönüştürür."""
    return shlex.join(
        build_args(tool, target, selected=selected, extra=extra, use_pkexec=use_pkexec)
    )


def example_command(tool: dict[str, Any]) -> str:
    """Parametre rehberi için gerçekçi ve geçerli bir örnek komut satırı üretir."""
    default_targets = {
        TARGET_DOMAIN_OR_IP: "example.com",
        TARGET_URL: "https://example.com",
        TARGET_FILE: "/home/kali/ornek.bin",
        TARGET_USERNAME: "kullaniciadi",
        TARGET_KEYWORD: "apache 2.4",
        TARGET_RAW: "5d41402abc4b2a76b9719d911017c592",
        TARGET_NONE: "",
    }
    target_type = str(tool.get("target_type", ""))
    if target_type == TARGET_NONE:
        target = ""
    else:
        target = str(tool.get("example_target") or "").strip()
        if not target:
            target = default_targets.get(target_type, "example.com")

    flags = tool.get("flags", [])
    example_values: dict[str, str] = tool.get("example_values", {})
    example_flag_names = tool.get("example_flags")
    if example_flag_names:
        wanted = set(example_flag_names)
        selected = [
            (
                flag_def,
                str(example_values.get(str(flag_def["flag"]), flag_def.get("value", ""))),
            )
            for flag_def in flags
            if str(flag_def["flag"]) in wanted
        ]
    else:
        selected = default_selection(tool)
        if not selected and flags:
            first = flags[0]
            first_name = str(first["flag"])
            selected = [(first, str(example_values.get(first_name, first.get("value", ""))))]

    return build_command(tool, target, selected=selected)
