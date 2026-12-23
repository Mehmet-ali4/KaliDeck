#!/usr/bin/env bash
# ReconDeck başlatıcı: uygulamayı venv içindeki Python ile açar.
#   --root : pkexec ile root yetkisinde başlatır (Nmap SYN/OS taraması vb. için).
set -u

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
VENV_PY="$SCRIPT_DIR/venv/bin/python"
LOG_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/recondeck"
LOG_FILE="$LOG_DIR/launcher.log"
mkdir -p "$LOG_DIR" 2>/dev/null || LOG_FILE="/tmp/recondeck-${USER:-user}.log"

notify_error() {
    local msg="$1"
    echo "[ReconDeck] HATA: $msg" >&2
    echo "[$(date '+%F %T')] HATA: $msg" >>"$LOG_FILE" 2>/dev/null
    if command -v notify-send >/dev/null 2>&1; then
        notify-send -i dialog-error "ReconDeck" "$msg"
    elif command -v zenity >/dev/null 2>&1; then
        zenity --error --title="ReconDeck" --text="$msg"
    elif command -v xmessage >/dev/null 2>&1; then
        xmessage -center "ReconDeck: $msg"
    fi
}

MODE="user"
if [[ "${1:-}" == "--root" ]]; then
    MODE="root"
    shift
fi

if [[ ! -x "$VENV_PY" ]]; then
    notify_error "Sanal ortam bulunamadı ($VENV_PY). Önce proje klasöründe 'bash install_kali.sh' çalıştırın."
    exit 1
fi

cd "$SCRIPT_DIR" || exit 1
echo "----- $(date '+%F %T') mode=$MODE user=$(id -un) -----" >>"$LOG_FILE" 2>/dev/null

if [[ "$MODE" == "root" && "$(id -u)" -ne 0 ]]; then
    if ! command -v pkexec >/dev/null 2>&1; then
        notify_error "pkexec bulunamadı. 'sudo apt install pkexec' ile kurun."
        exit 1
    fi
    # Wayland/XWayland oturumunda root'un ekrana erişebilmesi için izin ver.
    if [[ -n "${WAYLAND_DISPLAY:-}" ]] && command -v xhost >/dev/null 2>&1; then
        xhost +SI:localuser:root >/dev/null 2>&1 || true
    fi
    exec pkexec env \
        DISPLAY="${DISPLAY:-:0}" \
        XAUTHORITY="${XAUTHORITY:-$HOME/.Xauthority}" \
        QT_QPA_PLATFORM=xcb \
        RECONDECK_LAUNCH_MODE=root \
        "$VENV_PY" "$SCRIPT_DIR/main.py" "$@" >>"$LOG_FILE" 2>&1
fi

exec "$VENV_PY" "$SCRIPT_DIR/main.py" "$@" >>"$LOG_FILE" 2>&1
