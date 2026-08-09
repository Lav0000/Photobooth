import cv2
import numpy as np
from PIL import Image, ImageEnhance
from .logging_setup import get_logger

logger = get_logger()

class FilterService:
    @staticmethod
    def get_available_filters():
        return ["Normal", "BlackWhite", "Vintage", "Fresh", "Nature", "Movie"]

    @staticmethod
    def apply_filter(image_path, filter_name):
        logger.info(f"Applying filter '{filter_name}' to {image_path}")
        img = Image.open(image_path).convert('RGB')
        
        if filter_name == "Normal":
            return img
        elif filter_name == "BlackWhite":
            img = img.convert('L').convert('RGB')
        elif filter_name == "Vintage":
            # Sepia-like effect
            np_img = np.array(img)
            np_img = cv2.cvtColor(np_img, cv2.COLOR_RGB2BGR)
            kernel = np.array([[0.272, 0.534, 0.131],
                               [0.349, 0.686, 0.168],
                               [0.393, 0.769, 0.189]])
            sepia_img = cv2.transform(np_img, kernel)
            sepia_img = np.clip(sepia_img, 0, 255).astype(np.uint8)
            img = Image.fromarray(cv2.cvtColor(sepia_img, cv2.COLOR_BGR2RGB))
        elif filter_name == "Fresh":
            # Increase brightness and saturation
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(1.3)
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.1)
        elif filter_name == "Nature":
            # Increase green/blue slightly, enhance contrast
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.2)
            np_img = np.array(img)
            # Simple color manipulation adding green
            np_img = np_img.astype(float)
            np_img[:, :, 1] *= 1.1 # Green channel
            np_img = np.clip(np_img, 0, 255).astype(np.uint8)
            img = Image.fromarray(np_img)
        elif filter_name == "Movie":
            # High contrast, slightly desaturated, teal-orange hint
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.4)
            enhancer = ImageEnhance.Color(img)
            img = enhancer.enhance(0.7)
        
        return img
