#!/usr/bin/env python3
"""Claude Token Stats — Dashboard (multi-model, Queried-style)"""
import json
import customtkinter as ctk
from pathlib import Path

STATS_FILE = Path.home() / "Library" / "Application Support" / "ClaudeTokenStats" / "stats.json"

# ── Palette ─────────────────────────────────────────────────
BG       = "#eef0fb"
CARD     = "#ffffff"
BORDER   = "#e4e6f0"
PURPLE   = "#6c47ff"
PURPLE_L = "#f0edff"
TEXT     = "#111827"
DIM      = "#9094a8"
GREEN    = "#059669"
ROSE     = "#e11d48"

# Model display names + badge colors
MODEL_META: dict[str, tuple[str, str]] = {
    "opus":   ("Opus",   "#f59e0b"),   # amber
    "sonnet": ("Sonnet", "#6c47ff"),   # purple
    "haiku":  ("Haiku",  "#10b981"),   # green
}

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


def fmt(n: int) -> str:
    return f"{n:,}"

def load() -> dict:
    try:
        if STATS_FILE.exists():
            return json.loads(STATS_FILE.read_text())
    except Exception:
        pass
    return {}

def model_label(model_str: str) -> tuple[str, str]:
    """Return (short_name, badge_color) for a model string."""
    low = model_str.lower()
    for key, (name, color) in MODEL_META.items():
        if key in low:
            return name, color
    return model_str, DIM


# ── Widgets ─────────────────────────────────────────────────

class Divider(ctk.CTkFrame):
    def __init__(self, parent, **kw):
        super().__init__(parent, height=1, fg_color=BORDER, **kw)
        self.pack(fill="x")


class LineRow(ctk.CTkFrame):
    def __init__(self, parent, label: str, value: str = "—",
                 label_color: str = DIM, value_color: str = TEXT,
                 label_weight: str = "normal", value_weight: str = "bold",
                 divider: bool = True, **kw):
        super().__init__(parent, fg_color="transparent", **kw)
        ctk.CTkLabel(self, text=label,
                     font=ctk.CTkFont(size=13, weight=label_weight),
                     text_color=label_color).pack(side="left", pady=10)
        self._val = ctk.CTkLabel(self, text=value,
                                 font=ctk.CTkFont(size=13, weight=value_weight),
                                 text_color=value_color)
        self._val.pack(side="right", pady=10)
        self.pack(fill="x", padx=20)
        if divider:
            Divider(parent)

    def set(self, text: str, color: str | None = None) -> None:
        kw: dict = {"text": text}
        if color:
            kw["text_color"] = color
        self._val.configure(**kw)


class ModelBadge(ctk.CTkFrame):
    """Colored pill badge showing model short name."""
    def __init__(self, parent, **kw):
        super().__init__(parent, fg_color=PURPLE_L, corner_radius=6,
                         height=22, **kw)
        self.pack_propagate(False)
        self._lbl = ctk.CTkLabel(self, text="",
                                 font=ctk.CTkFont(size=10, weight="bold"),
                                 text_color=PURPLE)
        self._lbl.pack(padx=8, pady=2)

    def set(self, name: str, color: str) -> None:
        # Derive a light tint from the color (just use static tints per color)
        tints = {
            "#f59e0b": "#fef3c7",
            "#6c47ff": "#f0edff",
            "#10b981": "#d1fae5",
        }
        self.configure(fg_color=tints.get(color, PURPLE_L))
        self._lbl.configure(text=name, text_color=color)


# ── Main window ─────────────────────────────────────────────

