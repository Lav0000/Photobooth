import os
from .logging_setup import get_logger

logger = get_logger()

class SelectionService:
    @staticmethod
    def validate_selection(selected_paths: list, expected_count: int) -> bool:
        if len(selected_paths) != expected_count:
            logger.error(f"Expected {expected_count} selections, got {len(selected_paths)}")
            return False
            
        for path in selected_paths:
            if not os.path.exists(path):
                logger.error(f"File not found: {path}")
                return False
                
        return True
