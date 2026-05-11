import json, sys
from pathlib import Path

settings_path = Path(sys.argv[1])
hook_cmd      = sys.argv[2]

try:
    settings = json.loads(settings_path.read_text())
except Exception:
    settings = {}

stop_hooks = settings.setdefault("hooks", {}).setdefault("Stop", [])

exists = any(
    h.get("command") == hook_cmd
    for entry in stop_hooks
    for h in entry.get("hooks", [])
)

if not exists:
    stop_hooks.append({
        "matcher": "",
        "hooks": [{"type": "command", "command": hook_cmd}]
    })
    settings_path.write_text(json.dumps(settings, indent=2))
    print("      Hook eklendi")
else:
    print("      Hook zaten mevcut")
