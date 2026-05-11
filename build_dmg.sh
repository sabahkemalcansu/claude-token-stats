#!/bin/bash
# Builds "Claude Token Stats.app" and packages it as a .dmg
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_NAME="Claude Token Stats"
APP_BUNDLE="$SCRIPT_DIR/dist/$APP_NAME.app"
DMG_PATH="$SCRIPT_DIR/dist/$APP_NAME.dmg"

echo ""
echo "=== Claude Token Stats — DMG Builder ==="
echo ""

# Clean previous build
rm -rf "$SCRIPT_DIR/dist"
mkdir -p "$APP_BUNDLE/Contents/MacOS"
mkdir -p "$APP_BUNDLE/Contents/Resources"

# ── Copy Python scripts into Resources ────────────────────────────────
echo "[1/5] Dosyalar kopyalanıyor..."
for f in app.py dashboard.py hook.py _init_stats.py _register_hook.py; do
    cp "$SCRIPT_DIR/$f" "$APP_BUNDLE/Contents/Resources/"
done
echo "      OK"

# ── Info.plist ────────────────────────────────────────────────────────
echo "[2/5] Info.plist yazılıyor..."
cat > "$APP_BUNDLE/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>Claude Token Stats</string>
    <key>CFBundleDisplayName</key>
    <string>Claude Token Stats</string>
    <key>CFBundleIdentifier</key>
    <string>com.claudetokenstats.app</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundleExecutable</key>
    <string>launcher</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSUIElement</key>
    <true/>
    <key>NSHighResolutionCapable</key>
    <true/>
    <key>LSMinimumSystemVersion</key>
    <string>13.0</string>
</dict>
</plist>
PLIST
echo "      OK"

# ── Launcher shell script ─────────────────────────────────────────────
echo "[3/5] Launcher yazılıyor..."
cat > "$APP_BUNDLE/Contents/MacOS/launcher" <<'LAUNCHER'
#!/bin/bash
# Claude Token Stats — App Launcher

APP_CONTENTS="$(cd "$(dirname "$0")/.." && pwd)"
RESOURCES="$APP_CONTENTS/Resources"
DATA_DIR="$HOME/Library/Application Support/ClaudeTokenStats"
VENV="$DATA_DIR/.venv"
SETTINGS="$HOME/.claude/settings.json"
LOGFILE="$DATA_DIR/app.log"

mkdir -p "$DATA_DIR"
exec >> "$LOGFILE" 2>&1
echo "[$(date)] Starting..."

# ── Find Python 3.10+ (skip macOS system Python 3.9) ─────────────────
PYTHON3=""
for candidate in \
    /opt/homebrew/bin/python3.14 \
    /opt/homebrew/bin/python3.13 \
    /opt/homebrew/bin/python3.12 \
    /opt/homebrew/bin/python3.11 \
    /opt/homebrew/bin/python3.10 \
    /opt/homebrew/bin/python3 \
    /usr/local/bin/python3.14 \
    /usr/local/bin/python3.13 \
    /usr/local/bin/python3.12 \
    /usr/local/bin/python3.11 \
    /usr/local/bin/python3.10 \
    /usr/local/bin/python3; do
    if [ -x "$candidate" ]; then
        # Verify version is 3.10+
        VER=$("$candidate" -c "import sys; print(sys.version_info >= (3,10))" 2>/dev/null)
        if [ "$VER" = "True" ]; then
            PYTHON3="$candidate"
            break
        fi
    fi
done

if [ -z "$PYTHON3" ]; then
    osascript -e 'display alert "Python 3.10+ Required" message "Please install Python 3.10 or newer via Homebrew:\n\nbrew install python3\n\nThen relaunch the app." as critical'
    exit 1
fi
echo "[$(date)] Python: $PYTHON3"

# ── First-run setup ───────────────────────────────────────────────────
if [ ! -d "$VENV" ]; then
    echo "[$(date)] First run — installing dependencies (this may take a minute)..."
    osascript -e 'display notification "Setting up Claude Token Stats..." with title "Claude Token Stats"'

    "$PYTHON3" -m venv "$VENV" 2>&1
    if [ $? -ne 0 ]; then
        osascript -e 'display alert "Setup Failed" message "Could not create Python environment. Check app.log for details." as critical'
        exit 1
    fi

    "$VENV/bin/pip" install --quiet rumps customtkinter 2>&1
    if [ $? -ne 0 ]; then
        osascript -e 'display alert "Setup Failed" message "Could not install dependencies. Check your internet connection." as critical'
        exit 1
    fi

    echo "[$(date)] Dependencies installed."
    osascript -e 'display notification "Setup complete! Claude Token Stats is running." with title "Claude Token Stats"'
fi

# ── Register Stop hook ────────────────────────────────────────────────
mkdir -p "$HOME/.claude"
HOOK_CMD="$VENV/bin/python $RESOURCES/hook.py"
"$VENV/bin/python" "$RESOURCES/_register_hook.py" "$SETTINGS" "$HOOK_CMD" 2>&1

# ── Initialize stats file ─────────────────────────────────────────────
"$VENV/bin/python" "$RESOURCES/_init_stats.py" 2>&1

# ── Launch menu bar app ───────────────────────────────────────────────
export CLAUDE_STATS_RESOURCES="$RESOURCES"
export CLAUDE_STATS_PYTHON="$VENV/bin/python"

echo "[$(date)] Launching menu bar app..."
exec "$VENV/bin/python" "$RESOURCES/app.py" 2>&1
LAUNCHER

chmod +x "$APP_BUNDLE/Contents/MacOS/launcher"
echo "      OK"

# ── Build DMG ─────────────────────────────────────────────────────────
echo "[4/5] DMG oluşturuluyor..."
DMG_STAGING="$SCRIPT_DIR/dist/dmg_staging"
mkdir -p "$DMG_STAGING"
cp -r "$APP_BUNDLE" "$DMG_STAGING/"
ln -sf /Applications "$DMG_STAGING/Applications"

hdiutil create \
    -volname "$APP_NAME" \
    -srcfolder "$DMG_STAGING" \
    -ov -format UDZO \
    "$DMG_PATH" \
    > /dev/null

rm -rf "$DMG_STAGING"
echo "      OK"

# ── Done ──────────────────────────────────────────────────────────────
echo "[5/5] Temizlik..."
echo "      OK"
echo ""
echo "=== Build tamamlandı! ==="
echo ""
echo "DMG: $DMG_PATH"
echo ""
echo "Test için:"
echo "  open \"$DMG_PATH\""
echo ""
