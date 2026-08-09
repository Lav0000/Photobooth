from .state import AppState
from .session import SessionManager

class Orchestrator:
    def __init__(self, output_dir: str):
        self.state = AppState()
        self.session_manager = SessionManager(output_dir)

    def start_new_session(self, group_name: str):
        self.state.reset()
        self.state.group_name = group_name
        self.session_manager.create_session(self.state)

    def get_capture_path(self, index: int) -> str:
        return self.session_manager.get_capture_filename(self.state, index)

    def get_final_path(self) -> str:
        return self.session_manager.get_final_filename(self.state)
