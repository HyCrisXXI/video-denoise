
import customtkinter as ctk
from tkinter import filedialog
import threading
import os
import shutil
import tempfile
import cv2  # For reading/saving images in AI module
from . import denoise_engine  # Denoising Module
from . import upscaler # AI Upscaling Module
from . import enhancer # Enhancement Module (Sharpness/HDR)
from . import anime_upscaler # Anime Module (NCNN)
from .localization import loc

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
        "text_log": "#007C41",  # Matrix Green
        "text_log_ai": "#9b30ff", # AI Purple
        "text_log_fx": "#ff9900", # FX Orange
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
        self.title(loc.get("app_title"))
        self.geometry("640x580")
        self.attributes('-alpha', self.COLORS["window_bg_alpha"])
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Global Variables
        self.is_processing = False
        self.temp_output_denoise = os.path.join(tempfile.gettempdir(), "temp_denoise.png")
        self.temp_output_upscale = os.path.join(tempfile.gettempdir(), "temp_upscale.png")
        self.temp_output_enhance = os.path.join(tempfile.gettempdir(), "temp_enhance.png")
        self.temp_output_convert = os.path.join(tempfile.gettempdir(), "temp_convert.jpg")

        # --- HEADER / SETTINGS ---
        # Container for language selection
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent", height=30)
        self.header_frame.grid(row=0, column=0, sticky="ne", padx=20, pady=(5, 0))
        
        self.lang_selector = ctk.CTkOptionMenu(
            self.header_frame, 
            values=["English", "Español"], 
            width=100,
            command=self.change_language
        )
        self.lang_selector.pack(side="right")
        self.lang_selector.set("English")

        # --- TAB VIEW ---
        self.tabview = ctk.CTkTabview(self, width=620, height=520, corner_radius=15, fg_color=self.COLORS["card_bg"])
        self.tabview.grid(row=1, column=0, padx=10, pady=(5, 10), sticky="nsew")
        
        # Add tabs (referenced for updates)
        self.tab_denoise = self.tabview.add(loc.get("tab_denoise"))
        self.tab_ai = self.tabview.add(loc.get("tab_upscale"))

        self.tab_enhance = self.tabview.add(loc.get("tab_enhance"))
        self.tab_convert = self.tabview.add(loc.get("tab_convert"))

        # Initialize Tabs
        self.setup_denoise_tab()
        self.setup_ai_tab()
        self.setup_enhance_tab()
        self.setup_convert_tab()

    def change_language(self, choice):
        # Update localization instance
        lang_code = "es" if choice == "Español" else "en"
        loc.set_language(lang_code)
        
        # Update UI texts
        self.title(loc.get("app_title"))

        # NOTE: CTkTabview doesn't support easy renaming of tabs dynamically 
        # without deleting and recreating, so we might skip tab headers for now 
        # or recreate the tabview. For simplicity/stability, we update content.
        # Ideally, we would reconstruct the UI or use more complex binding.
        # But let's try to update what we can.
        
        # Denoise Tab
        self.lbl_denoise_folder.configure(text=loc.get("label_frames_folder"))
        self.entry_denoise.configure(placeholder_text=loc.get("placeholder_folder"))
        self.btn_browse_denoise.configure(text=loc.get("browse"))
        
        # Update OptionMenu values with the selected language
        current_val = self.mode_selector.get()
        new_values = [loc.get("zoom_in"), loc.get("zoom_out"), "Static Camera"]
        self.mode_selector.configure(values=new_values)
        
        # Maintain selection if possible, otherwise default to "Zoom In"
        if current_val == "Static Camera":
            self.mode_selector.set("Static Camera")
        elif current_val not in new_values:
            self.mode_selector.set(new_values[0])
            
        self.btn_denoise.configure(text=loc.get("btn_process_denoise"))
        
        # Upscale Tab
        self.lbl_upscale_img.configure(text=loc.get("label_select_image"))
        self.entry_ai.configure(placeholder_text=loc.get("placeholder_image"))
        self.btn_browse_ai.configure(text=loc.get("browse"))
        self.lbl_model.configure(text=loc.get("label_model"))
        # Update model list
        new_models = [
            loc.get("model_anime"),
            loc.get("model_general"),
            loc.get("model_fsrcnn"),
            loc.get("model_fsrcnn_2x"),
            loc.get("model_edsr")
        ]
        self.model_selector.configure(values=new_models)
        self.model_selector.set(new_models[0]) 
        self.btn_upscale.configure(text=loc.get("btn_upscale"))
        
        # Enhance Tab
        self.lbl_enhance_img.configure(text=loc.get("label_select_image"))
        self.entry_enhance.configure(placeholder_text=loc.get("placeholder_image"))
        self.btn_browse_enhance.configure(text=loc.get("browse"))
        self.lbl_sharpness_title.configure(text=loc.get("label_sharpness"))
        self.lbl_sharpness_title.configure(text=loc.get("label_sharpness"))
        self.btn_enhance.configure(text=loc.get("btn_apply"))
        
        # Convert Tab
        self.lbl_convert_img.configure(text=loc.get("label_convert_img"))
        self.entry_convert.configure(placeholder_text=loc.get("placeholder_image"))
        self.btn_browse_convert.configure(text=loc.get("browse"))
        self.lbl_quality_title.configure(text=loc.get("label_quality"))
        self.btn_convert.configure(text=loc.get("btn_convert"))


    # ==========================
    # TAB 1: DENOISE & EXTRACT
    # ==========================
    def setup_denoise_tab(self):
        tab = self.tab_denoise
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.folder_input = ctk.StringVar()

        # 1. Input
        self.lbl_denoise_folder = ctk.CTkLabel(tab, text=loc.get("label_frames_folder"), font=self.FONTS["label"], text_color=self.COLORS["text_label"])
        self.lbl_denoise_folder.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.entry_denoise = ctk.CTkEntry(input_frame, textvariable=self.folder_input, placeholder_text=loc.get("placeholder_folder"), height=35, font=self.FONTS["entry"])
        self.entry_denoise.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_browse_denoise = ctk.CTkButton(input_frame, text=loc.get("browse"), command=self.browse_denoise_input, width=90, height=35, fg_color=self.COLORS["input_bg"])
        self.btn_browse_denoise.pack(side="right")

        # 2. Controls
        action_frame = ctk.CTkFrame(tab, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        # Camera Mode Selector        
        self.camera_modes = [loc.get("zoom_in"), loc.get("zoom_out"), "Static Camera"]
        self.mode_selector = ctk.CTkOptionMenu(
            action_frame, 
            values=self.camera_modes,
            width=150,
            fg_color=self.COLORS["input_bg"],
            button_color=self.COLORS["accent"],
            button_hover_color=self.COLORS["accent_hover"]
        )
        self.mode_selector.set(self.camera_modes[0])
        self.mode_selector.pack(side="left")
        
        self.btn_denoise = ctk.CTkButton(action_frame, text=loc.get("btn_process_denoise"), command=self.start_denoise, width=140, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent"], hover_color=self.COLORS["accent_hover"])
        self.btn_denoise.pack(side="right")

        # 3. Log
        self.log_denoise_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log"], font=self.FONTS["log"])
        self.log_denoise_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_denoise(loc.get("log_denoise_ready"))

        
    def browse_denoise_input(self):
        d = filedialog.askdirectory()
        if d: self.folder_input.set(d)

    def log_denoise(self, msg):
        self._log(self.log_denoise_box, msg)

    def start_denoise(self):
        if self.is_processing: return
        in_folder = self.folder_input.get()
        if not in_folder or not os.path.exists(in_folder):
            self.log_denoise(loc.get("invalid_folder"))
            return
        self.is_processing = True
        self.btn_denoise.configure(state="disabled", text=loc.get("processing"))
        self.log_denoise_box.delete("1.0", "end")
        self.log_denoise(loc.get("log_denoise_start"))
        threading.Thread(target=self.run_denoise, args=(in_folder,)).start()

    def run_denoise(self, in_folder):
        try:
            mode_str = self.mode_selector.get()
            
            # Map selected mode string to flags
            is_static = (mode_str == "Static Camera")
            is_zoom_in = (mode_str == loc.get("zoom_in"))
            
            if os.path.exists(self.temp_output_denoise): os.remove(self.temp_output_denoise)
            denoise_engine.process_images(
                in_folder, 
                self.temp_output_denoise, 
                zoom_in=is_zoom_in, 
                static_mode=is_static, 
                log_callback=lambda m: self.after(0, self.log_denoise, m)
            )
            self.after(0, lambda: self.save_result(self.temp_output_denoise, f"{os.path.basename(in_folder)}_denoised.png", self.log_denoise))
        except Exception as e:
            self.after(0, self.log_denoise, loc.get("error") + str(e))
        finally:
            self.after(0, lambda: [self.btn_denoise.configure(state="normal", text=loc.get("btn_process_denoise")), setattr(self, 'is_processing', False)])


    # ==========================
    # TAB 2: AI UPSCALING
    # ==========================
    def setup_ai_tab(self):
        tab = self.tab_ai
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.file_input_ai = ctk.StringVar()
        
        # 1. Input
        self.lbl_upscale_img = ctk.CTkLabel(tab, text=loc.get("label_select_image"), font=self.FONTS["label"], text_color=self.COLORS["text_label"])
        self.lbl_upscale_img.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.entry_ai = ctk.CTkEntry(input_frame, textvariable=self.file_input_ai, placeholder_text=loc.get("placeholder_image"), height=35, font=self.FONTS["entry"])
        self.entry_ai.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_browse_ai = ctk.CTkButton(input_frame, text=loc.get("browse"), command=lambda: self.browse_file(self.file_input_ai), width=90, height=35, fg_color=self.COLORS["input_bg"])
        self.btn_browse_ai.pack(side="right")

        # 2. Controls
        action_frame = ctk.CTkFrame(tab, fg_color="transparent")
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        # Right Side: Upscale Button (Moved first to pack right)
        self.btn_upscale = ctk.CTkButton(action_frame, text=loc.get("btn_upscale"), command=self.start_upscale, width=180, height=50, font=self.FONTS["button"], fg_color=self.COLORS["accent_ai"], hover_color=self.COLORS["accent_ai_hover"])
        self.btn_upscale.pack(side="right", padx=(10, 0))

        # Left Side: Settings container
        settings_frame = ctk.CTkFrame(action_frame, fg_color="transparent")
        settings_frame.pack(side="left", fill="x", expand=True)

        # Row 1: Model
        model_row = ctk.CTkFrame(settings_frame, fg_color="transparent")
        model_row.pack(fill="x", pady=(0, 5))

        self.lbl_model = ctk.CTkLabel(model_row, text=loc.get("label_model"), font=self.FONTS["label"], text_color=self.COLORS["text_label"], width=70, anchor="w")
        self.lbl_model.pack(side="left", padx=(0, 5))
        
        models = [
            loc.get("model_anime"),
            loc.get("model_general"),
            loc.get("model_fsrcnn"),
            loc.get("model_fsrcnn_2x"),
            loc.get("model_edsr")
        ]
        self.model_selector = ctk.CTkOptionMenu(model_row, values=models, width=200, fg_color=self.COLORS["input_bg"], button_color=self.COLORS["accent_ai"], button_hover_color=self.COLORS["accent_ai_hover"])
        self.model_selector.pack(side="left")

        # Row 2: Resolution
        res_row = ctk.CTkFrame(settings_frame, fg_color="transparent")
        res_row.pack(fill="x")

        self.lbl_res = ctk.CTkLabel(res_row, text="Out Res:", font=self.FONTS["label"], text_color=self.COLORS["text_label"], width=70, anchor="w")
        self.lbl_res.pack(side="left", padx=(0, 5))
        
        self.res_selector = ctk.CTkOptionMenu(
            res_row, 
            values=["Auto (4x)", "2160p (4k)", "1440p (QHD)", "1080p (FHD)"], 
            width=200, 
            fg_color=self.COLORS["input_bg"], 
            button_color=self.COLORS["accent_ai"], 
            button_hover_color=self.COLORS["accent_ai_hover"]
        )
        self.res_selector.pack(side="left")

        # 3. Log
        self.log_ai_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log_ai"], font=self.FONTS["log"])
        self.log_ai_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_ai(loc.get("log_upscale_ready"))

    def log_ai(self, msg):
        self._log(self.log_ai_box, msg)

    def start_upscale(self):
        if self.is_processing: return
        in_file = self.file_input_ai.get()
        if not in_file or not os.path.exists(in_file): return self.log_ai(loc.get("invalid_file"))

        mode_str = self.model_selector.get()
        # Determine strict key from localized string
        # This is slightly fragile if translation changes drastically, but works for now as long as keywords exist
        if "ANIME" in mode_str:
            model_key = "anime"
        elif "GENERAL" in mode_str:
            model_key = "general"
        elif "EDSR" in mode_str:
            model_key = "edsr"
        elif "2x" in mode_str or "2X" in mode_str:
            model_key = "fsrcnn_2x"
        else:
            model_key = "fsrcnn"

        self.is_processing = True
        self.btn_upscale.configure(state="disabled", text=loc.get("processing"))
        self.log_ai_box.delete("1.0", "end")
        self.log_ai(loc.get("log_upscale_start", model_key))
        
        # Parse Resolution
        res_str = self.res_selector.get()
        target_height = 0
        if "2160p" in res_str: target_height = 2160
        elif "1440p" in res_str: target_height = 1440
        elif "1080p" in res_str: target_height = 1080
        
        threading.Thread(target=self.run_upscale, args=(in_file, model_key, target_height)).start()

    def run_upscale(self, in_file, model_key, target_height=0):
        try:
            # Determine suffix based on target resolution
            res_suffix = "_4x"
            if target_height == 2160: res_suffix = "_4k"
            elif target_height == 1440: res_suffix = "_1440p"
            elif target_height == 1080: res_suffix = "_1080p"

            # External RealESRGAN (Anime or General)
            if model_key in ["anime", "general"]:
                self.after(0, self.log_ai, loc.get("log_ncnn_start", model_key.upper()))
                
                anime_ai = anime_upscaler.AnimeUpscaler()
                
                # "realesrgan-x4plus-anime" vs "realesrgan-x4plus"
                ncnn_model_name = "realesrgan-x4plus-anime" if model_key == "anime" else "realesrgan-x4plus"
                
                if os.path.exists(self.temp_output_upscale): os.remove(self.temp_output_upscale)
                
                anime_ai.upscale(
                    in_file, 
                    self.temp_output_upscale, 
                    model=ncnn_model_name, 
                    target_height=target_height,
                    log_callback=lambda m: self.after(0, self.log_ai, m)
                )
                
                self.after(0, self.log_ai, loc.get("success"))
                self.after(0, lambda: self.save_result(self.temp_output_upscale, f"{os.path.basename(in_file).split('.')[0]}_{model_key}{res_suffix}.png", self.log_ai))
            
            # OpenCV (Pure Python)
            else:
                self.after(0, self.log_ai, "Loading image...")
                img = cv2.imread(in_file)
                if img is None: raise Exception("Read Error.")
                
                ai = upscaler.AIUpscaler(model_type=model_key)
                self.after(0, self.log_ai, loc.get("processing"))
                result = ai.upscale(img, target_height=target_height)
                
                if os.path.exists(self.temp_output_upscale): os.remove(self.temp_output_upscale)
                cv2.imwrite(self.temp_output_upscale, result)
                self.after(0, self.log_ai, loc.get("success"))
                self.after(0, lambda: self.save_result(self.temp_output_upscale, f"{os.path.basename(in_file).split('.')[0]}_{model_key}{res_suffix}.png", self.log_ai))

        except Exception as e:
            self.after(0, self.log_ai, loc.get("error") + str(e))
        finally:
            self.after(0, lambda: [self.btn_upscale.configure(state="normal", text=loc.get("btn_upscale")), setattr(self, 'is_processing', False)])


    # ==========================
    # TAB 3: ENHANCE (POST-PROCESS)
    # ==========================
    def setup_enhance_tab(self):
        tab = self.tab_enhance
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.file_input_fx = ctk.StringVar()
        self.sharpness_val = ctk.DoubleVar(value=0.5)
        self.use_hdr = ctk.BooleanVar(value=False)

        # 1. Input
        self.lbl_enhance_img = ctk.CTkLabel(tab, text=loc.get("label_select_image"), font=self.FONTS["label"], text_color=self.COLORS["text_label"])
        self.lbl_enhance_img.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.entry_enhance = ctk.CTkEntry(input_frame, textvariable=self.file_input_fx, placeholder_text=loc.get("placeholder_image"), height=35, font=self.FONTS["entry"])
        self.entry_enhance.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_browse_enhance = ctk.CTkButton(input_frame, text=loc.get("browse"), command=lambda: self.browse_file(self.file_input_fx), width=90, height=35, fg_color=self.COLORS["input_bg"])
        self.btn_browse_enhance.pack(side="right")

        # 2. Controls
        ctrl_frame = ctk.CTkFrame(tab, fg_color="transparent")
        ctrl_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        ctrl_frame.grid_columnconfigure(0, weight=1) 
        ctrl_frame.grid_columnconfigure(1, weight=0) 
        ctrl_frame.grid_columnconfigure(2, weight=0) 

        # Sharpness Slider
        sl_frame = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        sl_frame.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        
        self.lbl_sharpness_title = ctk.CTkLabel(sl_frame, text=loc.get("label_sharpness"), font=("Roboto", 11))
        self.lbl_sharpness_title.pack(anchor="w")
        self.lbl_sharp = ctk.CTkLabel(sl_frame, text="60%", font=("Roboto", 11, "bold"), text_color=self.COLORS["accent_fx"])
        self.lbl_sharp.pack(side="right", anchor="e")
        
        self.slider_sharp = ctk.CTkSlider(sl_frame, from_=0, to=200, variable=self.sharpness_val, number_of_steps=20, 
                                          progress_color=self.COLORS["accent_fx"], button_color=self.COLORS["accent_fx"], 
                                          button_hover_color=self.COLORS["accent_fx_hover"], 
                                          command=lambda v: self.lbl_sharp.configure(text=f"{int(v)}%"))
        self.slider_sharp.set(60)
        self.slider_sharp.pack(fill="x", pady=5)

        # HDR Switch
        self.sw_hdr = ctk.CTkSwitch(ctrl_frame, text="HDR", variable=self.use_hdr, progress_color=self.COLORS["accent_fx"], width=60)
        self.sw_hdr.grid(row=0, column=1, padx=10)

        # Apply Button
        self.btn_enhance = ctk.CTkButton(ctrl_frame, text=loc.get("btn_apply"), command=self.start_enhance, width=100, height=40, font=self.FONTS["button"], fg_color=self.COLORS["accent_fx"], hover_color=self.COLORS["accent_fx_hover"])
        self.btn_enhance.grid(row=0, column=2, padx=(10, 0))

        # 3. Log
        self.log_fx_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log_fx"], font=self.FONTS["log"])
        self.log_fx_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_fx(loc.get("log_enhance_ready"))

    def log_fx(self, msg):
        self._log(self.log_fx_box, msg)

    def start_enhance(self):
        if self.is_processing: return
        in_file = self.file_input_fx.get()
        if not in_file or not os.path.exists(in_file): return self.log_fx(loc.get("invalid_file"))
        
        self.is_processing = True
        self.btn_enhance.configure(state="disabled", text="...")
        self.log_fx_box.delete("1.0", "end")
        self.log_fx(loc.get("log_enhance_start"))
        threading.Thread(target=self.run_enhance, args=(in_file,)).start()

    def run_enhance(self, in_file):
        try:
            img = cv2.imread(in_file)
            if img is None: raise Exception("Read Error.")
            
            sharp_val = self.sharpness_val.get()
            sharp_strength = sharp_val / 100.0
            
            if sharp_val > 0:
                self.after(0, self.log_fx, loc.get("log_applying_sharp", int(sharp_val)))
                img = enhancer.apply_sharpen(img, strength=sharp_strength)
            
            if self.use_hdr.get():
                self.after(0, self.log_fx, loc.get("log_applying_hdr"))
                img = enhancer.apply_hdr(img)
            
            if os.path.exists(self.temp_output_enhance): os.remove(self.temp_output_enhance)
            cv2.imwrite(self.temp_output_enhance, img)
            
            self.after(0, self.log_fx, loc.get("success"))
            self.after(0, lambda: self.save_result(self.temp_output_enhance, f"{os.path.basename(in_file).split('.')[0]}_enhanced.png", self.log_fx))
        except Exception as e:
            self.after(0, self.log_fx, loc.get("error") + str(e))
        finally:
            self.after(0, lambda: [self.btn_enhance.configure(state="normal", text=loc.get("btn_apply")), setattr(self, 'is_processing', False)])



    # ==========================
    # TAB 4: CONVERT (PNG -> JPG)
    # ==========================
    def setup_convert_tab(self):
        tab = self.tab_convert
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(3, weight=1)

        self.file_input_convert = ctk.StringVar()
        self.quality_val = ctk.DoubleVar(value=95)

        # 1. Input
        self.lbl_convert_img = ctk.CTkLabel(tab, text=loc.get("label_convert_img"), font=self.FONTS["label"], text_color=self.COLORS["text_label"])
        self.lbl_convert_img.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        input_frame = ctk.CTkFrame(tab, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", padx=10)
        
        self.entry_convert = ctk.CTkEntry(input_frame, textvariable=self.file_input_convert, placeholder_text=loc.get("placeholder_image"), height=35, font=self.FONTS["entry"])
        self.entry_convert.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_browse_convert = ctk.CTkButton(input_frame, text=loc.get("browse"), command=lambda: self.browse_file(self.file_input_convert), width=90, height=35, fg_color=self.COLORS["input_bg"])
        self.btn_browse_convert.pack(side="right")

        # 2. Controls
        ctrl_frame = ctk.CTkFrame(tab, fg_color="transparent")
        ctrl_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=15)
        
        # Quality Slider
        sl_frame = ctk.CTkFrame(ctrl_frame, fg_color="transparent")
        sl_frame.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.lbl_quality_title = ctk.CTkLabel(sl_frame, text=loc.get("label_quality"), font=("Roboto", 11))
        self.lbl_quality_title.pack(anchor="w")
        self.lbl_quality = ctk.CTkLabel(sl_frame, text="95", font=("Roboto", 11, "bold"), text_color=self.COLORS["accent_fx"])
        self.lbl_quality.pack(side="right", anchor="e")
        
        self.slider_quality = ctk.CTkSlider(sl_frame, from_=0, to=100, variable=self.quality_val, number_of_steps=100, 
                                          progress_color=self.COLORS["accent_fx"], button_color=self.COLORS["accent_fx"], 
                                          button_hover_color=self.COLORS["accent_fx_hover"], 
                                          command=lambda v: self.lbl_quality.configure(text=f"{int(v)}"))
        self.slider_quality.set(95)
        self.slider_quality.pack(fill="x", pady=5)

        # Convert Button
        self.btn_convert = ctk.CTkButton(ctrl_frame, text=loc.get("btn_convert"), command=self.start_convert, width=120, height=45, font=self.FONTS["button"], fg_color=self.COLORS["accent"], hover_color=self.COLORS["accent_hover"])
        self.btn_convert.pack(side="right")

        # 3. Log
        self.log_convert_box = ctk.CTkTextbox(tab, fg_color=self.COLORS["log_bg"], text_color=self.COLORS["text_log"], font=self.FONTS["log"])
        self.log_convert_box.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_convert(loc.get("log_convert_ready"))

    def log_convert(self, msg):
        self._log(self.log_convert_box, msg)

    def start_convert(self):
        if self.is_processing: return
        in_file = self.file_input_convert.get()
        if not in_file or not os.path.exists(in_file): return self.log_convert(loc.get("invalid_file"))
        
        self.is_processing = True
        self.btn_convert.configure(state="disabled", text="...")
        self.log_convert_box.delete("1.0", "end")
        self.log_convert(loc.get("log_convert_start"))
        threading.Thread(target=self.run_convert, args=(in_file,)).start()

    def run_convert(self, in_file):
        try:
            img = cv2.imread(in_file)
            if img is None: raise Exception("Read Error.")
            
            quality = int(self.quality_val.get())
            
            if os.path.exists(self.temp_output_convert): os.remove(self.temp_output_convert)
            
            # Save to temporary JPG
            cv2.imwrite(self.temp_output_convert, img, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
            
            self.after(0, self.log_convert, loc.get("success"))
            self.after(0, lambda: self.save_result(self.temp_output_convert, f"{os.path.basename(in_file).split('.')[0]}.jpg", self.log_convert))
        except Exception as e:
            self.after(0, self.log_convert, loc.get("error") + str(e))
        finally:
            self.after(0, lambda: [self.btn_convert.configure(state="normal", text=loc.get("btn_convert")), setattr(self, 'is_processing', False)])


    # ==========================
    # HELPERS
    # ==========================
    def _log(self, box, msg):
        box.configure(state="normal")
        box.insert("end", msg + "\n")
        box.see("end")
        box.configure(state="disabled")

    def browse_file(self, var):
        f = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg")])
        if f: var.set(f)

    # Save Result Helper
    def save_result(self, temp_path, suggested_name, logger_func):
        save_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("JPG Image", "*.jpg")], title=loc.get("save_title"), initialfile=suggested_name, initialdir=os.path.dirname(self.folder_input.get() or "."))   
        if save_path:
            try:
                ext = os.path.splitext(save_path)[1].lower()
                
                if ext in [".jpg", ".jpeg"]:
                    img = cv2.imread(temp_path)
                    # Quality 95
                    cv2.imwrite(save_path, img, [int(cv2.IMWRITE_JPEG_QUALITY), 95])
                else:
                    shutil.copy2(temp_path, save_path)

                try: os.remove(temp_path) 
                except: pass
                
                logger_func(loc.get("saved_at", save_path))
                try: os.startfile(os.path.dirname(save_path))
                except: pass
            except Exception as e:
                logger_func(loc.get("error") + str(e))
        else:
            logger_func(loc.get("save_cancel"))

if __name__ == "__main__":
    app = ModernDenoiseApp()
    app.mainloop()
