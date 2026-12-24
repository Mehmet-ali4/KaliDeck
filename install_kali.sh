#!/usr/bin/env bash
# KaliDeck Kali Linux kurulum scripti.
# Sanal ortam (venv) oluşturur, requirements.txt bağımlılıklarını yükler,
# çalıştırma izinlerini verir ve masaüstü / uygulama menüsü kısayollarını kurar.
#
# Kullanım:
#   bash install_kali.sh [--skip-apt] [--no-tools] [--root-shortcut] [--desktop-only] [-h|--help]

set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"
TEMPLATE="$SCRIPT_DIR/KaliDeck.desktop"
LAUNCHER="$SCRIPT_DIR/run_kalideck.sh"
REQUIREMENTS="$SCRIPT_DIR/requirements.txt"

SKIP_APT=0
INSTALL_TOOLS=1
ROOT_SHORTCUT=0
DESKTOP_ONLY=0

if [[ -t 1 ]]; then
    C_INFO=$'\e[1;34m'
    C_OK=$'\e[1;32m'
    C_WARN=$'\e[1;33m'
    C_ERR=$'\e[1;31m'
    C_RESET=$'\e[0m'
else
    C_INFO=""
    C_OK=""
    C_WARN=""
    C_ERR=""
    C_RESET=""
fi

info() { printf '%s[i]%s %s\n' "$C_INFO" "$C_RESET" "$*"; }
ok()   { printf '%s[✓]%s %s\n' "$C_OK" "$C_RESET" "$*"; }
warn() { printf '%s[!]%s %s\n' "$C_WARN" "$C_RESET" "$*" >&2; }
die()  { printf '%s[✕]%s %s\n' "$C_ERR" "$C_RESET" "$*" >&2; exit 1; }

usage() {
    cat <<'EOF'
Kullanım: bash install_kali.sh [seçenekler]

Seçenekler:
  --skip-apt       Sistem paketlerini (apt) yüklemeden devam eder.
  --no-tools       Keşif CLI araçlarını (nmap, gobuster, sqlmap vb.) kurmaz.
  --root-shortcut  Masaüstüne ayrıca pkexec ile başlayan 'KaliDeck (Root)' kısayolu ekler.
  --desktop-only   Yalnızca çalıştırma izinlerini ve .desktop kısayollarını yeniler.
  -h, --help       Bu yardım mesajını gösterir.
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --skip-apt)
            SKIP_APT=1
            shift
            ;;
        --no-tools)
            INSTALL_TOOLS=0
            shift
            ;;
        --root-shortcut)
            ROOT_SHORTCUT=1
            shift
            ;;
        --desktop-only)
            DESKTOP_ONLY=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            usage >&2
            die "Bilinmeyen seçenek: $1"
            ;;
    esac
done

trap 'die "Beklenmeyen hata (satır $LINENO). Kurulum yarıda kesildi."' ERR

if [[ "${EUID:-$(id -u)}" -eq 0 ]]; then
    die "Bu scripti sudo/root ile DEĞİL, normal kullanıcı olarak çalıştırın: bash install_kali.sh (gerektiğinde sudo şifresi sorulur)."
fi

case "$SCRIPT_DIR" in
    *'"'*|*'`'*|*'$'*|*'\'*|*'%'*)
        die "Proje yolu desteklenmeyen karakter içeriyor: $SCRIPT_DIR"
        ;;
esac

[[ -f "$TEMPLATE" ]] || die "Şablon bulunamadı: $TEMPLATE"
[[ -f "$LAUNCHER" ]] || die "Başlatıcı bulunamadı: $LAUNCHER"
[[ -f "$REQUIREMENTS" ]] || die "Bağımlılık dosyası bulunamadı: $REQUIREMENTS"

fix_line_endings() {
    local f
    for f in "$LAUNCHER" "$TEMPLATE"; do
        if grep -q $'\r' "$f"; then
            sed -i 's/\r$//' "$f"
            warn "CRLF satır sonları düzeltildi: $f"
        fi
    done
}

