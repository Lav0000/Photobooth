import tkinter as tk
from tkinter import messagebox
from ..style import (BG_MAIN, BG_CARD, ACCENT_PINK, TEXT_PRIMARY, TEXT_SECONDARY,
                     BORDER_LIGHT, FONT_HERO, FONT_SUBTITLE, FONT_BODY,
                     FONT_BTN_LG, make_btn, make_entry, make_card)


class GroupNameScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_MAIN)

        # ── Outer centering container ──────────────────────────────────────
        center = tk.Frame(self, bg=BG_MAIN)
        center.place(relx=0.5, rely=0.5, anchor="center")

        # ── Logo / Hero emoji ──────────────────────────────────────────────
        tk.Label(center, text="📸", font=("Helvetica", 72),
                 bg=BG_MAIN).pack(pady=(0, 10))

        # ── Korean title ───────────────────────────────────────────────────
        tk.Label(center, text="오늘의 사진을 시작해요 ✨",
                 font=FONT_HERO, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(pady=(0, 6))

        # ── Vietnamese subtitle ────────────────────────────────────────────
        tk.Label(center, text="Nhập tên nhóm của bạn  /  팀 이름을 입력해주세요",
                 font=FONT_SUBTITLE, fg=TEXT_SECONDARY, bg=BG_MAIN).pack(pady=(0, 40))

        # ── Input card ────────────────────────────────────────────────────
        card = make_card(center, padx=50, pady=40)
        card.pack(ipadx=10, ipady=6)

        self.entry_name = make_entry(card, font=("Helvetica", 20), width=30)
        self.entry_name.pack(pady=(0, 28), ipady=10)
        self.entry_name.bind("<Return>", lambda e: self.on_next())

        # Pastel-pink focus highlight
        def _focus_in(e):
            self.entry_name.config(highlightbackground=ACCENT_PINK,
                                   highlightthickness=2)
        def _focus_out(e):
            self.entry_name.config(highlightbackground=BORDER_LIGHT,
                                   highlightthickness=2)
        self.entry_name.bind("<FocusIn>",  _focus_in)
        self.entry_name.bind("<FocusOut>", _focus_out)

        make_btn(card, "시작하기  ▶", self.on_next,
                 bg=ACCENT_PINK, font=FONT_BTN_LG, padx=60, pady=16).pack()

        # ── Hint ──────────────────────────────────────────────────────────
        tk.Label(center, text="최대 60자  /  Tối đa 60 ký tự",
                 font=("Helvetica", 12), fg="#AAAAAA", bg=BG_MAIN).pack(pady=(18, 0))

    def on_show(self):
        self.entry_name.delete(0, tk.END)
        self.entry_name.focus()

    def on_next(self):
        name = self.entry_name.get().strip()
        if not name:
            messagebox.showwarning("Lỗi", "Vui lòng nhập tên nhóm! (Please enter group name)")
            return
        if len(name) > 60:
            name = name[:60]
        self.controller.orchestrator.start_new_session(name)
        self.controller.show_screen("frame_pick")
