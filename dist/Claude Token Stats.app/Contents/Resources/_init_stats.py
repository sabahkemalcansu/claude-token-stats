import json
from pathlib import Path

STATS_FILE = Path.home() / "Library" / "Application Support" / "ClaudeTokenStats" / "stats.json"
STATS_FILE.parent.mkdir(parents=True, exist_ok=True)

if not STATS_FILE.exists():
    STATS_FILE.write_text(json.dumps({
        "total_input_tokens": 0,  "total_output_tokens": 0,
        "total_cache_read": 0,    "total_cache_creation": 0,
        "total_cost": 0.0,        "prompt_count": 0,
        "last_input_tokens": 0,   "last_output_tokens": 0,
        "last_cache_read": 0,     "last_cache_creation": 0,
        "last_cost": 0.0,         "last_model": "unknown",
        "last_updated": None,     "by_model": {},
    }, indent=2))
    print("Stats file created:", STATS_FILE)
else:
    print("Stats file exists:", STATS_FILE)
