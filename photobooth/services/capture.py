import cv2
import time
import threading
from .logging_setup import get_logger

logger = get_logger()

class CaptureService:
    def __init__(self, camera_service, orchestrator, on_countdown_tick, on_capture_done, on_all_done):
        self.camera = camera_service
        self.orchestrator = orchestrator
        self.on_countdown_tick = on_countdown_tick
        self.on_capture_done = on_capture_done
        self.on_all_done = on_all_done
        self.is_capturing = False
        self.total_photos = 6
        self.thread = None

    def start_session(self):
        if self.is_capturing:
            logger.warning("Capture session already in progress.")
            return

        self.is_capturing = True
        self.orchestrator.state.captured_photos = []
        logger.info("Starting capture session for 6 photos.")
        self.thread = threading.Thread(target=self._capture_sequence, daemon=True)
        self.thread.start()

    def _capture_sequence(self):
        for i in range(self.total_photos):
            if not self.is_capturing:
                break
                
            logger.info(f"Starting countdown for photo {i+1}/{self.total_photos}")
            for t in range(5, 0, -1):
                if not self.is_capturing:
                    break
                self.on_countdown_tick(t, i+1, self.total_photos)
                time.sleep(1)

            if not self.is_capturing:
                break

            # Capture photo
            logger.info(f"Capturing photo {i+1}")
            frame = self.camera.get_frame()
            if frame is not None:
                # Save to disk
                file_path = self.orchestrator.get_capture_path(i+1)
                # Convert back to BGR for saving with OpenCV
                bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.imwrite(file_path, bgr_frame)
                
                self.orchestrator.state.captured_photos.append(file_path)
                logger.info(f"Saved photo to {file_path}")
                self.on_capture_done(file_path, i+1, self.total_photos)
            else:
                logger.error(f"Failed to capture frame for photo {i+1}")

        self.is_capturing = False
        if len(self.orchestrator.state.captured_photos) == self.total_photos:
            logger.info("All 6 photos captured successfully.")
            self.on_all_done()

    def stop(self):
        self.is_capturing = False
        if self.thread is not None:
            self.thread.join(timeout=1.0)
