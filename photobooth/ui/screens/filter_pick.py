import tkinter as tk
from PIL import Image, ImageTk, ImageOps
import threading
from ...services.filters import FilterService
from ...services.logging_setup import get_logger
from ..style import (BG_MAIN, BG_CARD, ACCENT_PINK, ACCENT_MINT, ACCENT_HOVER,
                     TEXT_PRIMARY, TEXT_SECONDARY, BORDER_LIGHT, BORDER_SELECTED,
                     FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BTN_LG, FONT_BTN_MD,
                     make_btn, make_btn_mint, make_card)

logger = get_logger()

# Preview dimensions — portrait strip scaled down
PREVIEW_W = 200
PREVIEW_H = 600

# Must match composer constants
CANVAS_W = 600
CANVAS_H = 1800
PAD_X = 30
PAD_TOP = 30
PAD_BOTTOM = 30
GAP = 20


class FilterPickScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_MAIN)

        # ── Title ─────────────────────────────────────────────────────────
        tk.Label(self, text="필터 선택  /  Chọn Bộ Lọc",
                 font=FONT_TITLE, fg=TEXT_PRIMARY, bg=BG_MAIN).pack(pady=(28, 4))
        tk.Label(self, text="원하는 필터를 선택하고 확인해주세요",
                 font=FONT_SUBTITLE, fg=TEXT_SECONDARY, bg=BG_MAIN).pack(pady=(0, 16))

        tk.Frame(self, bg=BORDER_LIGHT, height=2).pack(fill="x", padx=60, pady=(0, 20))

        # ── Confirm button (packed BEFORE content so it's never pushed off-screen) ──
        btn_bottom = tk.Frame(self, bg=BG_MAIN)
        btn_bottom.pack(side="bottom", fill="x", pady=20, padx=80)
        make_btn(btn_bottom,
                 "✓  Xác Nhận  /  확인",
                 self.on_confirm,
                 bg=ACCENT_PINK, font=FONT_BTN_LG,
                 padx=60, pady=16).pack(side="right")

        # ── Main 2-column content ──────────────────────────────────────────
        content = tk.Frame(self, bg=BG_MAIN)
        content.pack(fill="both", expand=True, padx=60, pady=0)

        # Left — preview card
        preview_card = make_card(content, padx=20, pady=20)
        preview_card.pack(side="left", fill="y", padx=(0, 40))

        tk.Label(preview_card, text="미리보기  /  Xem Trước",
                 font=FONT_BODY, fg=TEXT_SECONDARY, bg=BG_CARD).pack(pady=(0, 10))

        self.lbl_preview = tk.Label(preview_card, bg="#ECECEC",
                                    width=PREVIEW_W, height=PREVIEW_H)
        self.lbl_preview.pack()

        self.lbl_loading = tk.Label(preview_card, text="Đang tải...",
                                    font=("Helvetica", 12), fg=TEXT_SECONDARY, bg=BG_CARD)
        self.lbl_loading.pack(pady=(8, 0))

        # Right — filter buttons grid
        right = tk.Frame(content, bg=BG_MAIN)
        right.pack(side="left", fill="both", expand=True)

        self.filter_buttons = {}
        self.filters = FilterService.get_available_filters()
        self.selected_filter = "Normal"

        grid = tk.Frame(right, bg=BG_MAIN)
        grid.pack(expand=True)

        for i, f_name in enumerate(self.filters):
            btn = tk.Button(grid,
                            text=f_name,
                            font=("Helvetica", 15, "bold"),
                            width=14, height=3,
                            bg=BG_CARD,
                            fg=TEXT_PRIMARY,
                            relief="flat",
                            highlightbackground=BORDER_LIGHT,
                            highlightthickness=2,
                            cursor="hand2",
                            command=lambda f=f_name: self.on_filter_click(f))
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=15, pady=12)
            self.filter_buttons[f_name] = btn

        # Confirm button
        btn_row = tk.Frame(self, bg=BG_MAIN)
        btn_row.pack(fill="x", pady=20, padx=80)

        make_btn(btn_row,
                 "✓  Xác Nhận  /  확인",
                 self.on_confirm,
                 bg=ACCENT_PINK, font=FONT_BTN_LG,
                 padx=60, pady=16).pack(side="right")

        self._preview_img_ref = None

    # ── Lifecycle ──────────────────────────────────────────────────────────

    def on_show(self):
        self.selected_filter = "Normal"
        self._highlight_button("Normal")
        self.lbl_loading.config(text="Đang tải...")
        self._render_preview_async("Normal")

    # ── Filter selection ───────────────────────────────────────────────────

    def on_filter_click(self, filter_name):
        self.selected_filter = filter_name
        self._highlight_button(filter_name)
        self.lbl_loading.config(text="Đang áp dụng...")
        self._render_preview_async(filter_name)

    def _highlight_button(self, active_filter):
        for name, btn in self.filter_buttons.items():
            if name == active_filter:
                btn.config(bg=ACCENT_PINK,
                           fg=TEXT_PRIMARY,
                           highlightbackground=BORDER_SELECTED,
                           highlightthickness=3)
            else:
                btn.config(bg=BG_CARD,
                           fg=TEXT_PRIMARY,
                           highlightbackground=BORDER_LIGHT,
                           highlightthickness=2)

    # ── Preview rendering (background thread) ──────────────────────────────

    def _render_preview_async(self, filter_name):
        threading.Thread(target=self._render_preview,
                         args=(filter_name,), daemon=True).start()

    def _render_preview(self, filter_name):
        try:
            state = self.controller.orchestrator.state
            photos = state.selected_photos
            n = len(photos)
            if n == 0:
                return

            slot_w = CANVAS_W - PAD_X * 2
            total_gap = GAP * (n - 1)
            available_h = CANVAS_H - PAD_TOP - PAD_BOTTOM - total_gap
            slot_h = available_h // n
            last_slot_h = available_h - slot_h * (n - 1)

            canvas = Image.new('RGB', (CANVAS_W, CANVAS_H), (255, 255, 255))

            for i, img_path in enumerate(photos):
                filtered = FilterService.apply_filter(img_path, filter_name)
                h = last_slot_h if i == n - 1 else slot_h
                cropped = ImageOps.fit(filtered, (slot_w, h),
                                       method=Image.Resampling.LANCZOS,
                                       centering=(0.5, 0.5))
                canvas.paste(cropped, (PAD_X, PAD_TOP + i * (slot_h + GAP)))

            canvas.thumbnail((PREVIEW_W, PREVIEW_H), Image.Resampling.LANCZOS)
            self.after(0, lambda img=canvas: self._update_preview_label(img))

        except Exception as e:
            logger.error(f"Preview render error: {e}")
            self.after(0, lambda: self.lbl_loading.config(text="Lỗi xem trước"))

    def _update_preview_label(self, img):
        self._preview_img_ref = ImageTk.PhotoImage(img)
        self.lbl_preview.config(image=self._preview_img_ref,
                                 width=img.width, height=img.height)
        self.lbl_loading.config(text=f"Filter: {self.selected_filter}")

    # ── Confirm ────────────────────────────────────────────────────────────

    def on_confirm(self):
        state = self.controller.orchestrator.state
        state.selected_filter = self.selected_filter
        logger.info(f"Filter confirmed: {self.selected_filter}")
        self.controller.show_screen("export_upload")
