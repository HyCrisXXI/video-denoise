
import customtkinter as ctk
from tkinter import filedialog
import threading
import os
import shutil
import tempfile
import cv2  # Para leer/guardar imágenes en el módulo de IA
import opencv   # Módulo de Denoising
import upscaler # Módulo de IA Upscaling
import enhancer # Módulo de Mejoras (Nitidez/HDR)

# --- CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class ModernDenoiseApp(ctk.CTk):
    # --- CONSTANTS & THEME ---
    COLORS = {
        "window_bg_alpha": 0.95,
        "card_bg": "#2b2b2b",
        "input_bg": "#343638",
        "log_bg": "#1a1a1a",
        "text_header": "#fafafa",
        "text_label": "#aaaaaa",
        "text_log": "#007C41",  # Verde Matrix
        "text_log_ai": "#9b30ff", # Morado IA
        "text_log_fx": "#ff9900", # Naranja FX
        "accent": "#035096",
        "accent_hover": "#003c7a",
        "accent_ai": "#7a00cc",
        "accent_ai_hover": "#5a0099",
        "accent_fx": "#c45600",
        "accent_fx_hover": "#a34800",
        "btn_disabled": "#555555"
    }

    FONTS = {
        "title": ("Roboto Medium", 20),
        "label": ("Roboto", 12, "bold"),
        "entry": ("Roboto", 13),
        "button": ("Roboto", 13, "bold"),
        "log": ("Consolas", 11)
    }

    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Frame Denoise Tool Suite")
        self.geometry("640x580")
        self.attributes('-alpha', self.COLORS["window_bg_alpha"])
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables Globales
        self.is_processing = False
        self.temp_output_denoise = os.path.join(tempfile.gettempdir(), "temp_denoise.png")
        self.temp_output_upscale = os.path.join(tempfile.gettempdir(), "temp_upscale.png")
        self.temp_output_enhance = os.path.join(tempfile.gettempdir(), "temp_enhance.png")

        # --- TAB VIEW ---
        self.tabview = ctk.CTkTabview(self, width=620, height=560, corner_radius=15, fg_color=self.COLORS["card_bg"])
        self.tabview.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.tab_denoise = self.tabview.add("1. Extractor")
        self.tab_ai = self.tabview.add("2. AI Upscale")
        self.tab_enhance = self.tabview.add("3. Nitidez & HDR")

        # Initialize Tabs
        self.setup_denoise_tab()
        self.setup_ai_tab()
        self.setup_enhance_tab()

    # ==========================
    # TAB 1: DENOISE & EXTRACT
    # ==========================
    def setup_denoise_tab(self):
        tab = self.tab_denoise
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.folder_input = ctk.StringVar()
        self.zoom_in = ctk.BooleanVar(value=True)

        # 1. Input
        ctk.CTkLabel(tab, text="CARPETA DE FRAMES:", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        entry = ctk.CTkEntry(input_frame, textvariable=self.folder_input, placeholder_text="Selecciona carpeta...", height=35, font=self.FONTS["entry"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(input_frame, text="Examinar", command=self.browse_denoise_input, width=90, height=35, fg_color=self.COLORS["input_bg"]).pack(side="right")

        # 2. Controls
        action_frame = ctk.CTkFrame(tab, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        self.chk_zoom = ctk.CTkSwitch(action_frame, text="Zoom In", variable=self.zoom_in, font=self.FONTS["entry"], progress_color=self.COLORS["accent"], command=self.update_zoom_label)
        self.chk_zoom.pack(side="left")
        
        self.btn_denoise = ctk.CTkButton(action_frame, text="PROCESAR", command=self.start_denoise, width=140, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent"], hover_color=self.COLORS["accent_hover"])
        self.btn_denoise.pack(side="right")

        # 3. Log
        self.log_denoise_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log"], font=self.FONTS["log"])
        self.log_denoise_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_denoise("Listo. Selecciona carpeta de frames.")

    def update_zoom_label(self):
        self.chk_zoom.configure(text="Zoom In" if self.zoom_in.get() else "Zoom Out")

    def browse_denoise_input(self):
        d = filedialog.askdirectory()
        if d: self.folder_input.set(d)

    def log_denoise(self, msg):
        self._log(self.log_denoise_box, msg)

    def start_denoise(self):
        if self.is_processing: return
        in_folder = self.folder_input.get()
        if not in_folder or not os.path.exists(in_folder):
            self.log_denoise("ERROR: Carpeta inválida.")
            return
        self.is_processing = True
        self.btn_denoise.configure(state="disabled", text="Procesando...")
        self.log_denoise_box.delete("1.0", "end")
        self.log_denoise("--- INICIANDO ---")
        threading.Thread(target=self.run_denoise, args=(in_folder,)).start()

    def run_denoise(self, in_folder):
        try:
            if os.path.exists(self.temp_output_denoise): os.remove(self.temp_output_denoise)
            opencv.process_images(in_folder, self.temp_output_denoise, self.zoom_in.get(), log_callback=lambda m: self.after(0, self.log_denoise, m))
            self.after(0, lambda: self.save_result(self.temp_output_denoise, f"{os.path.basename(in_folder)}_cleaned.png", self.log_denoise))
        except Exception as e:
            self.after(0, self.log_denoise, f"ERROR: {e}")
        finally:
            self.after(0, lambda: [self.btn_denoise.configure(state="normal", text="PROCESAR"), setattr(self, 'is_processing', False)])


    # ==========================
    # TAB 2: AI UPSCALING
    # ==========================
    def setup_ai_tab(self):
        tab = self.tab_ai
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.file_input_ai = ctk.StringVar()
        
        # 1. Input
        ctk.CTkLabel(tab, text="SELECCIONAR IMAGEN:", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        entry = ctk.CTkEntry(input_frame, textvariable=self.file_input_ai, placeholder_text="Selecciona imagen...", height=35, font=self.FONTS["entry"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(input_frame, text="Examinar", command=lambda: self.browse_file(self.file_input_ai), width=90, height=35, fg_color=self.COLORS["input_bg"]).pack(side="right")

        # 2. Controls
        action_frame = ctk.CTkFrame(tab, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        ctk.CTkLabel(action_frame, text="Modelo:", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).pack(side="left", padx=(0, 10))
        self.model_selector = ctk.CTkOptionMenu(action_frame, values=["FSRCNN (Rápido)", "EDSR (Lento - Calidad)"], width=200, fg_color=self.COLORS["input_bg"], button_color=self.COLORS["accent_ai"], button_hover_color=self.COLORS["accent_ai_hover"])
        self.model_selector.pack(side="left")
        
        self.btn_upscale = ctk.CTkButton(action_frame, text="MEJORAR IMAGEN (AI)", command=self.start_upscale, width=180, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent_ai"], hover_color=self.COLORS["accent_ai_hover"])
        self.btn_upscale.pack(side="right")

        # 3. Log
        self.log_ai_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log_ai"], font=self.FONTS["log"])
        self.log_ai_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_ai("Selecciona imagen y modelo.")

    def log_ai(self, msg):
        self._log(self.log_ai_box, msg)

    def start_upscale(self):
        if self.is_processing: return
        in_file = self.file_input_ai.get()
        if not in_file or not os.path.exists(in_file): return self.log_ai("ERROR: Archivo inválido.")

        mode_str = self.model_selector.get()
        model_key = "edsr" if "EDSR" in mode_str else "fsrcnn"

        self.is_processing = True
        self.btn_upscale.configure(state="disabled", text="Procesando...")
        self.log_ai_box.delete("1.0", "end")
        self.log_ai(f"--- INICIANDO AI UPSCALING ({model_key}) ---")
        threading.Thread(target=self.run_upscale, args=(in_file, model_key)).start()

    def run_upscale(self, in_file, model_key):
        try:
            self.after(0, self.log_ai, "Cargando imagen...")
            img = cv2.imread(in_file)
            if img is None: raise Exception("Error de lectura.")
            
            ai = upscaler.AIUpscaler(model_type=model_key)
            self.after(0, self.log_ai, "Procesando...")
            result = ai.upscale(img)
            
            if os.path.exists(self.temp_output_upscale): os.remove(self.temp_output_upscale)
            cv2.imwrite(self.temp_output_upscale, result)
            self.after(0, self.log_ai, "¡Completado!")
            self.after(0, lambda: self.save_result(self.temp_output_upscale, f"{os.path.basename(in_file).split('.')[0]}_{model_key}_x4.png", self.log_ai))
        except Exception as e:
            self.after(0, self.log_ai, f"ERROR: {e}")
        finally:
            self.after(0, lambda: [self.btn_upscale.configure(state="normal", text="MEJORAR IMAGEN (AI)"), setattr(self, 'is_processing', False)])


    # ==========================
    # TAB 3: ENHANCE (POST-PROCESS)
    # ==========================
    def setup_enhance_tab(self):
        tab = self.tab_enhance
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.file_input_fx = ctk.StringVar()
        self.sharpness_val = ctk.DoubleVar(value=0.5)
        self.use_hdr = ctk.BooleanVar(value=True)

        self.use_hdr = ctk.BooleanVar(value=True)

        # 1. Input
        ctk.CTkLabel(tab, text="SELECCIONAR IMAGEN:", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        ctk.CTkEntry(input_frame, textvariable=self.file_input_fx, placeholder_text="Selecciona imagen...", height=35, font=self.FONTS["entry"]).pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(input_frame, text="Examinar", command=lambda: self.browse_file(self.file_input_fx), width=90, height=35, fg_color=self.COLORS["input_bg"]).pack(side="right")

        # 2. Controls
        ctrl_frame = ctk.CTkFrame(tab, fg_color="transparent")
        ctrl_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        # Grid Layout for Controls (Better stability)
        ctrl_frame.grid_columnconfigure(0, weight=1) # Slider takes available space
        ctrl_frame.grid_columnconfigure(1, weight=0) # Switch
        ctrl_frame.grid_columnconfigure(2, weight=0) # Button

        # Sharpness Slider
        sl_frame = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        sl_frame.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        ctk.CTkLabel(sl_frame, text="Nitidez (Sharpness):", font=("Roboto", 11)).pack(anchor="w")
        self.lbl_sharp = ctk.CTkLabel(sl_frame, text="60%", font=("Roboto", 11, "bold"), text_color=self.COLORS["accent_fx"])
        self.lbl_sharp.pack(side="right", anchor="e")
        
        # Range 0-200 (Ints) to avoid float errors like 59.999%
        self.slider_sharp = ctk.CTkSlider(sl_frame, from_=0, to=200, variable=self.sharpness_val, number_of_steps=20, 
                                          progress_color=self.COLORS["accent_fx"], button_color=self.COLORS["accent_fx"], 
                                          button_hover_color=self.COLORS["accent_fx_hover"], 
                                          command=lambda v: self.lbl_sharp.configure(text=f"{int(v)}%"))
        self.slider_sharp.set(60) # Default
        self.slider_sharp.pack(fill="x", pady=5)

        # HDR Switch
        self.sw_hdr = ctk.CTkSwitch(ctrl_frame, text="HDR", variable=self.use_hdr, progress_color=self.COLORS["accent_fx"], width=60)
        self.sw_hdr.grid(row=0, column=1, padx=10)

        # Apply Button
        self.btn_enhance = ctk.CTkButton(ctrl_frame, text="APLICAR", command=self.start_enhance, width=100, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent_fx"], hover_color=self.COLORS["accent_fx_hover"])
        self.btn_enhance.grid(row=0, column=2, padx=(10, 0))

        # 3. Log
        self.log_fx_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log_fx"], font=self.FONTS["log"])
        self.log_fx_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_fx("Ajusta la nitidez y contraste.")

    def log_fx(self, msg):
        self._log(self.log_fx_box, msg)

    def start_enhance(self):
        if self.is_processing: return
        in_file = self.file_input_fx.get()
        if not in_file or not os.path.exists(in_file): return self.log_fx("ERROR: Archivo inválido.")
        
        self.is_processing = True
        self.btn_enhance.configure(state="disabled", text="...")
        self.log_fx_box.delete("1.0", "end")
        self.log_fx("--- APLICANDO FILTROS ---")
        threading.Thread(target=self.run_enhance, args=(in_file,)).start()

    def run_enhance(self, in_file):
        try:
            img = cv2.imread(in_file)
            if img is None: raise Exception("Error lectura.")
            
            # Value is 0-200, divide by 100 for strength (0.0 - 2.0)
            sharp_val = self.sharpness_val.get()
            sharp_strength = sharp_val / 100.0
            
            if sharp_val > 0:
                self.after(0, self.log_fx, f"Aplicando Nitidez: {int(sharp_val)}%...")
                img = enhancer.apply_sharpen(img, strength=sharp_strength)
            
            if self.use_hdr.get():
                self.after(0, self.log_fx, "Aplicando Efecto HDR...")
                img = enhancer.apply_hdr(img)
            
            if os.path.exists(self.temp_output_enhance): os.remove(self.temp_output_enhance)
            cv2.imwrite(self.temp_output_enhance, img)
            
            self.after(0, self.log_fx, "¡Filtros aplicados!")
            self.after(0, lambda: self.save_result(self.temp_output_enhance, f"{os.path.basename(in_file).split('.')[0]}_HD.png", self.log_fx))
        except Exception as e:
            self.after(0, self.log_fx, f"ERROR: {e}")
        finally:
            self.after(0, lambda: [self.btn_enhance.configure(state="normal", text="APLICAR"), setattr(self, 'is_processing', False)])


    # ==========================
    # HELPERS
    # ==========================
    def _log(self, box, msg):
        box.configure(state="normal")
        box.insert("end", msg + "\n")
        box.see("end")
        box.configure(state="disabled")

    def browse_file(self, var):
        f = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg")])
        if f: var.set(f)

    # Save Result Helper
    def save_result(self, temp_path, suggested_name, logger_func):
        save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("JPG Image", "*.jpg")], title="Guardar Resultado...", initialfile=suggested_name, initialdir=os.path.dirname(self.folder_input.get() or "."))   
        if save_path:
            try:
                shutil.copy2(temp_path, save_path)
                try: os.remove(temp_path) 
                except: pass
                logger_func(f"GUARDADO EN:\n{save_path}")
                try: os.startfile(os.path.dirname(save_path))
                except: pass
            except Exception as e:
                logger_func(f"Error al guardar: {e}")
        else:
            logger_func("Guardado cancelado.")

if __name__ == "__main__":
    app = ModernDenoiseApp()
    app.mainloop()
