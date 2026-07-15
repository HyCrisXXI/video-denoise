class LocalizationManager:
    def __init__(self, default_lang="en"):
        self.lang = default_lang
        self.translations = {
            "en": {
                # Window
                "app_title": "Frame Denoise Tool Suite",
                
                # Tabs
                "tab_denoise": "1. Extractor",
                "tab_upscale": "2. AI Upscale",
                "tab_enhance": "3. Sharpness & HDR",

                # Common
                "browse": "Browse",
                "processing": "Processing...",
                "ready": "Ready.",
                "error": "ERROR: ",
                "success": "Success!",
                "save_title": "Save Result...",
                "save_cancel": "Save cancelled.",
                "saved_at": "SAVED AT:\n{}",
                "invalid_folder": "ERROR: Invalid folder.",
                "invalid_file": "ERROR: Invalid file.",
                "zoom_in": "Zoom In",
                "zoom_out": "Zoom Out",
                
                # Tab 4: Convert
                "tab_convert": "4. Convert to JPG",
                "label_convert_img": "SELECT IMAGE:",
                "label_quality": "Quality (0-100):",
                "btn_convert": "CONVERT",
                "log_convert_ready": "Select image and quality.",
                "log_convert_start": "--- CONVERTING ---",

                # Tab 1: Denoise
                "label_frames_folder": "FRAME FOLDER:",
                "placeholder_folder": "Select folder...",
                "btn_process_denoise": "PROCESS",
                "log_denoise_ready": "Ready. Select frame folder.",
                "log_denoise_start": "--- STARTING ---",
                "log_aligning": "[{}/{}] Aligning: {}",
                "log_skip_matches": "  -> Skipped: Low matches in {}",
                "log_skip_homography": "  -> Error: Homography failed for {}",
                "log_calculating_median": "Calculating Temporal Median...",

                # Tab 2: Upscale
                "label_select_image": "SELECT IMAGE:",
                "placeholder_image": "Select image...",
                "label_model": "Model:",
                "model_anime": "RealESRGAN ANIME (Recommended)",
                "model_general": "RealESRGAN GENERAL (Textures)",
                "model_fsrcnn": "FSRCNN 4x (Fast)",
                "model_fsrcnn_2x": "FSRCNN 2x (Fast)",
                "model_edsr": "EDSR (Slow - High Quality)",
                "btn_upscale": "UPSCALE IMAGE",
                "log_upscale_ready": "Select image and model.",
                "log_upscale_start": "--- STARTING AI UPSCALING ({}) ---",
                "log_ncnn_start": "Starting NCNN Engine ({})...",
                
                # Tab 3: Enhance
                "label_sharpness": "Sharpness:",
                "btn_apply": "APPLY",
                "log_enhance_ready": "Adjust sharpness and contrast.",
                "log_enhance_start": "--- APPLYING FILTERS ---",
                "log_applying_sharp": "Applying Sharpness: {}%...",
                "log_applying_hdr": "Applying HDR Effect...",
            },
            "es": {
                # Window
                "app_title": "Suite de Limpieza de Frames",

                # Tabs
                "tab_denoise": "1. Extractor",
                "tab_upscale": "2. Ampliar IA",
                "tab_enhance": "3. Nitidez y HDR",

                # Common
                "browse": "Examinar",
                "processing": "Procesando...",
                "ready": "Listo.",
                "error": "ERROR: ",
                "success": "¡Éxito!",
                "save_title": "Guardar Resultado...",
                "save_cancel": "Guardado cancelado.",
                "saved_at": "GUARDADO EN:\n{}",
                "invalid_folder": "ERROR: Carpeta inválida.",
                "invalid_file": "ERROR: Archivo inválido.",
                "zoom_in": "Acercar (Zoom In)",
                "zoom_out": "Alejar (Zoom Out)",

                # Tab 4: Convert
                "tab_convert": "4. Convertir a JPG",
                "label_convert_img": "SELECCIONAR IMAGEN:",
                "label_quality": "Calidad (0-100):",
                "btn_convert": "CONVERTIR",
                "log_convert_ready": "Selecciona imagen y calidad.",
                "log_convert_start": "--- CONVIRTIENDO ---",

                # Tab 1: Denoise
                "label_frames_folder": "CARPETA DE FRAMES:",
                "placeholder_folder": "Selecciona carpeta...",
                "btn_process_denoise": "PROCESAR",
                "log_denoise_ready": "Listo. Selecciona carpeta de frames.",
                "log_denoise_start": "--- INICIANDO ---",
                "log_aligning": "[{}/{}] Alineando: {}",
                "log_skip_matches": "  -> Saltado: Pocas coincidencias en {}",
                "log_skip_homography": "  -> Error: Homografía fallida para {}",
                "log_calculating_median": "Calculando Mediana Temporal...",

                # Tab 2: Upscale
                "label_select_image": "SELECCIONAR IMAGEN:",
                "placeholder_image": "Selecciona imagen...",
                "label_model": "Modelo:",
                "model_anime": "RealESRGAN ANIME (Recomendado)",
                "model_general": "RealESRGAN GENERAL (Texturas)",
                "model_fsrcnn": "FSRCNN 4x (Rápido)",
                "model_fsrcnn_2x": "FSRCNN 2x (Rápido)",
                "model_edsr": "EDSR (Lento - Calidad)",
                "btn_upscale": "ESCALAR IMAGEN",
                "log_upscale_ready": "Selecciona imagen y modelo.",
                "log_upscale_start": "--- INICIANDO AI UPSCALING ({}) ---",
                "log_ncnn_start": "Iniciando Motor NCNN ({})...",
                
                # Tab 3: Enhance
                "label_sharpness": "Nitidez:",
                "btn_apply": "APLICAR",
                "log_enhance_ready": "Ajusta la nitidez y contraste.",
                "log_enhance_start": "--- APLICANDO FILTROS ---",
                "log_applying_sharp": "Aplicando Nitidez: {}%...",
                "log_applying_hdr": "Aplicando Efecto HDR...",
            }
        }

    def set_language(self, lang_code):
        if lang_code in self.translations:
            self.lang = lang_code

    def get(self, key, *args):
        text = self.translations[self.lang].get(key, key)
        if args:
            return text.format(*args)
        return text

# Global instance
loc = LocalizationManager()
