import cv2
import os
import requests
from cv2 import dnn_superres

class AIUpscaler:
    """
    Handles AI-based image upscaling using OpenCV's DNN Super Resolution module.
    Supports download and execution of standard models like FSRCNN and EDSR.
    """
    MODELS = {
        "fsrcnn": {
            "url": "https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x4.pb",
            "name": "FSRCNN_x4.pb",
            "algo": "fsrcnn",
            "scale": 4
        },
        "fsrcnn_2x": {
            "url": "https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x2.pb",
            "name": "FSRCNN_x2.pb",
            "algo": "fsrcnn",
            "scale": 2
        },
        "edsr": {
            "url": "https://github.com/Saafke/EDSR_Tensorflow/raw/master/models/EDSR_x4.pb",
            "name": "EDSR_x4.pb",
            "algo": "edsr",
            "scale": 4
        }
    }

    def __init__(self, model_type="fsrcnn", models_dir="models"):
        # Select configuration based on type, default to FSRCNN if not found
        self.config = self.MODELS.get(model_type, self.MODELS["fsrcnn"])
        
        # Models are stored in the project root/models, so we go one level up from src/
        self.models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", models_dir)
        self.model_path = os.path.join(self.models_dir, self.config["name"])
        
        self._ensure_model_exists()
        
        print(f"Loading AI Model ({model_type}) from: {self.model_path}")
        
        # Initialize OpenCV DNN SuperRes
        self.sr = dnn_superres.DnnSuperResImpl_create()
        self.sr.readModel(self.model_path)
        self.sr.setModel(self.config["algo"], self.config["scale"])

    def _ensure_model_exists(self):
        """
        Checks if the model file exists locally. If not, it downloads it from the source.
        This ensures the app is portable and doesn't require manual file placement.
        """
        if not os.path.exists(self.models_dir):
            os.makedirs(self.models_dir)
            
        if not os.path.exists(self.model_path):
            print(f"Downloading AI Model ({self.config['name']})... This may take a few seconds.")
            print(f"Source URL: {self.config['url']}")
            try:
                response = requests.get(self.config['url'], stream=True)
                response.raise_for_status()
                with open(self.model_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print("Download completed successfully.")
            except Exception as e:
                print(f"Error downloading model: {e}")
                raise e

    def upscale(self, image, target_height=0):
        """
        Upscales the given image (numpy array) using the loaded AI model.
        Returns the upscaled image as a numpy array.
        """
        print("Starting AI Upscaling... (this might take a while depending on hardware)")
        result = self.sr.upsample(image)
        
        if target_height > 0:
            h, w = result.shape[:2]
            if h != target_height:
                aspect_ratio = w / h
                new_width = int(target_height * aspect_ratio)
                print(f"Resizing output from {w}x{h} to {new_width}x{target_height}...")
                result = cv2.resize(result, (new_width, target_height), interpolation=cv2.INTER_LANCZOS4)
        
        return result
