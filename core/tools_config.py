"""KaliDeck keşif araçları yapılandırması, hedef temizleme/doğrulama ve güvenli komut üretimi."""

from __future__ import annotations

import os
import re
import shlex
from typing import Any

CATEGORY_ALL = "Tümü"
CAT_NETWORK = "Ağ & Keşif"
CAT_WEB = "Web Tarama"
CAT_VULN = "Zafiyet & Exploit"
CAT_OSINT = "DNS & OSINT"
CAT_FILE = "Dosya & Forensics"

CATEGORIES: list[str] = [
    CATEGORY_ALL,
    CAT_NETWORK,
    CAT_WEB,
    CAT_VULN,
    CAT_OSINT,
    CAT_FILE,
]

TARGET_DOMAIN_OR_IP = "domain_or_ip"
TARGET_URL = "url"
TARGET_FILE = "file"
TARGET_USERNAME = "username"
TARGET_KEYWORD = "keyword"

DEFAULT_WORDLIST = "/usr/share/wordlists/dirb/common.txt"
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
    }


TOOLS: list[dict[str, Any]] = [
    # --- Ağ & Keşif ---
    {
        "id": "nmap",
        "name": "Nmap",
        "category": CAT_NETWORK,
        "description": "Ağ keşfi, port taraması ve servis/versiyon tespiti yapar.",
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
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "192.168.1.10",
        "command": "enum4linux {flags} {extra} {target}",
        "flags": [
            _flag("-a", "Tüm temel SMB taramalarını çalıştırır.", default=True),
            _flag("-U", "Kullanıcı listesini sorgular."),
            _flag("-S", "Paylaşım (share) listesini sorgular."),
        ],
    },
    # --- Web Tarama ---
    {
        "id": "gobuster",
        "name": "Gobuster (dir)",
        "category": CAT_WEB,
        "description": "Hedef web sunucusunda gizli dizin ve dosya arar.",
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
    # --- Zafiyet & Exploit ---
    {
        "id": "sqlmap",
        "name": "SQLMap",
        "category": CAT_VULN,
        "description": "SQL enjeksiyon zafiyetlerini otomatik tespit ve istismar eder.",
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
        "target_type": TARGET_KEYWORD,
        "placeholder": "apache 2.4",
        "command": "searchsploit {flags} {extra} {target}",
        "flags": [
            _flag("--www", "Exploit-DB web bağlantılarını gösterir."),
            _flag("-j", "Sonuçları JSON biçiminde döndürür."),
        ],
    },
    # --- DNS & OSINT ---
    {
        "id": "sherlock",
        "name": "Sherlock",
        "category": CAT_OSINT,
        "description": "Kullanıcı adını yüzlerce sosyal ağ ve sitede arar.",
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
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "whois {extra} {target}",
        "flags": [],
    },
    {
        "id": "dig",
        "name": "DNS Kayıtları (dig)",
        "category": CAT_OSINT,
        "description": "Hedefin DNS kayıtlarını tür bazında sorgular.",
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
        "target_type": TARGET_DOMAIN_OR_IP,
        "placeholder": "example.com",
        "command": "subfinder -d {target} {flags} {extra}",
        "flags": [
            _flag("-silent", "Yalnızca bulunan subdomainleri yazdırır.", default=True),
            _flag("-all", "Tüm mevcut pasif kaynakları kullanır."),
        ],
    },
    # --- Dosya & Forensics ---
    {
        "id": "exiftool",
        "name": "ExifTool",
        "category": CAT_FILE,
        "description": "Görsel ve belge dosyalarındaki meta verileri inceler.",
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
]

for _idx, _tool in enumerate(TOOLS):
    _tool.setdefault("accent", "green" if _idx % 2 == 0 else "blue")


def sanitize_target(target_type: str, raw: str) -> str:
    """Hedef girdisini aracın beklediği biçime göre temizler."""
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
    empty_messages = {
        TARGET_DOMAIN_OR_IP: "Lütfen bir hedef (IP / domain) girin.",
        TARGET_URL: "Lütfen bir URL girin.",
        TARGET_FILE: "Lütfen bir dosya seçin.",
        TARGET_USERNAME: "Lütfen bir kullanıcı adı girin.",
        TARGET_KEYWORD: "Lütfen bir arama terimi girin.",
    }
    if not target:
        return empty_messages.get(target_type, "Lütfen bir hedef girin.")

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
) -> list[str]:
    """Şablonu token'lara ayırıp flag, ekstra ve hedef değerlerini güvenli argv olarak birleştirir."""
    active_flags = default_selection(tool) if selected is None else selected
    extra_args = parse_extra(extra)
    target_type = tool.get("target_type", TARGET_DOMAIN_OR_IP)

    args: list[str] = []
    for token in shlex.split(tool["command"]):
        if token == "{flags}":
            for flag_def, value in active_flags:
                args.extend(flag_to_args(flag_def, value))
        elif token == "{extra}":
            args.extend(extra_args)
        elif token == "{target}" and target_type == TARGET_KEYWORD:
            args.extend(target.split())
        else:
            args.append(token.replace("{target}", target))
    return args


def build_command(
    tool: dict[str, Any],
    target: str,
    selected: list[tuple[dict[str, Any], str]] | None = None,
    extra: str = "",
) -> str:
    """Önizleme ve terminal kaydı için güvenli argüman listesini komut metnine dönüştürür."""
    return shlex.join(build_args(tool, target, selected=selected, extra=extra))
