import os
import shutil
from .logging_setup import get_logger

logger = get_logger()

class ExportService:
    @staticmethod
    def export_to_usb(session_folder: str, destination_folder: str):
        # A placeholder if USB export is needed in the future,
        # but right now cybersharing is all that's required.
        logger.info(f"Exporting to {destination_folder}")
        try:
            if not os.path.exists(destination_folder):
                os.makedirs(destination_folder)
            dest = os.path.join(destination_folder, os.path.basename(session_folder))
            shutil.copytree(session_folder, dest, dirs_exist_ok=True)
            logger.info("Export successful.")
            return True
        except Exception as e:
            logger.error(f"Export failed: {e}")
            return False
