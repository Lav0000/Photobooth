"""
style.py — Central design system for PhotoboothLocalhost
Korean pastel photobooth aesthetic
"""
import tkinter as tk

# ── Colors ─────────────────────────────────────────────────────────────────
BG_MAIN        = "#FFF6F9"   # Very soft pink — primary background
BG_SECONDARY   = "#F7FAFC"   # Very light pastel blue/gray — secondary bg
BG_CARD        = "#FFFFFF"   # White card surface
BG_DARK        = "#2D2D3A"   # Rich dark (capture screen)

ACCENT_PINK    = "#FFB7D5"   # Pastel pink — primary accent
ACCENT_MINT    = "#A7E3E3"   # Pastel mint — secondary accent
ACCENT_HOVER   = "#FFD1E6"   # Hover state
ACCENT_ACTIVE  = "#FF85B3"   # Active/selected button

TEXT_PRIMARY   = "#333333"
TEXT_SECONDARY = "#777777"
TEXT_MUTED     = "#AAAAAA"
TEXT_WHITE     = "#FFFFFF"

BORDER_LIGHT   = "#F0D6E4"   # Very soft pink border
BORDER_SELECTED= "#FFB7D5"   # Pink selection border
ERROR_COLOR    = "#FF6B6B"

# ── Fonts ──────────────────────────────────────────────────────────────────
FONT_HERO      = ("Helvetica", 32, "bold")     # Main title line
FONT_TITLE     = ("Helvetica", 24, "bold")     # Screen titles
FONT_SUBTITLE  = ("Helvetica", 16)             # Subtitles & labels
FONT_BODY      = ("Helvetica", 14)             # Body text
FONT_BTN_LG    = ("Helvetica", 20, "bold")     # Large button text
FONT_BTN_MD    = ("Helvetica", 16, "bold")     # Medium button text
FONT_BTN_SM    = ("Helvetica", 14)             # Small button text
FONT_MONO      = ("Courier New", 13)           # URL / mono text
FONT_COUNTER   = ("Helvetica", 96, "bold")     # Countdown number
FONT_BADGE     = ("Helvetica", 120, "bold")    # Hero countdown


# ── Button factory ─────────────────────────────────────────────────────────
def make_btn(parent, text, command,
             bg=ACCENT_PINK, fg=TEXT_PRIMARY,
             font=FONT_BTN_LG,
             padx=40, pady=14,
             width=None, height=None,
             cursor="hand2"):
    """Standard pastel rounded-look button."""
    kw = dict(
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        font=font,
        relief="flat",
        bd=0,
        padx=padx,
        pady=pady,
        cursor=cursor,
        activebackground=ACCENT_HOVER,
        activeforeground=TEXT_PRIMARY,
    )
    if width:  kw["width"]  = width
    if height: kw["height"] = height
    btn = tk.Button(parent, **kw)

    def _enter(e): btn.config(bg=ACCENT_HOVER)
    def _leave(e): btn.config(bg=bg)
    btn.bind("<Enter>", _enter)
    btn.bind("<Leave>", _leave)
    return btn


def make_btn_mint(parent, text, command, **kwargs):
    return make_btn(parent, text, command, bg=ACCENT_MINT, **kwargs)


def make_btn_ghost(parent, text, command, **kwargs):
    """Outline-only ghost button."""
    btn = make_btn(parent, text, command,
                   bg=BG_MAIN, fg=TEXT_SECONDARY,
                   font=FONT_BTN_SM, **kwargs)
    btn.config(highlightbackground=BORDER_LIGHT,
               highlightthickness=1,
               highlightcolor=ACCENT_PINK)
    return btn


# ── Card factory ───────────────────────────────────────────────────────────
def make_card(parent, bg=BG_CARD, padx=24, pady=20,
              highlight=BORDER_LIGHT, highlight_thick=2):
    """White rounded-look card container."""
    card = tk.Frame(parent,
                    bg=bg,
                    highlightbackground=highlight,
                    highlightthickness=highlight_thick,
                    padx=padx,
                    pady=pady)
    return card


def make_section_label(parent, text, bg=BG_MAIN,
                       fg=TEXT_SECONDARY, font=FONT_BODY):
    return tk.Label(parent, text=text, bg=bg, fg=fg, font=font)


# ── Entry factory ──────────────────────────────────────────────────────────
def make_entry(parent, font=FONT_SUBTITLE, width=28):
    entry = tk.Entry(parent,
                     font=font,
                     width=width,
                     relief="flat",
                     bd=0,
                     bg=BG_CARD,
                     fg=TEXT_PRIMARY,
                     insertbackground=ACCENT_PINK,
                     highlightbackground=BORDER_LIGHT,
                     highlightthickness=2,
                     highlightcolor=ACCENT_PINK)
    return entry


# ── Separator ──────────────────────────────────────────────────────────────
def make_sep(parent, bg=BORDER_LIGHT, height=2, padx=60, pady=10):
    sep = tk.Frame(parent, bg=bg, height=height)
    sep.pack(fill="x", padx=padx, pady=pady)
    return sep
