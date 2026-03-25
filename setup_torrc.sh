#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────
#  Troxy — torrc Setup Helper
#  Automatically adds required settings to your torrc file.
#
#  Usage:
#    chmod +x setup_torrc.sh
#    sudo ./setup_torrc.sh          # Linux
#    ./setup_torrc.sh               # Termux (no sudo needed)
# ─────────────────────────────────────────────────────────────────

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
RESET='\033[0m'

log()     { echo -e "  ${CYAN}[*]${RESET} $1"; }
success() { echo -e "  ${GREEN}[✔]${RESET} $1"; }
warn()    { echo -e "  ${YELLOW}[⚠]${RESET} $1"; }
err()     { echo -e "  ${RED}[✘]${RESET} $1"; }

echo ""
echo -e "  ${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "  ${CYAN}        Troxy — torrc Setup Helper             ${RESET}"
echo -e "  ${CYAN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""

# ── Detect torrc location ──────────────────────────────────────────
TORRC=""
CANDIDATES=(
    "/etc/tor/torrc"
    "/usr/local/etc/tor/torrc"
    "/data/data/com.termux/files/usr/etc/tor/torrc"
    "$HOME/.torrc"
    "/etc/torrc"
)

for candidate in "${CANDIDATES[@]}"; do
    if [ -f "$candidate" ]; then
        TORRC="$candidate"
        break
    fi
done

if [ -z "$TORRC" ]; then
    warn "Could not auto-detect torrc."
    echo -n "  Enter full path to your torrc: "
    read -r TORRC
fi

if [ ! -f "$TORRC" ]; then
    err "File not found: $TORRC"
    exit 1
fi

success "Using torrc: $TORRC"

# ── Check write permission ─────────────────────────────────────────
if [ ! -w "$TORRC" ]; then
    err "Cannot write to $TORRC"
    echo -e "  ${YELLOW}Try: sudo ./setup_torrc.sh${RESET}"
    exit 1
fi

# ── Backup ────────────────────────────────────────────────────────
BACKUP="${TORRC}.troxy_backup_$(date +%Y%m%d_%H%M%S)"
cp "$TORRC" "$BACKUP"
success "Backup created: $BACKUP"

# ── Check and add settings ─────────────────────────────────────────
ADDED=0

check_add() {
    local KEY="$1"
    local VALUE="$2"
    local PATTERN="$3"

    if grep -qE "^[[:space:]]*${PATTERN}" "$TORRC" 2>/dev/null; then
        success "$KEY is already configured."
    else
        echo "" >> "$TORRC"
        echo "# Added by Troxy setup_torrc.sh" >> "$TORRC"
        echo "$KEY $VALUE" >> "$TORRC"
        success "Added: $KEY $VALUE"
        ADDED=$((ADDED + 1))
    fi
}

echo ""
log "Checking torrc settings..."
echo ""

check_add "ControlPort"          "9051"   "ControlPort[[:space:]]+9051"
check_add "CookieAuthentication" "1"      "CookieAuthentication[[:space:]]+1"

# ── Reload Tor ────────────────────────────────────────────────────
echo ""
if [ "$ADDED" -gt 0 ]; then
    log "Reloading Tor to apply changes..."
    if systemctl reload tor 2>/dev/null; then
        success "Tor reloaded via systemctl."
    elif service tor reload 2>/dev/null; then
        success "Tor reloaded via service."
    elif killall -HUP tor 2>/dev/null; then
        success "Tor reloaded via SIGHUP."
    else
        warn "Could not auto-reload Tor."
        echo -e "  Please run: ${CYAN}sudo systemctl restart tor${RESET}"
    fi
else
    success "No changes needed — torrc is already correct."
fi

echo ""
echo -e "  ${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo -e "  ${GREEN}  torrc is ready. You can now run Troxy!       ${RESET}"
echo -e "  ${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${RESET}"
echo ""
