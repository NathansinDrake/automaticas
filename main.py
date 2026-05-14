import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
import os

ctk.set_appearance_mode("dark")

class GestionAbblo(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestión Abblo 2.0")
        ancho_ventana = 600
        alto_ventana = 650

        self.centrar_ventana(ancho_ventana, alto_ventana)
        self.configure(fg_color="#0F172A")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header_label = ctk.CTkLabel(
            self, 
            text="PANEL DE CONTROL", 
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color="#F8FAFC"
        )
        self.header_label.grid(row=0, column=0, pady=(25, 5))

        self.tabview = ctk.CTkTabview(
            self, 
            fg_color="#1E293B", 
            corner_radius=15, 
            segmented_button_fg_color="#0F172A",
            segmented_button_selected_color="#3B82F6",
            segmented_button_selected_hover_color="#2563EB",
            text_color="#F8FAFC"
        )
        self.tabview.grid(row=1, column=0, padx=20, pady=16, sticky="nsew")

        self.tabview.add("📊 Utilidades de Datos")
        self.tabview.add("☁️ Consultas / EndPoint")

        self.datos_items = [
            ("Conteo Alumnos", "📈", "#CB032B", "#DB0E37", "counter.py"),
            ("Extraer CSV", "📥", "#037EB7", "#188DC3", "extract.py"),
            ("Buscar Estudiante", "👤", "#169D82", "#18B898", "search.py"),
            ("Buscar Masivo", "📑", "#0E42BA", "#3B82F6", "searchMasive.py"),
            ("Crear Carpeta", "📂", "#CD7B1D", "#E4950D", "crearCarpetas.py"),
            ("Limpiar Datos", "🧹", "#6617B6", "#5B33B8", "limpiador.py"),
            ("Comparador", "⚖️", "#DE01DE", "#E320E3", "comparador.py"),
        ]
    
        self.api_items = [
            ("Asignar Acts.", "🚀", "#CB031E", "#DB0E37", "uploader_gui.py"),
            ("Cambiar de Grupo", "🔄", "#6617B6", "#5B33B8", "changeGroup.py"),
            ("Buscar Estudiante", "🔍", "#0E42BA", "#3B82F6", "searchDB.py"),
            ("Carga a ENDpoint", "📤", "#169D82", "#18B898", "bulk_creation.py"),
        ]

        self.llenar_pestaña_grilla(self.tabview.tab("📊 Utilidades de Datos"), self.datos_items)
        self.llenar_pestaña_grilla(self.tabview.tab("☁️ Consultas / EndPoint"), self.api_items)

        self.footer = ctk.CTkLabel(self, text="Gestionador de apps v2.0", 
                                    font=ctk.CTkFont(size=12), text_color="#64748B")
        self.footer.grid(row=2, column=0, pady=15)

    def centrar_ventana(self, ancho, alto):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def llenar_pestaña_grilla(self, tab_objeto, items):
        tab_objeto.grid_columnconfigure(0, weight=1)
        tab_objeto.grid_columnconfigure(1, weight=1)
        
        for i, (texto, icono, color, h_color, archivo) in enumerate(items):
            fila = i // 2
            columna = i % 2

            btn = ctk.CTkButton(
                tab_objeto,
                text=f"{icono}\n{texto}",
                height=80,
                font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
                fg_color=color,
                hover_color=h_color,
                corner_radius=12,
                text_color="#FFFFFF"
            )
            btn.configure(command=lambda b=btn, a=archivo, c=color: self.animar_y_ejecutar(b, a, c))
            btn.grid(row=fila, column=columna, padx=15, pady=10, sticky="ew")

    def animar_y_ejecutar(self, boton, archivo, color_original):
        boton.configure(fg_color="#475569", text_color="#CBD5E1") 
        self.after(150, lambda: boton.configure(fg_color=color_original, text_color="#FFFFFF"))
        self.after(250, lambda: self.ejecutar_archivo(archivo))

    def ejecutar_archivo(self, nombre_archivo):
        ruta_script = os.path.join(os.path.dirname(__file__), "logi", nombre_archivo)
        if os.path.exists(ruta_script):
            try:
                subprocess.Popen([sys.executable, ruta_script], 
                                 creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
            except Exception as e:
                messagebox.showerror("Error", f"Fallo al ejecutar:\n{e}")
        else:
            messagebox.showwarning("No encontrado", f"No existe el archivo:\n{ruta_script}")

if __name__ == "__main__":
    app = GestionAbblo()
    app.mainloop()