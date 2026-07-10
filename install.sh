#!/usr/bin/env bash
# =============================================================================
#  YT-DLP Neon Dashboard -- Smart Linux/macOS Installer  (v2.0)
#  Run:  bash install.sh
# =============================================================================
set -uo pipefail

# Change to script directory
cd "$(dirname "$0")" || exit

# -- ANSI Colors (safe ASCII escapes) ----------------------------------------
CY='\033[96m'; GR='\033[92m'; YE='\033[93m'
RD='\033[91m'; MA='\033[95m'; RS='\033[0m'

# -- Helpers ------------------------------------------------------------------
print_banner() {
    clear
    printf "${MA}  ==================================================================${RS}\n"
    printf "${CY}       YT-DLP NEON DASHBOARD  --  SMART INSTALLER v2.0            ${RS}\n"
    printf "${MA}  ==================================================================${RS}\n\n"
}

# Animated bar: uses \r to redraw in-place -- zero rainy-flow
animated_bar() {
    local label="$1" width=50
    printf "\n${YE}  %s${RS}\n" "$label"
    for i in $(seq 1 $width); do
        local pct=$(( i * 100 / width ))
        local bar="" pad=""
        for j in $(seq 1 $i);            do bar="${bar}#"; done
        for j in $(seq $i $((width-1))); do pad="${pad} "; done
        printf "\r${CY}  [${GR}%s%s${CY}] ${YE}%3d%%${RS}" "$bar" "$pad" "$pct"
        read -t 0.02 || true
    done
    printf "\n"
}

