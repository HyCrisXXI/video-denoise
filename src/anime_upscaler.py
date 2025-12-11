
import os
import requests
import zipfile
import subprocess
import shutil

class AnimeUpscaler:
    """
    Wrapper for the RealESRGAN NCNN Vulkan executable.
    
    This class handles the automatic downloading, extraction, and execution of the 
    portable RealESRGAN binary. This allows high-performance GPU upscaling without 
    requiring complex Python dependencies like PyTorch/TensorFlow, as it runs a 
    standalone compiled executable.
    """
    # Official Release URL from xinntao/Real-ESRGAN
    DOWNLOAD_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-windows.zip"
    ZIP_NAME = "realesrgan-ncnn-vulkan-20220424-windows.zip"
    EXE_NAME = "realesrgan-ncnn-vulkan.exe"
    
    def __init__(self, bin_dir="bin"):
        # Resolve path relative to project root
        self.src_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(self.src_dir)
        self.bin_dir = os.path.join(self.root_dir, bin_dir)
        self.exe_path = os.path.join(self.bin_dir, self.EXE_NAME)
        
    def _ensure_executable(self, log_callback=print):
        """
        Checks if the RealESRGAN executable exists in the bin directory.
        If not, it automatically downloads and extracts it.
        """
        if os.path.exists(self.exe_path):
            return

        if not os.path.exists(self.bin_dir):
            os.makedirs(self.bin_dir)

        zip_path = os.path.join(self.bin_dir, self.ZIP_NAME)
        
        # 1. Download
        log_callback(f"Downloading RealESRGAN Portable (one-time setup)...")
        try:
            response = requests.get(self.DOWNLOAD_URL, stream=True)
            response.raise_for_status()
            with open(zip_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            log_callback("Download complete.")
        except Exception as e:
            raise Exception(f"Download failed: {e}")

        # 2. Extract
        log_callback("Extracting files...")
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(self.bin_dir)
            
            # The zip contains a folder inside (e.g., realesrgan-ncnn-windows...), 
            # we need to move the contents up to bin/ or identify the correct folder.
            extracted_folder = os.path.join(self.bin_dir, self.ZIP_NAME.replace(".zip", ""))
            if os.path.exists(extracted_folder):
                for item in os.listdir(extracted_folder):
                    shutil.move(os.path.join(extracted_folder, item), self.bin_dir)
                os.rmdir(extracted_folder)
            
            # Cleanup zip file to save space
            os.remove(zip_path)
            
        except Exception as e:
            raise Exception(f"Extraction failed: {e}")

        if not os.path.exists(self.exe_path):
            raise Exception("Critical Error: Executable not found after extraction.")

    def upscale(self, input_path, output_path, model="realesrgan-x4plus-anime", target_height=0, log_callback=print):
        """
        Runs the upscaler on a specific file using the external executable.
        
        Args:
            input_path: Path to source image (str)
            output_path: Path to destination image (str)
            model: Model name. 
                   'realesrgan-x4plus-anime' -> Best for anime/cartoons (default)
                   'realesrgan-x4plus' -> Best for general photos/textures
            log_callback: Function to print logs
            
        Returns:
            Path to the output file.
        """
        self._ensure_executable(log_callback)
        
        # Command Structure: exe -i input -o output -n model_name -s scale -f format
        cmd = [
            self.exe_path,
            "-i", input_path,
            "-o", output_path,
            "-n", model,
            "-s", "4",  # Force 4x Upscaling
            "-f", "png" # Force PNG output for lossless quality
        ]
        
        log_callback(f"Running RealESRGAN Engine ({model})...")
        
        # Hide console window on Windows to keep UI clean
        startupinfo = None
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        
        process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE,
            text=True,
            startupinfo=startupinfo
        )
        
        stdout, stderr = process.communicate()
        
        if process.returncode != 0:
            raise Exception(f"RealESRGAN Error: {stderr}")
            
        if not os.path.exists(output_path):
            raise Exception("Process finished but output file was not generated.")
            
        # --- Resizing Logic (Post-Upscale) ---
        if target_height > 0:
            try:
                import cv2
                
                img = cv2.imread(output_path)
                if img is None:
                    log_callback("Warning: Could not read upscaled image for resizing.")
                    return output_path
                
                h, w = img.shape[:2]
                if h != target_height:
                    # Calculate new width to preserve aspect ratio
                    aspect_ratio = w / h
                    new_width = int(target_height * aspect_ratio)
                    
                    log_callback(f"Resizing from {w}x{h} to {new_width}x{target_height}...")
                    
                    # INTER_AREA is best for downscaling
                    resized_img = cv2.resize(img, (new_width, target_height), interpolation=cv2.INTER_AREA)
                    cv2.imwrite(output_path, resized_img)
                    
            except Exception as e:
                log_callback(f"Warning: Resize failed: {e}")
                
        return output_path
