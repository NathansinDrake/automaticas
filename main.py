import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
import os

ctk.set_appearance_mode("dark")

class GestionAbblo(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestión Abblo")
        self.geometry("550x700")
        self.configure(fg_color="#0F172A")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header_label = ctk.CTkLabel(
            self, 
            text="PANEL DE GESTIÓN", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color="#F8FAFC"
        )
        self.header_label.grid(row=0, column=0, pady=(30, 20))

        self.main_frame = ctk.CTkFrame(
            self, 
            fg_color="#1E293B",
            corner_radius=15,
            border_width=1
        )
        self.main_frame.grid(row=1, column=0, padx=40, pady=(5, 15), sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.menu_items = [
            ("Crear Carpeta del Día", "📂", "#2563EB", "#2563EB", "crearCarpetas.py"),
            ("Conteo de Estudiantes", "📈", "#DC2626", "#DC2626", "counter.py"),
            ("Extraer información CSV", "📥", "#059669", "#059669", "extract.py"),
            ("Buscar Estudiante", "👤", "#D97706", "#D97706", "search.py"),
            ("Buscar Masivo (Niveles)", "📑🔍", "#4B5563", "#4B5563", "searchMasive.py"),
            ("Limpiar Columnas", "🧹", "#7C3AED", "#7C3AED", "limpiador.py"),
            ("Comparador de Datos", "⚖️", "#CD0E64", "#CD0E64", "comparador.py"),
            ("Asignar Actividades", "☁️", "#0F766E", "#0F766E", "uploader_gui.py"),
        ]

        self.crear_botones()

        self.footer = ctk.CTkLabel(
            self, 
            text="v2.0 • Programa de Gestión",
            font=ctk.CTkFont(size=12),
            text_color="#475569"
        )
        self.footer.grid(row=2, column=0, pady=15)

    def crear_botones(self):
        for i, (texto, icono, color, h_color, archivo) in enumerate(self.menu_items):
            btn = ctk.CTkButton(
                self.main_frame,
                text=f"{icono}  {texto}",
                height=48,
                font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
                fg_color=color,
                hover_color=h_color,
                corner_radius=8,
                anchor="center",
                command=lambda a=archivo: self.ejecutar_archivo(a),
            )
            btn.configure(command=lambda b=btn, a=archivo, c=color: self.animar_y_ejecutar(b, a, c))
            btn.grid(row=i, column=0, padx=25, pady=8, sticky="ew")
    def animar_y_ejecutar(self, boton, archivo, color_original):
        
        boton.configure(fg_color="#B7B7B7", text_color="#000000") 
        
        self.after(200, lambda: boton.configure(fg_color=color_original, text_color="#FFFFFF"))
        
        self.after(300, lambda: self.ejecutar_archivo(archivo))

    def ejecutar_archivo(self, nombre_archivo):
        ruta_script = os.path.join(os.path.dirname(__file__), "logi", nombre_archivo)
        if os.path.exists(ruta_script):
            try:
                subprocess.Popen([sys.executable, ruta_script], creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir:\n{e}")
        else:
            messagebox.showwarning("Archivo no encontrado", nombre_archivo)

if __name__ == "__main__":
    app = GestionAbblo()
    app.mainloop() 