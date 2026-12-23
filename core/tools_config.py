"""ReconDeck keşif araçları yapılandırması, hedef doğrulama ve güvenli komut oluşturma."""

from __future__ import annotations

import shlex

TOOLS: list[dict[str, str]] = [
    {
        "id": "nmap_quick",
        "name": "Nmap Hızlı Tarama",
        "description": "En yaygın 100 TCP portunu hızlıca tarar.",
        "placeholder": "192.168.1.1 veya example.com",
        "command": "nmap -T4 -F {target}",
        "accent": "green",
    },
    {
        "id": "gobuster_dir",
        "name": "Gobuster Dizin",
        "description": "Hedef web sunucusunda gizli dizin ve dosya arar.",
        "placeholder": "https://example.com",
        "command": "gobuster dir -u {target} -w /usr/share/wordlists/dirb/common.txt",
        "accent": "blue",
    },
    {
        "id": "whois",
        "name": "WHOIS Sorgusu",
        "description": "Alan adı kayıt, sahip ve nameserver bilgilerini getirir.",
        "placeholder": "example.com",
        "command": "whois {target}",
        "accent": "green",
    },
    {
        "id": "dig_dns",
        "name": "DNS Kayıtları (dig)",
        "description": "Hedefin DNS kayıtlarını ayrıntılı olarak sorgular.",
        "placeholder": "example.com",
        "command": "dig {target} ANY +noall +answer",
        "accent": "blue",
    },
    {
        "id": "curl_headers",
        "name": "HTTP Başlıkları (curl)",
        "description": "Sunucunun döndürdüğü HTTP yanıt başlıklarını gösterir.",
        "placeholder": "https://example.com",
        "command": "curl -I -s -L {target}",
        "accent": "green",
    },
    {
        "id": "traceroute",
        "name": "Traceroute",
        "description": "Hedefe giden ağ rotasını ve atlama noktalarını izler.",
        "placeholder": "example.com veya 8.8.8.8",
        "command": "traceroute {target}",
        "accent": "blue",
    },
]


def validate_target(target: str) -> str | None:
    """Hedef girdisini doğrular. Hata varsa Türkçe mesaj, geçerliyse None döner."""
    cleaned = target.strip()
    if not cleaned:
        return "Lütfen bir hedef (IP / domain / URL) girin."
    if any(ch.isspace() for ch in cleaned):
        return "Hedef boşluk içeremez."
    if cleaned.startswith("-"):
        return "Hedef '-' ile başlayamaz."
    return None


def build_args(tool: dict[str, str], target: str) -> list[str]:
    """Şablonu önce token'lara ayırıp ardından {target} değerini tek bir argüman olarak yerleştirir."""
    cleaned = target.strip()
    tokens = shlex.split(tool["command"])
    return [token.replace("{target}", cleaned) for token in tokens]


def build_command(tool: dict[str, str], target: str) -> str:
    """Önizleme ve terminal kaydı için güvenli argüman listesini komut metnine dönüştürür."""
    return shlex.join(build_args(tool, target))
