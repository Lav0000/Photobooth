import os
import subprocess
import re
from .logging_setup import get_logger

logger = get_logger()

class CyberSharingService:
    @staticmethod
    def upload_session(session_folder: str):
        logger.info(f"Starting generic CyberSharing upload for folder: {session_folder}")
        try:
            import glob
            # Upload the whole session content (all PNG files), so the returned
            # URL represents the container/folder.
            files = sorted(glob.glob(os.path.join(session_folder, "*.png")))
            if not files:
                logger.error("No PNG files found to upload")
                return None
            cmd = ["cybersharing", "upload", "--expiration-days", "1", *files]
            logger.info(f"Executing: cybersharing upload --expiration-days 1 <{len(files)} files>")

            # Force UTF-8 inside the Cybersharing CLI process to prevent
            # UnicodeEncodeError on Windows (progress bar characters).
            env = os.environ.copy()
            env["PYTHONUTF8"] = "1"
            env["PYTHONIOENCODING"] = "utf-8"

            creationflags = 0
            if os.name == "nt" and hasattr(subprocess, "CREATE_NO_WINDOW"):
                creationflags = subprocess.CREATE_NO_WINDOW

            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                creationflags=creationflags,
            )
            
            output = result.stdout or ""
            logger.info(f"Cybersharing output: {output}")
            
            if result.returncode != 0:
                logger.error(f"Cybersharing upload failed with code {result.returncode}")
                # We do not crash, we regex search just in case, but probably failed
                
            # Regex to find the URL: https://cybersharing.net/s/<hex>
            match = re.search(r'(https://cybersharing\.net/s/[a-fA-F0-9]+)', output)
            if match:
                url = match.group(1)
                logger.info(f"Successfully uploaded. URL: {url}")
                return url
            else:
                logger.warning("No URL found in CyberSharing output.")
                return None
                
        except Exception as e:
            logger.exception(f"Exception during CyberSharing upload: {str(e)}")
            return None