class Dashboard(ctk.CTk):
    W, H = 360, 820

    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("Claude Token Stats")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        sw = self.winfo_screenwidth()
        self.geometry(f"{self.W}x{self.H}+{sw - self.W - 18}+44")
        self._build()
        self._refresh()

    def _build(self):
        outer = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        outer.pack(fill="both", expand=True, padx=20, pady=20)

        card = ctk.CTkFrame(outer, fg_color=CARD, corner_radius=18,
                            border_color=BORDER, border_width=1)
        card.pack(fill="both", expand=True)

        # ── Header ──────────────────────────────────────────
        hdr = ctk.CTkFrame(card, fg_color="transparent")
        hdr.pack(fill="x", padx=20, pady=(18, 0))

        badge = ctk.CTkFrame(hdr, fg_color=PURPLE_L, corner_radius=10,
                             width=36, height=36)
        badge.pack(side="left")
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text="◉", font=ctk.CTkFont(size=15),
                     text_color=PURPLE).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(hdr, text="Claude Stats",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=TEXT).pack(side="left", padx=10)

        # Dynamic model badge (top-right)
        self._model_badge = ModelBadge(hdr)
        self._model_badge.pack(side="right")

        # ── Total Cost hero ─────────────────────────────────
        hero = ctk.CTkFrame(card, fg_color="transparent")
        hero.pack(fill="x", padx=20, pady=(18, 0))

        ctk.CTkLabel(hero, text="Total Cost",
                     font=ctk.CTkFont(size=13), text_color=DIM).pack(anchor="w")
        self._lbl_total_cost = ctk.CTkLabel(
            hero, text="$0.00000",
            font=ctk.CTkFont(size=36, weight="bold"), text_color=TEXT)
        self._lbl_total_cost.pack(anchor="w", pady=(2, 0))

        # ── Last Prompt section ─────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", pady=(16, 0))
        ctk.CTkLabel(card, text="LAST PROMPT",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=DIM).pack(anchor="w", padx=20, pady=(12, 4))

        self._r_inp   = LineRow(card, "Input tokens",  value_color=TEXT)
        self._r_out   = LineRow(card, "Output tokens", value_color=PURPLE)
        self._r_cr    = LineRow(card, "Cache read",    value_color=GREEN)
        self._r_lcost = LineRow(card, "Prompt cost",   value_color=ROSE,
                                label_color=ROSE, divider=False)

        # ── Overview section ────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", pady=(0, 0))
        ctk.CTkLabel(card, text="OVERVIEW",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=DIM).pack(anchor="w", padx=20, pady=(12, 4))

        self._r_total = LineRow(card, "Total tokens",        value_color=TEXT)
        self._r_avg   = LineRow(card, "Avg tokens / prompt", value_color=TEXT)
        self._r_cnt   = LineRow(card, "Prompt count",        value_color=TEXT,
                                label_weight="bold", value_weight="bold",
                                divider=False)

        # ── By Model section ────────────────────────────────
        ctk.CTkFrame(card, height=1, fg_color=BORDER).pack(fill="x", pady=(0, 0))
        ctk.CTkLabel(card, text="BY MODEL",
                     font=ctk.CTkFont(size=10, weight="bold"),
                     text_color=DIM).pack(anchor="w", padx=20, pady=(12, 4))

        self._model_frame = ctk.CTkFrame(card, fg_color="transparent")
        self._model_frame.pack(fill="x")

        # ── Buttons ─────────────────────────────────────────
        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=14)
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)

        ctk.CTkButton(btn_row, text="Refresh", height=36, corner_radius=10,
                      fg_color=PURPLE_L, hover_color="#e0d9ff", text_color=PURPLE,
                      font=ctk.CTkFont(size=13, weight="bold"),
                      command=self._refresh).grid(row=0, column=0, padx=(0, 5), sticky="ew")

        ctk.CTkButton(btn_row, text="Reset", height=36, corner_radius=10,
                      fg_color="#fff0f3", hover_color="#ffe0e6", text_color=ROSE,
                      font=ctk.CTkFont(size=13, weight="bold"),
                      command=self._reset).grid(row=0, column=1, padx=(5, 0), sticky="ew")

    # ── Data ──────────────────────────────────────────────────

    def _refresh(self):
        s     = load()
        inp   = s.get("last_input_tokens", 0)
        out   = s.get("last_output_tokens", 0)
        cr    = s.get("last_cache_read", 0)
        lc    = s.get("last_cost", 0.0)
        t_in  = s.get("total_input_tokens", 0)
        t_out = s.get("total_output_tokens", 0)
        tc    = s.get("total_cost", 0.0)
        cnt   = s.get("prompt_count", 0)
        model = s.get("last_model", "unknown")
        total = t_in + t_out
        avg   = total // cnt if cnt else 0

        # Header badge
        name, color = model_label(model)
        self._model_badge.set(name, color)

        # Hero
        self._lbl_total_cost.configure(text=f"${tc:.5f}")

        # Last prompt
        self._r_inp.set(fmt(inp))
        self._r_out.set(fmt(out))
        self._r_cr.set(fmt(cr))
        self._r_lcost.set(f"${lc:.5f}")

        # Overview
        self._r_total.set(fmt(total))
        self._r_avg.set(fmt(avg))
        self._r_cnt.set(str(cnt))

        # By model — rebuild rows
        for w in self._model_frame.winfo_children():
            w.destroy()

        by_model: dict = s.get("by_model", {})
        if not by_model:
            ctk.CTkLabel(self._model_frame, text="No data yet",
                         font=ctk.CTkFont(size=12), text_color=DIM
                         ).pack(padx=20, pady=8, anchor="w")
        else:
            for i, (m, d) in enumerate(by_model.items()):
                is_last = i == len(by_model) - 1
                row = ctk.CTkFrame(self._model_frame, fg_color="transparent")
                row.pack(fill="x", padx=20, pady=8)

                mname, mcolor = model_label(m)

                # Left: colored model pill + full name
                left = ctk.CTkFrame(row, fg_color="transparent")
                left.pack(side="left")

                pill = ctk.CTkFrame(left, fg_color=PURPLE_L, corner_radius=5,
                                    height=18, width=44)
                pill.pack(side="left")
                pill.pack_propagate(False)
                tints = {"#f59e0b": "#fef3c7", "#6c47ff": "#f0edff", "#10b981": "#d1fae5"}
                pill.configure(fg_color=tints.get(mcolor, PURPLE_L))
                ctk.CTkLabel(pill, text=mname,
                             font=ctk.CTkFont(size=9, weight="bold"),
                             text_color=mcolor).place(relx=0.5, rely=0.5, anchor="center")

                ctk.CTkLabel(left, text=f"  {d.get('prompt_count', 0)} prompts",
                             font=ctk.CTkFont(size=12), text_color=DIM
                             ).pack(side="left")

                # Right: cost
                ctk.CTkLabel(row, text=f"${d.get('total_cost', 0):.5f}",
                             font=ctk.CTkFont(size=12, weight="bold"),
                             text_color=TEXT).pack(side="right")

                if not is_last:
                    Divider(self._model_frame)

        self.after(5000, self._refresh)

    def _reset(self):
        from tkinter import messagebox
        if messagebox.askyesno("Reset", "All stats will be cleared. Are you sure?"):
            STATS_FILE.write_text(json.dumps({
                "total_input_tokens": 0,  "total_output_tokens": 0,
                "total_cache_read": 0,    "total_cache_creation": 0,
                "total_cost": 0.0,        "prompt_count": 0,
                "last_input_tokens": 0,   "last_output_tokens": 0,
                "last_cache_read": 0,     "last_cache_creation": 0,
                "last_cost": 0.0,         "last_model": "unknown",
                "last_updated": None,     "by_model": {},
            }, indent=2))
            self._refresh()


if __name__ == "__main__":
    Dashboard().mainloop()
