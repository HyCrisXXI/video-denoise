import cv2
import os
import requests
from cv2 import dnn_superres

class AIUpscaler:
    MODELS = {
        "fsrcnn": {
            "url": "https://github.com/Saafke/FSRCNN_Tensorflow/raw/master/models/FSRCNN_x4.pb",
            "name": "FSRCNN_x4.pb",
            "algo": "fsrcnn",
            "scale": 4
        },
        "edsr": {
            "url": "https://github.com/Saafke/EDSR_Tensorflow/raw/master/models/EDSR_x4.pb",
            "name": "EDSR_x4.pb",
            "algo": "edsr",
            "scale": 4
        }
    }

    def __init__(self, model_type="fsrcnn", models_dir="models"):
        self.config = self.MODELS.get(model_type, self.MODELS["fsrcnn"])
        self.models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), models_dir)
        self.model_path = os.path.join(self.models_dir, self.config["name"])
        self._ensure_model_exists()
        
        print(f"Propagando modelo IA ({model_type}) desde: {self.model_path}")
        self.sr = dnn_superres.DnnSuperResImpl_create()
        self.sr.readModel(self.model_path)
        self.sr.setModel(self.config["algo"], self.config["scale"])

    def _ensure_model_exists(self):
        if not os.path.exists(self.models_dir):
            os.makedirs(self.models_dir)
            
        if not os.path.exists(self.model_path):
            print(f"Descargando modelo de IA ({self.config['name']})... Esto puede tardar unos segundos.")
            print(f"URL: {self.config['url']}")
            try:
                response = requests.get(self.config['url'], stream=True)
                response.raise_for_status()
                with open(self.model_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print("Descarga completada.")
            except Exception as e:
                print(f"Error descargando el modelo: {e}")
                raise e

    def upscale(self, image):
        """
        Upscales the given image (numpy array) using the loaded AI model.
        Returns the upscaled image.
        """
        print("Iniciando upscaling con IA... (puede tardar un poco)")
        result = self.sr.upsample(image)
        return result
