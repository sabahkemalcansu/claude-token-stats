#!/usr/bin/env python3
"""
Claude Code Stop hook — captures token usage and writes to stats.json.
Detects model from transcript and applies the correct per-model pricing.
"""
import json
import sys
from pathlib import Path
from datetime import datetime

STATS_FILE = Path.home() / "Library" / "Application Support" / "ClaudeTokenStats" / "stats.json"

# USD per token, keyed by model name substring (longest match wins)
PRICING: dict[str, dict[str, float]] = {
    "claude-opus-4": {
        "input":          15.00 / 1_000_000,
        "output":         75.00 / 1_000_000,
        "cache_read":      1.50 / 1_000_000,
        "cache_creation": 18.75 / 1_000_000,
    },
    "claude-sonnet-4": {
        "input":           3.00 / 1_000_000,
        "output":         15.00 / 1_000_000,
        "cache_read":      0.30 / 1_000_000,
        "cache_creation":  3.75 / 1_000_000,
    },
    "claude-haiku-4": {
        "input":           0.80 / 1_000_000,
        "output":          4.00 / 1_000_000,
        "cache_read":      0.08 / 1_000_000,
        "cache_creation":  1.00 / 1_000_000,
    },
    # Legacy / fallback
    "claude-opus-3": {
        "input":          15.00 / 1_000_000,
        "output":         75.00 / 1_000_000,
        "cache_read":      1.50 / 1_000_000,
        "cache_creation": 18.75 / 1_000_000,
    },
    "claude-sonnet-3": {
        "input":           3.00 / 1_000_000,
        "output":         15.00 / 1_000_000,
        "cache_read":      0.30 / 1_000_000,
        "cache_creation":  3.75 / 1_000_000,
    },
    "claude-haiku-3": {
        "input":           0.25 / 1_000_000,
        "output":          1.25 / 1_000_000,
        "cache_read":      0.03 / 1_000_000,
        "cache_creation":  0.30 / 1_000_000,
    },
}

DEFAULT_PRICING = PRICING["claude-sonnet-4"]

DEFAULT_STATS: dict = {
    "total_input_tokens": 0,
    "total_output_tokens": 0,
    "total_cache_read": 0,
    "total_cache_creation": 0,
    "total_cost": 0.0,
    "prompt_count": 0,
    "last_input_tokens": 0,
    "last_output_tokens": 0,
    "last_cache_read": 0,
    "last_cache_creation": 0,
    "last_cost": 0.0,
    "last_model": "unknown",
    "last_updated": None,
    "by_model": {},
}


def get_pricing(model: str) -> dict[str, float]:
    # Sort by key length descending so more specific keys match first
    for key in sorted(PRICING, key=len, reverse=True):
        if key in model:
            return PRICING[key]
    return DEFAULT_PRICING


def extract_last_assistant(transcript_path: str) -> dict | None:
    """Return the last assistant message object from the JSONL transcript."""
    try:
        lines = Path(transcript_path).read_text().splitlines()
    except Exception:
        return None

    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue

        # Format A: {"type":"assistant","message":{...}}
        if obj.get("type") == "assistant" and "message" in obj:
            return obj["message"]

        # Format B: {"role":"assistant",...}
        if obj.get("role") == "assistant":
            return obj

    return None


def load_stats() -> dict:
    try:
        if STATS_FILE.exists():
            data = json.loads(STATS_FILE.read_text())
            # Migrate older stats files that lack new fields
            for k, v in DEFAULT_STATS.items():
                data.setdefault(k, v)
            return data
    except Exception:
        pass
    return dict(DEFAULT_STATS)


def save_stats(stats: dict) -> None:
    STATS_FILE.write_text(json.dumps(stats, indent=2))


def main() -> None:
    try:
        data = json.loads(sys.stdin.read())
    except Exception:
        sys.exit(0)

    transcript_path = data.get("transcript_path", "")
    if not transcript_path:
        sys.exit(0)

    msg = extract_last_assistant(transcript_path)
    if not msg:
        sys.exit(0)

    usage = msg.get("usage", {})
    model = msg.get("model", "unknown")

    inp = usage.get("input_tokens", 0)
    out = usage.get("output_tokens", 0)
    cr  = usage.get("cache_read_input_tokens", 0)
    cc  = usage.get("cache_creation_input_tokens", 0)

    p    = get_pricing(model)
    cost = (inp * p["input"] + out * p["output"] +
            cr  * p["cache_read"] + cc * p["cache_creation"])

    stats = load_stats()

    # Global totals
    stats["last_input_tokens"]   = inp
    stats["last_output_tokens"]  = out
    stats["last_cache_read"]     = cr
    stats["last_cache_creation"] = cc
    stats["last_cost"]           = cost
    stats["last_model"]          = model
    stats["total_input_tokens"] += inp
    stats["total_output_tokens"]+= out
    stats["total_cache_read"]   += cr
    stats["total_cache_creation"]+= cc
    stats["total_cost"]         += cost
    stats["prompt_count"]       += 1
    stats["last_updated"]        = datetime.now().isoformat()

    # Per-model breakdown
    by_model: dict = stats.setdefault("by_model", {})
    m = by_model.setdefault(model, {
        "prompt_count": 0, "input_tokens": 0,
        "output_tokens": 0, "cache_read": 0, "total_cost": 0.0,
    })
    m["prompt_count"]  += 1
    m["input_tokens"]  += inp
    m["output_tokens"] += out
    m["cache_read"]    += cr
    m["total_cost"]    += cost

    save_stats(stats)


if __name__ == "__main__":
    main()
