import os
import numpy as np
from PIL import Image, ImageOps
from .filters import FilterService
from .logging_setup import get_logger

logger = get_logger()

# Output canvas size (5.08cm x 15.24cm @ 300 DPI)
CANVAS_W = 600
CANVAS_H = 1800

# Padding & spacing (pixels)
PAD_X = 30        # Left & right padding
PAD_TOP = 30      # Top padding
PAD_BOTTOM = 30   # Bottom padding
GAP = 20          # Gap between photos

class ComposerService:
    def __init__(self, orchestrator):
        self.orchestrator = orchestrator

    def _cover_crop(self, img, target_w, target_h):
        return ImageOps.fit(img, (target_w, target_h), method=Image.Resampling.LANCZOS, bleed=0.0, centering=(0.5, 0.5))

    def render_final(self):
        state = self.orchestrator.state
        logger.info(f"Rendering final image (white canvas strip) for session {state.session_id}")

        photos = state.selected_photos
        n = len(photos)

        if n == 0:
            logger.error("No selected photos to compose.")
            return False

        # --- Calculate slot dimensions ---
        slot_w = CANVAS_W - PAD_X * 2
        total_gap = GAP * (n - 1)
        available_h = CANVAS_H - PAD_TOP - PAD_BOTTOM - total_gap
        slot_h = available_h // n
        # Last slot gets any remainder pixels
        last_slot_h = available_h - slot_h * (n - 1)

        # --- Create blank white canvas ---
        canvas = Image.new('RGB', (CANVAS_W, CANVAS_H), (255, 255, 255))

        # --- Paste each photo ---
        for i, img_path in enumerate(photos):
            try:
                filtered_img = FilterService.apply_filter(img_path, state.selected_filter)
            except Exception as e:
                logger.error(f"Failed to apply filter to photo {i+1}: {e}")
                filtered_img = Image.open(img_path).convert('RGB')

            h = last_slot_h if i == n - 1 else slot_h
            cropped = self._cover_crop(filtered_img, slot_w, h)

            x = PAD_X
            y = PAD_TOP + i * (slot_h + GAP)
            canvas.paste(cropped, (x, y))
            logger.info(f"Pasted photo {i+1}/{n} at ({x}, {y}) size {slot_w}x{h}")

        # --- Save final PNG with 300 DPI metadata ---
        final_path = self.orchestrator.get_final_path()
        canvas.save(final_path, format="PNG", dpi=(300, 300))
        state.final_png_path = final_path
        logger.info(f"Final image saved to {final_path} ({CANVAS_W}x{CANVAS_H} @ 300 DPI)")

        return True
