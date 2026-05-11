#!/bin/bash
# Claude Token Stats — Login'de otomatik başlatma (launchd)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV="$HOME/Library/Application Support/ClaudeTokenStats/.venv"
PYTHON="$VENV/bin/python"
PLIST="$HOME/Library/LaunchAgents/com.claudetokenstats.menubar.plist"

# Venv kurulu değilse install.sh çalıştır
if [ ! -f "$PYTHON" ]; then
    echo "Kurulum bulunamadı. Önce install.sh çalıştırın."
    exit 1
fi

# Plist oluştur
cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.claudetokenstats.menubar</string>
    <key>ProgramArguments</key>
    <array>
        <string>$PYTHON</string>
        <string>$SCRIPT_DIR/app.py</string>
    </array>
    <key>EnvironmentVariables</key>
    <dict>
        <key>CLAUDE_STATS_RESOURCES</key>
        <string>$SCRIPT_DIR</string>
        <key>CLAUDE_STATS_PYTHON</key>
        <string>$PYTHON</string>
    </dict>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardErrorPath</key>
    <string>$HOME/Library/Application Support/ClaudeTokenStats/app.log</string>
    <key>StandardOutPath</key>
    <string>$HOME/Library/Application Support/ClaudeTokenStats/app.log</string>
</dict>
</plist>
EOF

# Yükle
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"

echo "✅ Claude Token Stats login'de otomatik başlayacak."
echo "   Şimdi de başlatıldı — menu bar'da ◉ görünmeli."
