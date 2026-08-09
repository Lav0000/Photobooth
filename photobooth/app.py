import sys
import os

# Add parent directory to path to allow absolute imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from photobooth.services.logging_setup import setup_logger
from photobooth.core.orchestrator import Orchestrator
from photobooth.ui.main_window import MainWindow

def main():
    logger = setup_logger("logs")
    logger.info("Application starting...")

    # Ensure output dirs exist
    os.makedirs("output", exist_ok=True)
    base_dir = os.path.dirname(__file__)
    os.makedirs(os.path.join(base_dir, "assets", "frames"), exist_ok=True)

    orchestrator = Orchestrator(output_dir="output")
    app = MainWindow(orchestrator)
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    try:
        app.mainloop()
    except Exception as e:
        logger.error(f"Unhandled exception: {e}", exc_info=True)
    finally:
        logger.info("Application exited.")

if __name__ == "__main__":
    main()
