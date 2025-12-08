
import customtkinter as ctk
from tkinter import filedialog
import threading
import os
import shutil
import tempfile
import opencv  # Helper logic module

# --- CONFIGURATION ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")

class ModernDenoiseApp(ctk.CTk):
    # --- CONSTANTS & THEME ---
    COLORS = {
        "window_bg_alpha": 0.95,
        "card_bg": "#2b2b2b",
        "input_bg": "#343638",      # Default entry color for CTk is dark gray
        "log_bg": "#1a1a1a",
        "text_header": "#fafafa",
        "text_label": "#aaaaaa",
        "text_log": "#007C41",
        "accent": "#035096",        # Default CTk blue
        "accent_hover": "#003c7a",
        "btn_process_text": "#ffffff",
        "btn_disabled": "#555555"
    }

    FONTS = {
        "title": ("Roboto Medium", 24),
        "label": ("Roboto", 12, "bold"),
        "entry": ("Roboto", 13),
        "button": ("Roboto", 14, "bold"),
        "log": ("Consolas", 11)
    }

    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("Frame Denoise & Upscale")
        self.geometry("600x520")
        self.attributes('-alpha', self.COLORS["window_bg_alpha"])
        
        # Grid Layout Configuration
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)  # Log area expands

        # Variables
        self.folder_input = ctk.StringVar()
        self.zoom_in = ctk.BooleanVar(value=True)
        self.is_processing = False
        self.temp_output = os.path.join(tempfile.gettempdir(), "temp_denoised_result.png")

        # --- UI COMPONENTS ---

        # 1. Header
        self.lbl_title = ctk.CTkLabel(self, text="Denoise & Upscale", font=self.FONTS["title"], text_color=self.COLORS["text_header"])
        self.lbl_title.grid(row=0, column=0, pady=(20, 10), padx=20, sticky="w")

        # 2. Input Section (Card Style)
        self.frame_input = ctk.CTkFrame(self, corner_radius=15, fg_color=self.COLORS["card_bg"])
        self.frame_input.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.lbl_input = ctk.CTkLabel(self.frame_input, text="CARPETA DE FRAMES:", font=self.FONTS["label"], text_color=self.COLORS["text_label"])
        self.lbl_input.pack(anchor="w", padx=15, pady=(15, 5))
        
        self.input_row = ctk.CTkFrame(self.frame_input, fg_color="transparent")
        self.input_row.pack(fill="x", padx=15, pady=(0, 15))
        
        self.entry_input = ctk.CTkEntry(self.input_row, textvariable=self.folder_input, 
                                        placeholder_text="Selecciona la carpeta...", 
                                        height=35, border_width=0, corner_radius=8,
                                        font=self.FONTS["entry"])
        self.entry_input.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.btn_browse = ctk.CTkButton(self.input_row, text="Examinar", command=self.browse_input, 
                                        width=100, height=35, corner_radius=8, 
                                        fg_color=self.COLORS["input_bg"], hover_color="#4a4a4a")
        self.btn_browse.pack(side="right")

        # 3. Action Section
        self.frame_action = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_action.grid(row=2, column=0, padx=20, pady=5, sticky="ew")

        self.chk_zoom = ctk.CTkSwitch(self.frame_action, text="Zoom In", variable=self.zoom_in, 
                                    font=self.FONTS["entry"], progress_color=self.COLORS["accent"],
                                    command=self.update_zoom_label)
        self.chk_zoom.pack(side="left")

        self.btn_process = ctk.CTkButton(self.frame_action, text="PROCESAR", command=self.start_processing, 
                                        width=140, height=45, corner_radius=22, 
                                        font=self.FONTS["button"], 
                                        fg_color=self.COLORS["accent"], hover_color=self.COLORS["accent_hover"])
        self.btn_process.pack(side="right")

        # 4. Log Area (Terminal Style)
        self.log_box = ctk.CTkTextbox(self, corner_radius=15, 
                                    fg_color=self.COLORS["log_bg"], 
                                    text_color=self.COLORS["text_log"], 
                                    font=self.FONTS["log"])
        self.log_box.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="nsew")
        
        # Init Message
        self.log("Selecciona una carpeta para comenzar.")

    # --- LOGIC ---

    def update_zoom_label(self):
        if self.zoom_in.get():
            self.chk_zoom.configure(text="Zoom In")
        else:
            self.chk_zoom.configure(text="Zoom Out")

    def log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def browse_input(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder_input.set(folder)

    def start_processing(self):
        if self.is_processing: return
        
        in_folder = self.folder_input.get()
        if not in_folder or not os.path.exists(in_folder):
            self.log("ERROR: Carpeta inválida.")
            return

        self.is_processing = True
        self.btn_process.configure(state="disabled", text="Procesando...", fg_color=self.COLORS["btn_disabled"])
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log(f"--- INICIANDO PROCESO ---")
        
        # Run in thread
        threading.Thread(target=self.run_logic, args=(in_folder,)).start()

    def run_logic(self, in_folder):
        try:
            if os.path.exists(self.temp_output):
                os.remove(self.temp_output)
                
            opencv.process_images(
                folder_path=in_folder,
                output_path=self.temp_output,
                zoom_in=self.zoom_in.get(),
                log_callback=lambda m: self.after(0, self.log, m)
            )
            
            self.after(0, self.on_process_complete)

        except Exception as e:
            self.after(0, self.log, f"ERROR FATAL: {e}")
            self.is_processing = False
            self.after(0, lambda: self.btn_process.configure(state="normal", text="PROCESAR", fg_color=self.COLORS["accent"]))

    def on_process_complete(self):
        self.is_processing = False
        self.btn_process.configure(state="normal", text="PROCESAR", fg_color=self.COLORS["accent"])
        self.log("--- PROCESO COMPLETADO ---")
        

        # PROMPT USER TO SAVE
        input_path = self.folder_input.get()
        suggested_name = f"{os.path.basename(input_path)}_cleaned.png"
        
        save_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPG Image", "*.jpg")],
            title="Guardar Imagen Limpia Como...",
            initialfile=suggested_name,
            initialdir=input_path
        )
        
        if save_path:
            try:
                shutil.copy2(self.temp_output, save_path)
                try:
                    os.remove(self.temp_output)
                except:
                    pass
                    
                self.log(f"Guardado exitosamente en:\n{save_path}")
                os.startfile(os.path.dirname(save_path))
            except PermissionError:
                self.log(f"ERROR: ACCESO DENEGADO por Windows.")
            except Exception as e:
                self.log(f"Error al guardar archivo: {e}")
        else:
            self.log("Guardado cancelado por el usuario.")


if __name__ == "__main__":
    app = ModernDenoiseApp()
    app.mainloop()
