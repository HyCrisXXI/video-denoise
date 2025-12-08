
import customtkinter as ctk
from tkinter import filedialog
import threading
import os
import shutil
import tempfile
import cv2  # Para leer/guardar imágenes en el módulo de IA
import opencv   # Módulo de Denoising
import upscaler # Módulo de IA Upscaling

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
        "accent": "#035096",
        "accent_hover": "#003c7a",
        "accent_ai": "#7a00cc",
        "accent_ai_hover": "#5a0099",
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
        self.title("Frame Denoise & AI Upscale Tool")
        self.geometry("620x550")
        self.attributes('-alpha', self.COLORS["window_bg_alpha"])
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variables Globales
        self.is_processing = False
        self.temp_output_denoise = os.path.join(tempfile.gettempdir(), "temp_denoise.png")
        self.temp_output_upscale = os.path.join(tempfile.gettempdir(), "temp_upscale.png")

        # --- TAB VIEW ---
        self.tabview = ctk.CTkTabview(self, width=600, height=530, corner_radius=15, fg_color=self.COLORS["card_bg"])
        self.tabview.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.tab_denoise = self.tabview.add("Extractor & Denoise")
        self.tab_ai = self.tabview.add("Herramientas IA (Upscale)")

        # Initialize Tabs
        self.setup_denoise_tab()
        self.setup_ai_tab()

    # ==========================
    # TAB 1: DENOISE & EXTRACT
    # ==========================
    def setup_denoise_tab(self):
        tab = self.tab_denoise
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1) # Log expand

        self.folder_input = ctk.StringVar()
        self.zoom_in = ctk.BooleanVar(value=True)

        # 1. Header & Input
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
        self.log_denoise_box.configure(state="normal")
        self.log_denoise_box.insert("end", msg + "\n")
        self.log_denoise_box.see("end")
        self.log_denoise_box.configure(state="disabled")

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
        ctk.CTkLabel(tab, text="SELECCIONAR IMAGEN (PNG/JPG):", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        entry = ctk.CTkEntry(input_frame, textvariable=self.file_input_ai, placeholder_text="Selecciona imagen...", height=35, font=self.FONTS["entry"])
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(input_frame, text="Examinar", command=self.browse_ai_input, width=90, height=35, fg_color=self.COLORS["input_bg"]).pack(side="right")

        # 2. Controls
        action_frame = ctk.CTkFrame(tab, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        ctk.CTkLabel(action_frame, text="Modelo:", font=self.FONTS["label"], text_color=self.COLORS["text_label"]).pack(side="left", padx=(0, 10))
        
        self.model_selector = ctk.CTkOptionMenu(action_frame, values=["FSRCNN (Rápido)", "EDSR (Lento - Calidad)"],
                                                width=200, fg_color=self.COLORS["input_bg"], button_color=self.COLORS["accent_ai"], button_hover_color=self.COLORS["accent_ai_hover"])
        self.model_selector.pack(side="left")
        
        self.btn_upscale = ctk.CTkButton(action_frame, text="MEJORAR IMAGEN (AI)", command=self.start_upscale, width=180, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent_ai"], hover_color=self.COLORS["accent_ai_hover"])
        self.btn_upscale.pack(side="right")

        # 3. Log
        self.log_ai_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log_ai"], font=self.FONTS["log"])
        self.log_ai_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_ai("Selecciona una imagen y un modelo IA.")

    def browse_ai_input(self):
        f = filedialog.askopenfilename(filetypes=[("Imágenes", "*.png;*.jpg;*.jpeg")])
        if f: self.file_input_ai.set(f)

    def log_ai(self, msg):
        self.log_ai_box.configure(state="normal")
        self.log_ai_box.insert("end", msg + "\n")
        self.log_ai_box.see("end")
        self.log_ai_box.configure(state="disabled")

    def start_upscale(self):
        if self.is_processing: return
        in_file = self.file_input_ai.get()
        if not in_file or not os.path.exists(in_file):
            self.log_ai("ERROR: Archivo inválido.")
            return

        mode_str = self.model_selector.get()
        model_key = "edsr" if "EDSR" in mode_str else "fsrcnn"

        self.is_processing = True
        self.btn_upscale.configure(state="disabled", text="Procesando (Espere)...")
        self.log_ai_box.delete("1.0", "end")
        self.log_ai(f"--- INICIANDO AI UPSCALING ({model_key.upper()}) ---")
        threading.Thread(target=self.run_upscale, args=(in_file, model_key)).start()

    def run_upscale(self, in_file, model_key):
        try:
            # Load
            self.after(0, self.log_ai, "Cargando imagen...")
            img = cv2.imread(in_file)
            if img is None: raise Exception("No se pudo leer la imagen.")
            
            # Upscale
            self.after(0, self.log_ai, f"Cargando Modelo {model_key.upper()}...")
            ai = upscaler.AIUpscaler(model_type=model_key)
            
            self.after(0, self.log_ai, "Procesando Red Neuronal...")
            result = ai.upscale(img)
            
            # Save Temp
            if os.path.exists(self.temp_output_upscale): os.remove(self.temp_output_upscale)
            cv2.imwrite(self.temp_output_upscale, result)
            
            self.after(0, self.log_ai, "¡Upscaling completado!")
            self.after(0, lambda: self.save_result(self.temp_output_upscale, f"{os.path.basename(in_file).split('.')[0]}_{model_key.upper()}_x4.png", self.log_ai))

        except Exception as e:
            self.after(0, self.log_ai, f"ERROR FATAL: {e}")
        finally:
            self.after(0, lambda: [self.btn_upscale.configure(state="normal", text="MEJORAR IMAGEN (AI)"), setattr(self, 'is_processing', False)])


    # ==========================
    # COMMON SAVE LOGIC
    # ==========================
    def save_result(self, temp_path, suggested_name, logger_func):
        # Muestra el diálogo de guardar
        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPG Image", "*.jpg")],
            title="Guardar Resultado...",
            initialfile=suggested_name,
            initialdir=os.path.dirname(self.folder_input.get() or ".")
        )
        
        if save_path:
            try:
                shutil.copy2(temp_path, save_path)
                try: os.remove(temp_path) 
                except: pass
                
                logger_func(f"GUARDADO EN:\n{save_path}")
                try: os.startfile(os.path.dirname(save_path))
                except: pass
            except PermissionError:
                logger_func("ERROR: Windows bloqueó el guardado. Elige otra carpeta.")
            except Exception as e:
                logger_func(f"Error al guardar: {e}")
        else:
            logger_func("Guardado cancelado.")


if __name__ == "__main__":
    app = ModernDenoiseApp()
    app.mainloop()