# Spinner tick: call with a message, prints and returns to col 1
_SPIN_CHARS=( '|' '/' '-' '\' )
_SPIN_IDX=0
spin_check() {
    local msg="$1"
    local sc="${_SPIN_CHARS[$_SPIN_IDX]}"
    _SPIN_IDX=$(( (_SPIN_IDX + 1) % 4 ))
    printf "\r  ${CY}%s${RS} %s ...                    " "$sc" "$msg"
}

# =============================================================================
# OPENING SCAN
# =============================================================================
print_banner
animated_bar "Scanning system and syncing package indexes..."

# =============================================================================
# PHASE 1 -- SYSTEM BINARIES: FFmpeg + yt-dlp
# =============================================================================
print_banner
printf "${MA}  === PHASE 1 of 2  --  SYSTEM BINARIES ===${RS}\n\n"

printf "${YE}  [1/2] Installing FFmpeg...${RS}\n"
if command -v ffmpeg &>/dev/null; then
    printf "${GR}  [+] Already installed: $(ffmpeg -version 2>&1 | head -1)${RS}\n"
else
    if   command -v apt-get &>/dev/null; then sudo apt-get update -qq && sudo apt-get install -y ffmpeg
    elif command -v dnf     &>/dev/null; then sudo dnf install -y ffmpeg
    elif command -v pacman  &>/dev/null; then sudo pacman -Sy --noconfirm ffmpeg
    elif command -v brew    &>/dev/null; then brew install ffmpeg
    else printf "${RD}  [!] No package manager found. Install FFmpeg from https://ffmpeg.org${RS}\n"
    fi
fi
printf "\n"

printf "${YE}  [2/2] Installing yt-dlp system binary...${RS}\n"
if command -v pipx &>/dev/null; then
    pipx install yt-dlp 2>/dev/null || pipx upgrade yt-dlp 2>/dev/null || true
else
    printf "${CY}  Using official binary via curl...${RS}\n"
    sudo curl -fsSL \
        "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp" \
        -o /usr/local/bin/yt-dlp \
      && sudo chmod +x /usr/local/bin/yt-dlp
fi
printf "${GR}  [+] Phase 1 complete!\n${RS}\n"

# =============================================================================
# PHASE 2 -- SMART PYTHON PACKAGE CHECK
# =============================================================================
print_banner
printf "${MA}  === PHASE 2 of 2  --  PYTHON LIBRARIES (smart check) ===${RS}\n\n"

# Verify Python3
printf "${CY}  [*] Checking Python 3...${RS}\n"
if ! command -v python3 &>/dev/null; then
    printf "${RD}  [ERROR] Python 3 not found. Install from https://www.python.org/${RS}\n"
    exit 1
fi
printf "${GR}  [+] Found: $(python3 --version)${RS}\n\n"

# Verify pip
if ! python3 -m pip --version &>/dev/null; then
    printf "${RD}  [ERROR] pip not found. Try: sudo apt install python3-pip${RS}\n"
    exit 1
fi

# Smart spinner scan
printf "${CY}  [*] Scanning installed packages...${RS}\n\n"
MISSING=""
REQ_FILE="requirements.txt"

_scan_pkg() {
    local pkg="$1"
    spin_check "$pkg"
    if python3 -m pip show "$pkg" &>/dev/null 2>&1; then
        printf "\r${GR}  [+] FOUND    : %-20s${RS}\n" "$pkg"
    else
        printf "\r${YE}  [?] MISSING  : %-20s${RS}\n" "$pkg"
        MISSING="$MISSING $pkg"
    fi
}

if [ -f "$REQ_FILE" ]; then
    while IFS= read -r pkg || [ -n "$pkg" ]; do
        [[ -z "$pkg" || "$pkg" == \#* ]] && continue
        _scan_pkg "$pkg"
    done < "$REQ_FILE"
else
    for pkg in textual yt-dlp rich; do
        _scan_pkg "$pkg"
    done
fi
printf "\n"

if [ -z "${MISSING// }" ]; then
    printf "${GR}  [+] All packages already installed -- skipping download!${RS}\n\n"
else
    printf "${YE}  [*] Installing missing packages:${MISSING}${RS}\n\n"
    python3 -m pip install --upgrade $MISSING
    if [ $? -ne 0 ]; then
        printf "${RD}  [ERROR] pip install failed. Check internet connection.${RS}\n"
        exit 1
    fi
    printf "\n${GR}  [+] Phase 2 complete!${RS}\n\n"

    # Success banner
    printf "${GR}   _____ _    _  _____ _____ ______  _____ _____  ${RS}\n"
    printf "${GR}  / ____| |  | |/ ____/ ____|  ____|/ ____/ ____| ${RS}\n"
    printf "${GR} | (___ | |  | | |   | |    | |__  | (___| (___   ${RS}\n"
    printf "${GR}  \___ \\| |  | | |   | |    |  __|  \___ \\___ \\  ${RS}\n"
    printf "${GR}  ____) | |__| | |___| |____| |____ ____) |___) | ${RS}\n"
    printf "${GR} |_____/ \\____/ \\_____\\_____|______|_____/_____/  ${RS}\n\n"
    printf "${MA}  ==================================================================${RS}\n"
    printf "${CY}  Setup Complete! Run:  python3 app.py${RS}\n"
    printf "${MA}  ==================================================================${RS}\n\n"
fi

# =============================================================================
# SELF-DESTRUCT PROMPT (always runs -- even if packages were skipped)
# =============================================================================
SCRIPT_PATH="$(realpath "$0" 2>/dev/null || readlink -f "$0" 2>/dev/null || echo "$0")"

printf "${MA}  ------------------------------------------------------------------${RS}\n"
read -rp "  Do you want to remove the installation files? [Y/n]: " CHOICE
CHOICE=${CHOICE:-y}
printf "\n"

SELF_DELETE=false
if [[ "$CHOICE" =~ ^[Yy]$ ]]; then
    printf "${GR}  [+] Removing installation files and README...${RS}\n"
    rm -f "install.bat" "tui.bat" "requirements.txt" "README.md" 2>/dev/null || true
    SELF_DELETE=true
    printf "${GR}  [+] Done. Goodbye!${RS}\n"
else
    printf "${CY}  [*] Files kept. Goodbye!${RS}\n"
fi

# Self-delete runs last -- bash has already read the whole script by this point
if $SELF_DELETE; then
    rm -f "$SCRIPT_PATH"
fi
