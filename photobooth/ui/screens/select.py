import tkinter as tk
from PIL import Image, ImageTk
from ...services.logging_setup import get_logger
from ..style import (BG_MAIN, BG_CARD, ACCENT_PINK, ACCENT_HOVER, TEXT_PRIMARY,
                     TEXT_SECONDARY, BORDER_LIGHT, BORDER_SELECTED,
                     FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BTN_LG,
                     make_btn, make_card)

logger = get_logger()

class SelectScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_MAIN)

        # ── Header ────────────────────────────────────────────────────────
        header = tk.Frame(self, bg=BG_MAIN)
        header.pack(fill="x", padx=50, pady=(30, 10))

        self.lbl_title = tk.Label(header,
                                  text="사진 선택  /  Chọn Ảnh",
                                  font=FONT_TITLE, fg=TEXT_PRIMARY, bg=BG_MAIN)
        self.lbl_title.pack(side="left")

        self.lbl_counter = tk.Label(header, text="",
                                    font=FONT_SUBTITLE, fg=TEXT_SECONDARY, bg=BG_MAIN)
        self.lbl_counter.pack(side="right")

        # Thin separator
        tk.Frame(self, bg=BORDER_LIGHT, height=2).pack(fill="x", padx=50)

        # ── Gallery area ─────────────────────────────────────────────────
        self.gallery_frame = tk.Frame(self, bg=BG_MAIN)
        self.gallery_frame.pack(pady=20, fill="both", expand=True, padx=50)

        # ── Bottom bar ───────────────────────────────────────────────────
        bottom = tk.Frame(self, bg=BG_MAIN)
        bottom.pack(fill="x", pady=20, padx=50)

        self.btn_next = make_btn(bottom,
                                 "다음으로  ▶  /  Tiếp Tục",
                                 self.on_next,
                                 bg=ACCENT_PINK,
                                 font=FONT_BTN_LG,
                                 padx=60, pady=16)
        self.btn_next.pack(side="right")
        self.btn_next.config(state=tk.DISABLED, bg="#E0C0CC")

        self.images = []
        self.buttons = []
        self.thumb_frames = []
        self.selected_indices = []

    def on_show(self):
        self.selected_indices = []
        state = self.controller.orchestrator.state
        self.required_slots = state.frame_slots
        self._update_counter()
        self.load_gallery()

    def _update_counter(self):
        n = len(self.selected_indices)
        req = self.required_slots
        self.lbl_counter.config(
            text=f"선택됨  {n} / {req}  |  Đã chọn {n}/{req}"
        )
        if n == req:
            self.btn_next.config(state=tk.NORMAL, bg=ACCENT_PINK)
        else:
            self.btn_next.config(state=tk.DISABLED, bg="#E0C0CC")

    def load_gallery(self):
        for widget in self.gallery_frame.winfo_children():
            widget.destroy()
        self.images.clear()
        self.buttons.clear()
        self.thumb_frames.clear()

        state = self.controller.orchestrator.state
        photos = state.captured_photos

        for i, path in enumerate(photos):
            try:
                img = Image.open(path)
                img.thumbnail((300, 200))
                photo_img = ImageTk.PhotoImage(img)
                self.images.append(photo_img)

                # Card wrapper
                card = tk.Frame(self.gallery_frame,
                                bg=BG_CARD,
                                highlightbackground=BORDER_LIGHT,
                                highlightthickness=3,
                                cursor="hand2")
                row = i // 3
                col = i % 3
                card.grid(row=row, column=col, padx=12, pady=12)
                self.thumb_frames.append(card)

                btn = tk.Label(card, image=photo_img, bg=BG_CARD, cursor="hand2")
                btn.pack(padx=4, pady=4)
                btn.bind("<Button-1>", lambda e, idx=i: self.on_image_click(idx))
                card.bind("<Button-1>", lambda e, idx=i: self.on_image_click(idx))
                self.buttons.append(card)

            except Exception as e:
                logger.error(f"Failed to load image for selection: {path} - {e}")

    def on_image_click(self, idx):
        card = self.buttons[idx]
        if idx in self.selected_indices:
            self.selected_indices.remove(idx)
            card.config(highlightbackground=BORDER_LIGHT, highlightthickness=3)
        else:
            if len(self.selected_indices) < self.required_slots:
                self.selected_indices.append(idx)
                card.config(highlightbackground=ACCENT_PINK, highlightthickness=4)
        self._update_counter()

    def on_next(self):
        state = self.controller.orchestrator.state
        selected_paths = [state.captured_photos[i] for i in self.selected_indices]
        state.selected_photos = selected_paths
        logger.info(f"Selected photos: {selected_paths}")
        self.controller.show_screen("filter_pick")
