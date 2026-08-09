import tkinter as tk
from tkinter import ttk
from .screens.group_name import GroupNameScreen
from .screens.frame_pick import FramePickScreen
from .screens.capture import CaptureScreen
from .screens.select import SelectScreen
from .screens.filter_pick import FilterPickScreen
from .screens.export_upload import ExportUploadScreen
from .style import BG_MAIN

from ..services.logging_setup import get_logger
from ..core.orchestrator import Orchestrator

logger = get_logger()

class MainWindow(tk.Tk):
    def __init__(self, orchestrator: Orchestrator):
        super().__init__()
        self.orchestrator = orchestrator
        self.title("PhotoBooth 📸")
        self.geometry("1920x1080")
        self.configure(bg=BG_MAIN)
        
        # Center the window if not fullscreen
        self.update_idletasks()
        self.state('zoomed') # Maximize


        self.screens = {}
        self.current_screen = None

        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        # Initialize screens
        self.screens['group_name'] = GroupNameScreen(container, self)
        self.screens['frame_pick'] = FramePickScreen(container, self)
        self.screens['capture'] = CaptureScreen(container, self)
        self.screens['select'] = SelectScreen(container, self)
        self.screens['filter_pick'] = FilterPickScreen(container, self)
        self.screens['export_upload'] = ExportUploadScreen(container, self)

        for screen in self.screens.values():
            screen.grid(row=0, column=0, sticky="nsew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.show_screen('group_name')

    def show_screen(self, screen_name: str):
        logger.info(f"Switching to screen: {screen_name}")
        screen = self.screens.get(screen_name)
        if screen:
            self.current_screen = screen
            screen.on_show()
            screen.tkraise()
        else:
            logger.error(f"Screen {screen_name} not found")

    def on_closing(self):
        # Graceful shutdown
        logger.info("Application closed by user")
        if 'capture' in self.screens:
            self.screens['capture'].stop_camera()
        self.destroy()
