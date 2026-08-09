import tkinter as tk
from PIL import Image, ImageTk
import threading
import os

from ...services.composer import ComposerService
from ...services.cybersharing import CyberSharingService
from ...services.qr import QRService
from ...services.logging_setup import get_logger
from ..style import (BG_MAIN, BG_CARD, ACCENT_PINK, ACCENT_MINT,
                     TEXT_PRIMARY, TEXT_SECONDARY, TEXT_WHITE, BORDER_LIGHT,
                     FONT_TITLE, FONT_SUBTITLE, FONT_BODY, FONT_BTN_LG, FONT_MONO,
                     make_btn, make_btn_mint, make_card, ERROR_COLOR)

logger = get_logger()


class ExportUploadScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_MAIN)

        # ── Status badge top ───────────────────────────────────────────────
        self.status_frame = tk.Frame(self, bg=ACCENT_PINK, padx=30, pady=10)
        self.status_frame.pack(fill="x")

        self.lbl_status = tk.Label(self.status_frame,
                                   text="사진 처리 중...  📸",
                                   font=("Helvetica", 18, "bold"),
                                   fg=TEXT_PRIMARY, bg=ACCENT_PINK)
        self.lbl_status.pack()

        # ── Main content area ──────────────────────────────────────────────
        self.content_frame = tk.Frame(self, bg=BG_MAIN)
        self.content_frame.pack(fill="both", expand=True, padx=60, pady=30)

        # ── Loading spinner label (shown while processing) ─────────────────
        self.lbl_wait = tk.Label(self.content_frame,
                                 text="잠시만요... ⏳\nĐang xử lý ảnh...",
                                 font=("Helvetica", 22),
                                 fg=TEXT_SECONDARY, bg=BG_MAIN)
        self.lbl_wait.pack(expand=True)

        # ── Done button (hidden until done) ───────────────────────────────
        self.btn_done = make_btn_mint(self,
                                      "새로운 촬영 시작  ✨  /  Bắt Đầu Lại",
                                      self.on_done,
                                      font=FONT_BTN_LG, padx=60, pady=18)
        self.btn_done.pack(pady=30)
        self.btn_done.pack_forget()

        self.final_img_ref = None
        self.qr_img_ref = None

    # ── Lifecycle ──────────────────────────────────────────────────────────

    def on_show(self):
        self._set_status("사진 처리 중...  📸")
        self.btn_done.pack_forget()

        # Clear content
        for w in self.content_frame.winfo_children():
            w.destroy()

        self.lbl_wait = tk.Label(self.content_frame,
                                 text="잠시만요... ⏳\nĐang xử lý ảnh...",
                                 font=("Helvetica", 22),
                                 fg=TEXT_SECONDARY, bg=BG_MAIN)
        self.lbl_wait.pack(expand=True)

        threading.Thread(target=self.process, daemon=True).start()

    # ── Processing pipeline ────────────────────────────────────────────────

    def process(self):
        orchestrator = self.controller.orchestrator
        state = orchestrator.state

        # 1. Compose
        self.after(0, lambda: self._set_status("사진 합성 중...  🖼️"))
        composer = ComposerService(orchestrator)
        success = composer.render_final()

        if not success:
            self.after(0, lambda: self._show_error("Could not render final image"))
            return

        # 2. Upload
        self.after(0, lambda: self._set_status("업로드 중...  ☁️"))
        url = CyberSharingService.upload_session(state.session_folder)
        state.upload_url = url

        # 3. QR Code
        qr_path = ""
        if url:
            self.after(0, lambda: self._set_status("QR 코드 생성 중...  📲"))
            qr_path = os.path.join(state.session_folder, "qr_code.png")
            QRService.generate_qr(url, qr_path)

        # 4. Show results
        self.after(0, lambda: self._show_results(state.final_png_path, qr_path, url))

    # ── Result display ─────────────────────────────────────────────────────

    def _show_results(self, final_png, qr_png, url):
        self._set_status("사진이 완성되었어요 💖  /  Ảnh đã hoàn thành!")
        self.status_frame.config(bg=ACCENT_MINT)
        self.lbl_status.config(bg=ACCENT_MINT)

        for w in self.content_frame.winfo_children():
            w.destroy()

        # Two-column layout
        self.content_frame.columnconfigure(0, weight=2)
        self.content_frame.columnconfigure(1, weight=3)
        self.content_frame.rowconfigure(0, weight=1)

        # ── Left: final image preview ──────────────────────────────────────
        left = make_card(self.content_frame, padx=20, pady=20)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 30), pady=10)

        tk.Label(left, text="완성된 사진  /  Ảnh Hoàn Thành",
                 font=FONT_BODY, fg=TEXT_SECONDARY, bg=BG_CARD).pack(pady=(0, 10))

        if os.path.exists(final_png):
            try:
                img = Image.open(final_png)
                img.thumbnail((320, 800))
                self.final_img_ref = ImageTk.PhotoImage(img)
                tk.Label(left, image=self.final_img_ref, bg=BG_CARD).pack()
            except Exception as e:
                logger.error(f"Failed to display final png: {e}")

        # ── Right: QR + URL ────────────────────────────────────────────────
        right = make_card(self.content_frame, padx=30, pady=30)
        right.grid(row=0, column=1, sticky="nsew", pady=10)

        if url and os.path.exists(qr_png):
            tk.Label(right, text="📲  스캔하여 다운로드",
                     font=("Helvetica", 16, "bold"), fg=TEXT_PRIMARY, bg=BG_CARD).pack(pady=(0, 16))

            try:
                img_qr = Image.open(qr_png)
                img_qr.thumbnail((340, 340))
                self.qr_img_ref = ImageTk.PhotoImage(img_qr)
                # QR in a pink-bordered card
                qr_frame = tk.Frame(right, bg=ACCENT_PINK, padx=6, pady=6)
                qr_frame.pack(pady=(0, 20))
                tk.Label(qr_frame, image=self.qr_img_ref, bg=BG_CARD).pack()

            except Exception as e:
                logger.error(f"Failed to display QR: {e}")

            tk.Label(right, text="다운로드 링크  /  Link tải:",
                     font=FONT_BODY, fg=TEXT_SECONDARY, bg=BG_CARD).pack(pady=(0, 4))
            tk.Label(right, text=url,
                     font=FONT_MONO, fg=ACCENT_PINK.replace("FF", "CC"),
                     bg=BG_CARD, wraplength=500).pack()
        else:
            tk.Label(right,
                     text="❌  Upload thất bại\nUpload Failed",
                     font=("Helvetica", 18), fg=ERROR_COLOR, bg=BG_CARD).pack(expand=True)

        self.btn_done.pack(pady=20)

    def _set_status(self, text):
        self.lbl_status.config(text=text)

    def _show_error(self, message):
        self._set_status(f"❌  Lỗi: {message}")
        self.status_frame.config(bg="#FFD0D0")
        self.lbl_status.config(bg="#FFD0D0", fg=ERROR_COLOR)
        self.btn_done.pack(pady=20)

    def on_done(self):
        self.status_frame.config(bg=ACCENT_PINK)
        self.lbl_status.config(bg=ACCENT_PINK, fg=TEXT_PRIMARY)
        self.controller.show_screen("group_name")
