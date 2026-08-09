import os
import re
from datetime import datetime
from .state import AppState

class SessionManager:
    def __init__(self, output_dir: str):
        self.output_dir = output_dir

    def sanitize_name(self, name: str) -> str:
        # Remove invalid Windows filename characters
        sanitized = re.sub(r'[<>:"/\\|?*]', '', name)
        # Collapse multiple spaces
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()
        # Max length 60 chars
        return sanitized[:60]

    def create_session(self, state: AppState):
        sanitized_name = self.sanitize_name(state.group_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        session_id = f"{sanitized_name}_{timestamp}"
        session_folder = os.path.join(self.output_dir, session_id)
        
        os.makedirs(session_folder, exist_ok=True)
        
        state.session_id = session_id
        state.session_folder = session_folder
        
    def get_capture_filename(self, state: AppState, index: int) -> str:
        sanitized_name = self.sanitize_name(state.group_name)
        return os.path.join(state.session_folder, f"{sanitized_name}_{index:02d}.png")
        
    def get_final_filename(self, state: AppState) -> str:
        sanitized_name = self.sanitize_name(state.group_name)
        return os.path.join(state.session_folder, f"{sanitized_name}_final.png")
