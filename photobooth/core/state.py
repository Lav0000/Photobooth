from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class AppState:
    group_name: str = ""
    session_id: str = ""
    session_folder: str = ""
    
    frame_template: str = "" # e.g., "placeholder_4"
    frame_slots: int = 0
    
    captured_photos: List[str] = field(default_factory=list) # paths to captured raw PNGs
    selected_photos: List[str] = field(default_factory=list) # paths to selected PNGs
    
    selected_filter: str = "Normal"
    
    final_png_path: str = ""
    upload_url: str = ""
    
    def reset(self):
        self.group_name = ""
        self.session_id = ""
        self.session_folder = ""
        self.frame_template = ""
        self.frame_slots = 0
        self.captured_photos = []
        self.selected_photos = []
        self.selected_filter = "Normal"
        self.final_png_path = ""
        self.upload_url = ""