install_system_packages() {
    if ! command -v apt-get >/dev/null 2>&1; then
        warn "apt-get bulunamadı; sistem paketleri atlanıyor."
        return 0
    fi

    local wanted=(
        python3
        python3-venv
        python3-pip
        libxcb-cursor0
        libxkbcommon-x11-0
        libxcb-icccm4
        libxcb-keysyms1
        libxcb-shape0
        libxcb-randr0
        libxcb-render-util0
        libxcb-image0
        libxcb-xinerama0
        libegl1
        libgl1
        libfontconfig1
        libdbus-1-3
        libnotify-bin
        desktop-file-utils
        xdg-user-dirs
        x11-xserver-utils
    )

    if (( INSTALL_TOOLS )); then
        wanted+=(
            nmap
            gobuster
            whois
            dnsutils
            curl
            traceroute
            dirb
            wordlists
            ffuf
            nikto
            whatweb
            sqlmap
            wpscan
            exploitdb
            sherlock
            subfinder
            enum4linux
            netexec
            iproute2
            arp-scan
            netdiscover
            network-manager
            dsniff
            aircrack-ng
            wafw00f
            nuclei
            dalfox
            httpx-toolkit
            fcrackzip
            john
            hashcat
            hydra
            medusa
            hashid
            steghide
            tshark
            theharvester
            dnsrecon
            libimage-exiftool-perl
            binwalk
            binutils
        )
    fi

    info "Paket listesi güncelleniyor (sudo şifresi istenebilir)..."
    sudo apt-get update

    local pk
    for pk in pkexec policykit-1; do
        if apt-cache show "$pk" >/dev/null 2>&1; then
            wanted+=("$pk")
            break
        fi
    done

    local available=()
    local pkg
    for pkg in "${wanted[@]}"; do
        if apt-cache show "$pkg" >/dev/null 2>&1; then
            available+=("$pkg")
        else
            warn "Paket depoda bulunamadı, atlanıyor: $pkg"
        fi
    done

    if [[ "${#available[@]}" -gt 0 ]]; then
        info "Sistem paketleri yükleniyor..."
        sudo apt-get install -y "${available[@]}"
        ok "Sistem paketleri hazır."
    fi
}

setup_venv() {
    if ! command -v python3 >/dev/null 2>&1; then
        die "python3 bulunamadı. 'sudo apt install python3 python3-venv' ile kurun."
    fi

    if [[ ! -x "$VENV_DIR/bin/python" ]]; then
        info "Sanal ortam oluşturuluyor: $VENV_DIR"
        if ! python3 -m venv "$VENV_DIR"; then
            die "Sanal ortam oluşturulamadı. 'sudo apt install python3-venv' komutunu deneyin."
        fi
    else
        info "Mevcut sanal ortam kullanılıyor: $VENV_DIR"
    fi

    info "pip güncelleniyor..."
    "$VENV_DIR/bin/python" -m pip install --upgrade pip

    info "Python bağımlılıkları yükleniyor ($REQUIREMENTS)..."
    "$VENV_DIR/bin/python" -m pip install -r "$REQUIREMENTS"

    if ! "$VENV_DIR/bin/python" -c "import PyQt6.QtWidgets" >/dev/null 2>&1; then
        die "PyQt6 içe aktarılamadı. Sistem bağımlılıklarını (libxcb-cursor0 vb.) kontrol edin."
    fi
    ok "Sanal ortam ve PyQt6 hazır."
}

set_permissions() {
    chmod +x "$LAUNCHER" "$SCRIPT_DIR/install_kali.sh" "$SCRIPT_DIR/main.py"
    ok "Çalıştırma izinleri ayarlandı."
}

get_desktop_dir() {
    local dir=""
    if command -v xdg-user-dir >/dev/null 2>&1; then
        dir="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
    fi
    if [[ -z "$dir" || "$dir" == "$HOME" ]]; then
        dir="$HOME/Desktop"
    fi
    printf '%s\n' "$dir"
}

render_desktop() {
    local dest="$1"
    local mode="$2"
    local escaped
    escaped="$(printf '%s' "$SCRIPT_DIR" | sed -e 's/[&|\\]/\\&/g')"

    sed -e "s|__INSTALL_DIR__|${escaped}|g" "$TEMPLATE" > "$dest"

    if [[ "$mode" == "root" ]]; then
        sed -i \
            -e '0,/^Name=/s|^Name=.*|Name=KaliDeck (Root)|' \
            -e '0,/^Exec=/s|^\(Exec=.*\)$|\1 --root|' \
            "$dest"
    fi

    chmod +x "$dest"
}

