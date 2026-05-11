#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$SCRIPT_DIR/.venv"
SETTINGS="$HOME/.claude/settings.json"
HOOK_CMD="$VENV/bin/python $SCRIPT_DIR/hook.py"

echo ""
echo "=== Claude Token Stats — Kurulum ==="
echo ""

# 1. Create venv + install rumps
echo "[1/4] Sanal ortam olusturuluyor ve rumps kuruluyor..."
python3 -m venv "$VENV"
"$VENV/bin/pip" install --quiet rumps customtkinter
echo "      OK"

# 2. Create stats.json if missing
echo "[2/4] stats.json olusturuluyor..."
"$VENV/bin/python" "$SCRIPT_DIR/_init_stats.py"

# 3. Register Stop hook in Claude settings
echo "[3/4] Claude Code hook ayarlaniyor..."
mkdir -p "$HOME/.claude"
"$VENV/bin/python" "$SCRIPT_DIR/_register_hook.py" "$SETTINGS" "$HOOK_CMD"

# 4. Make scripts executable
echo "[4/4] Izinler ayarlaniyor..."
chmod +x "$SCRIPT_DIR/hook.py" "$SCRIPT_DIR/app.py"
echo "      OK"

echo ""
echo "=== Kurulum tamamlandi! ==="
echo ""
echo "Menu bar app'i baslatmak icin:"
echo "  $VENV/bin/python $SCRIPT_DIR/app.py"
echo ""
echo "Login'de otomatik baslatmak icin:"
echo "  bash $SCRIPT_DIR/autostart.sh"
echo ""
