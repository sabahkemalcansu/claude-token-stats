#!/usr/bin/env python3
"""
Claude Token Stats — Menu Bar App
Minimal rumps tray icon. Launches the styled dashboard window on demand.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import rumps

# When running from .app bundle, launcher sets these env vars.
# In dev mode, fall back to script directory.
_RESOURCES  = Path(os.environ.get("CLAUDE_STATS_RESOURCES", str(Path(__file__).parent)))
_PYTHON     = os.environ.get("CLAUDE_STATS_PYTHON", sys.executable)

STATS_FILE  = Path.home() / "Library" / "Application Support" / "ClaudeTokenStats" / "stats.json"
DASHBOARD   = _RESOURCES / "dashboard.py"
PYTHON      = _PYTHON


def load_total_cost() -> float:
    try:
        return json.loads(STATS_FILE.read_text()).get("total_cost", 0.0)
    except Exception:
        return 0.0


class ClaudeStatsApp(rumps.App):
    def __init__(self):
        super().__init__("◉", quit_button=None)
        self._dash_proc = None

        self.mi_open  = rumps.MenuItem("Open Dashboard", callback=self._open_dashboard)
        self.mi_cost  = rumps.MenuItem("Total: $0.000")
        self.mi_cost.set_callback(None)

        self.menu = [
            self.mi_open,
            None,
            self.mi_cost,
            None,
            rumps.MenuItem("Quit", callback=rumps.quit_application),
        ]

        self._timer = rumps.Timer(self._tick, 5)
        self._timer.start()
        self._tick(None)

    def _tick(self, _):
        cost = load_total_cost()
        self.title = f"◉ ${cost:.3f}" if cost > 0 else "◉"
        self.mi_cost.title = f"Total: ${cost:.4f}"

    def _open_dashboard(self, _):
        # If already open, just bring it forward (process still alive)
        if self._dash_proc and self._dash_proc.poll() is None:
            return
        self._dash_proc = subprocess.Popen([PYTHON, str(DASHBOARD)])


if __name__ == "__main__":
    ClaudeStatsApp().run()
