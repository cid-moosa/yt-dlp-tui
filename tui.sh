#!/usr/bin/env bash
# =============================================================================
#  YT-DLP Neon Dashboard -- Launcher
# =============================================================================
set -uo pipefail

# Locate app.py next to this script
cd "$(dirname "$0")" || exit

clear
echo "  ============================================================"
echo "    YT-DLP Neon Dashboard"
echo "  ============================================================"
echo ""

# Sanity check: is Python available?
if ! command -v python3 >/dev/null 2>&1; then
    echo "  [ERROR]  Python 3 not found."
    echo ""
    echo "  Please run bash install.sh first, then try again."
    echo ""
    exit 1
fi

# Sanity check: does app.py exist?
if [ ! -f "app.py" ]; then
    echo "  [ERROR]  app.py was not found in this folder:"
    echo "  $(pwd)"
    echo ""
    echo "  Make sure tui.sh and app.py are in the same folder."
    echo ""
    exit 1
fi

echo "  Starting app..."
echo ""

# Launch the TUI
python3 app.py

# Handle exit
CODE=$?
echo ""
echo "  ============================================================"
if [ $CODE -ne 0 ]; then
    echo "    [!]  The app exited with an error  (code $CODE)"
    echo ""
    echo "    Read the message above to diagnose the problem."
    echo "    Common fixes:"
    echo "      - Run bash install.sh to reinstall libraries"
    echo "      - Install FFmpeg if you see audio/merge errors"
else
    echo "    Session ended.  See you next time!"
fi
echo "  ============================================================"
echo ""
