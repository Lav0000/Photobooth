import tkinter as tk
from PIL import Image, ImageTk
import cv2

from ...services.camera import CameraService
from ...services.capture import CaptureService
from ...services.logging_setup import get_logger
from ..style import BG_DARK, ACCENT_PINK, ACCENT_MINT, TEXT_WHITE, TEXT_SECONDARY, FONT_SUBTITLE

logger = get_logger()

class CaptureScreen(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.configure(bg=BG_DARK)

        # ── Camera canvas (fills screen) ─────────────────────────────────
        self.canvas = tk.Canvas(self, width=1920, height=1080,
                                bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.camera_service = None
        self.capture_service = None
        self.update_job = None
        self.photo_image = None

        # ── Overlay: status pill top-center ───────────────────────────────
        self.status_pill = tk.Frame(self, bg=ACCENT_PINK,
                                    highlightbackground=ACCENT_PINK,
                                    highlightthickness=0)
        self.status_pill.place(relx=0.5, rely=0.06, anchor="center")

        self.lbl_info = tk.Label(self.status_pill,
                                 text="",
                                 font=("Helvetica", 22, "bold"),
                                 fg="#333333", bg=ACCENT_PINK,
                                 padx=30, pady=10)
        self.lbl_info.pack()

        # ── Countdown: large centered ──────────────────────────────────────
        self.lbl_countdown = tk.Label(self,
                                      text="",
                                      font=("Helvetica", 140, "bold"),
                                      fg=TEXT_WHITE,
                                      bg="black")
        self.lbl_countdown.place(relx=0.5, rely=0.5, anchor="center")

        # ── Bottom hint ──────────────────────────────────────────────────
        self.lbl_hint = tk.Label(self,
                                 text="잠시만요... 📸",
                                 font=FONT_SUBTITLE,
                                 fg=ACCENT_MINT,
                                 bg="black")
        self.lbl_hint.place(relx=0.5, rely=0.92, anchor="center")

    def on_show(self):
        logger.info("Initializing camera for capture screen")
        if self.camera_service is None:
            self.camera_service = CameraService(camera_index=0, width=1920, height=1080) # 0 là camera mặc định, nếu có nhiều camera thì thay đổi số này
            success = self.camera_service.start()
            if not success:
                self.lbl_info.config(text="❌ Camera Error")
                return

        if self.capture_service is None:
            self.capture_service = CaptureService(
                self.camera_service,
                self.controller.orchestrator,
                on_countdown_tick=self.on_countdown_tick,
                on_capture_done=self.on_capture_done,
                on_all_done=self.on_all_done
            )

        self.update_preview()
        self.after(1000, self.capture_service.start_session)

    def update_preview(self):
        if self.camera_service and self.camera_service.running:
            frame = self.camera_service.get_frame()
            if frame is not None:
                img = Image.fromarray(frame)
                self.photo_image = ImageTk.PhotoImage(image=img)
                self.canvas.create_image(0, 0, image=self.photo_image, anchor="nw")

        if self.camera_service and self.camera_service.running:
            self.update_job = self.after(30, self.update_preview)

    def on_countdown_tick(self, time_left, photo_idx, total_photos):
        self.after(0, lambda: self._update_countdown_ui(time_left, photo_idx, total_photos))

    def _update_countdown_ui(self, time_left, photo_idx, total_photos):
        self.lbl_info.config(
            text=f"촬영 중  {photo_idx} / {total_photos}  📸"
        )
        self.lbl_countdown.config(text=str(time_left) if time_left > 0 else "")
        self.lbl_hint.config(text=f"Ảnh {photo_idx}/{total_photos} — Nhìn vào camera nào! 😄")

    def on_capture_done(self, file_path, photo_idx, total_photos):
        self.after(0, lambda: self._flash_screen())

    def _flash_screen(self):
        self.lbl_countdown.config(text="")
        flash = tk.Frame(self, bg=ACCENT_PINK)
        flash.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.after(120, flash.destroy)

    def on_all_done(self):
        self.after(0, self._finish_capture)

    def _finish_capture(self):
        logger.info("Capture sequence finished")
        if self.update_job:
            self.after_cancel(self.update_job)
            self.update_job = None
        self.stop_camera()
        self.controller.show_screen("select")

    def stop_camera(self):
        if self.capture_service:
            self.capture_service.stop()
            self.capture_service = None
        if self.camera_service:
            self.camera_service.stop()
            self.camera_service = None
