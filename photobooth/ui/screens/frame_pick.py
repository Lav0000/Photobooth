import tkinter as tk
from ..style import (BG_MAIN, BG_CARD, ACCENT_PINK, ACCENT_MINT,
                     TEXT_PRIMARY, TEXT_SECONDARY, BORDER_LIGHT, BORDER_SELECTED,
                     FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BTN_MD,
                     make_btn, make_card)


_FRAME_OPTIONS = [
    {"label": "4 장", "sublabel": "4 Photos", "icon": "🖼️", "slots": 4, "key": "frame_custom_4"},
    {"label": "6 장", "sublabel": "6 Photos", "icon": "🖼️🖼️", "slots": 6, "key": "placeholder_6"},
    {"label": "8 장", "sublabel": "8 Photos", "icon": "🖼️🖼️🖼️", "slots": 8, "key": "placeholder_8"},
]


class FramePickScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_MAIN)

        center = tk.Frame(self, bg=BG_MAIN)
        center.place(relx=0.5, rely=0.5, anchor="center")

        # ── Title ─────────────────────────────────────────────────────────
        tk.Label(center, text="프레임 선택  /  Chọn Khung Ảnh",
                 font=FONT_TITLE, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(pady=(0, 8))
        tk.Label(center, text="원하는 사진 수를 선택해주세요",
                 font=FONT_SUBTITLE, fg=TEXT_SECONDARY, bg=BG_MAIN).pack(pady=(0, 40))

        # ── Cards row ─────────────────────────────────────────────────────
        row = tk.Frame(center, bg=BG_MAIN)
        row.pack()

        self._card_frames = {}
        for opt in _FRAME_OPTIONS:
            self._build_card(row, opt)

    def _build_card(self, parent, opt):
        card = tk.Frame(parent, bg=BG_CARD,
                        highlightbackground=BORDER_LIGHT,
                        highlightthickness=2,
                        padx=30, pady=30,
                        cursor="hand2")
        card.pack(side="left", padx=24, pady=10)
        self._card_frames[opt["key"]] = card

        tk.Label(card, text=opt["icon"], font=("Helvetica", 48),
                 bg=BG_CARD).pack(pady=(0, 12))
        tk.Label(card, text=opt["label"], font=("Helvetica", 28, "bold"),
                 fg=TEXT_PRIMARY, bg=BG_CARD).pack()
        tk.Label(card, text=opt["sublabel"], font=FONT_BODY,
                 fg=TEXT_SECONDARY, bg=BG_CARD).pack(pady=(4, 20))

        make_btn(card, "선택  ▶",
                 lambda k=opt["key"], s=opt["slots"]: self.select_frame(k, s),
                 bg=ACCENT_PINK, font=FONT_BTN_MD,
                 padx=30, pady=10).pack()

        # Hover highlight entire card
        def _enter(e, c=card): c.config(highlightbackground=ACCENT_PINK, highlightthickness=3)
        def _leave(e, c=card): c.config(highlightbackground=BORDER_LIGHT, highlightthickness=2)
        for widget in [card] + card.winfo_children():
            widget.bind("<Enter>", _enter)
            widget.bind("<Leave>", _leave)

    def on_show(self):
        # Reset all card highlights
        for card in self._card_frames.values():
            card.config(highlightbackground=BORDER_LIGHT, highlightthickness=2)

    def select_frame(self, template_name: str, slots: int):
        # Highlight selected card
        for k, card in self._card_frames.items():
            if k == template_name:
                card.config(highlightbackground=ACCENT_PINK, highlightthickness=3)
            else:
                card.config(highlightbackground=BORDER_LIGHT, highlightthickness=2)

        state = self.controller.orchestrator.state
        state.frame_template = template_name
        state.frame_slots = slots
        # Brief delay so user sees selection before transition
        self.after(200, lambda: self.controller.show_screen("capture"))