trust_desktop() {
    local f="$1"
    if command -v gio >/dev/null 2>&1; then
        gio set "$f" metadata::trusted true >/dev/null 2>&1 || true
        if command -v sha256sum >/dev/null 2>&1; then
            local checksum
            checksum="$(sha256sum "$f" | awk '{print $1}')"
            gio set -t string "$f" metadata::xfce-exe-checksum "$checksum" >/dev/null 2>&1 || true
        fi
    fi
}

cleanup_legacy_shortcuts() {
    local desktop_dir="$1"
    local apps_dir="$2"
    local legacy_files=(
        "$desktop_dir/ReconDeck.desktop"
        "$desktop_dir/ReconDeck-Root.desktop"
        "$apps_dir/recondeck.desktop"
    )
    local removed=0
    local lf
    for lf in "${legacy_files[@]}"; do
        if [[ -e "$lf" ]]; then
            rm -f "$lf"
            removed=1
        fi
    done
    if (( removed )); then
        info "Eski ReconDeck kısayolları kaldırıldı."
    fi
}

install_shortcuts() {
    local desktop_dir
    desktop_dir="$(get_desktop_dir)"
    local apps_dir="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
    mkdir -p "$desktop_dir" "$apps_dir"

    cleanup_legacy_shortcuts "$desktop_dir" "$apps_dir"

    local created=()
    local desktop_file="$desktop_dir/KaliDeck.desktop"
    local app_file="$apps_dir/kalideck.desktop"

    render_desktop "$desktop_file" "user"
    trust_desktop "$desktop_file"
    created+=("$desktop_file")

    render_desktop "$app_file" "user"
    created+=("$app_file")

    if (( ROOT_SHORTCUT )); then
        local root_file="$desktop_dir/KaliDeck-Root.desktop"
        render_desktop "$root_file" "root"
        trust_desktop "$root_file"
        created+=("$root_file")
    fi

    if command -v desktop-file-validate >/dev/null 2>&1; then
        local f
        for f in "${created[@]}"; do
            if ! desktop-file-validate "$f" >/dev/null 2>&1; then
                warn "Masaüstü dosyası doğrulama uyarısı: $f"
            fi
        done
    fi

    if command -v update-desktop-database >/dev/null 2>&1; then
        update-desktop-database "$apps_dir" >/dev/null 2>&1 || true
    fi

    ok "Kısayollar oluşturuldu:"
    local item
    for item in "${created[@]}"; do
        printf '    - %s\n' "$item"
    done
}

# --- Ana Akış ---
info "KaliDeck kurulumu başlatılıyor ($SCRIPT_DIR)..."
fix_line_endings

if (( DESKTOP_ONLY )); then
    info "--desktop-only seçildi; apt ve venv adımları atlanıyor."
    if [[ ! -x "$VENV_DIR/bin/python" ]]; then
        warn "Sanal ortam henüz yok ($VENV_DIR/bin/python). Kısayol çalışmadan önce 'bash install_kali.sh' çalıştırın."
    fi
else
    if (( SKIP_APT )); then
        warn "--skip-apt seçildi; sistem paketleri atlanıyor."
    else
        install_system_packages
    fi
    setup_venv
fi

set_permissions
install_shortcuts

echo
ok "KaliDeck kurulumu tamamlandı!"
info "Doğrudan başlatmak için : $LAUNCHER"
info "Root ile başlatmak için : $LAUNCHER --root"
info "Başlatıcı günlüğü (log) : ${XDG_CACHE_HOME:-$HOME/.cache}/kalideck/launcher.log"
info "İpucu: Masaüstü simgesi 'güvenilmeyen başlatıcı' olarak görünürse sağ tıklayıp 'Allow Launching / Başlatmaya İzin Ver' seçin."
info "İpucu: Root yetkisi için simgeye veya uygulama menüsüne sağ tıklayıp 'Root Yetkisiyle Başlat (pkexec)' eylemini seçebilir ya da '--root-shortcut' ile kurabilirsiniz."
