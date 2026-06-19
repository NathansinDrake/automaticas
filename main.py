import os
import sys
import subprocess
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image

ctk.set_appearance_mode("dark")


class GestionAbblo(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gestion Abblo 3.0")
        ancho_ventana = 620
        alto_ventana = 550
        self.centrar_ventana(ancho_ventana, alto_ventana)
        self.configure(fg_color="#0F172A")

        self.ruta_assets = os.path.join(os.path.dirname(__file__), "logi", "assets")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.header_label = ctk.CTkLabel(
            self,
            text="PANEL DE CONTROL",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color="#F8FAFC"
        )
        self.header_label.grid(row=0, column=0, pady=(20, 5))

        self.tabview = ctk.CTkTabview(
            self,
            fg_color="#1E293B",
            corner_radius=15,
            segmented_button_fg_color="#0F172A",
            segmented_button_selected_color="#3B82F6",
            segmented_button_selected_hover_color="#2563EB",
            text_color="#F8FAFC"
        )
        self.tabview.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")

        self.tabview.add("📊 Utilidades de Datos")
        self.tabview.add("🔍 Consultas DB")
        self.tabview.add("☁️ EndPoint API")

        self.datos_items = [
            ("Conteo Alumnos", "stat.png", "#680148", "#7B0E59", "utilidades\\counter.py"),
            ("Extraer CSV", "extract.png", "#0C4A6E", "#075985", "utilidades\\extract.py"),
            ("Buscar Estudiante", "user.png", "#680148", "#7B0E59", "utilidades\\search.py"),
            ("Buscar Masivo", "exploration.png", "#0C4A6E", "#075985", "utilidades\\searchMasive.py"),
            ("Crear Carpeta", "folder.png", "#680148", "#7B0E59", "utilidades\\crearCarpetas.py"),
            ("Limpiar Datos", "cleaning.png", "#0C4A6E", "#075985", "utilidades\\limpiador.py"),
            ("Reporte Casos", "compare.png", "#680148", "#7B0E59", "utilidades\\generar_reporte_casos.py"),
        ]

        self.db_items = [
            ("Buscar Estudiante", "search.png", "#680148", "#8E0061", "database\\searchDB.py"),
            ("Rastreo DB", "exploration.png", "#07537E", "#1481BB", "database\\searchMasiveDB.py"),
            ("Hist. Alumno", "down.png", "#680148", "#8E0061", "database\\historico.py"),
            ("Hist. Masivo", "down.png", "#07537E", "#1481BB", "database\\historicoMasive.py"),
        ]

        self.api_items = [
            ("Asignar Acts.", "assignment.png", "#680148", "#7B0E59", "endpoints\\uploader_gui.py"),
            ("Carga a EndPoint", "up-loading.png", "#0C4A6E", "#075985", "endpoints\\bulk_creation.py"),
            ("Cambiar de Grupo", "change.png", "#680148", "#7B0E59", "endpoints\\changeGroup.py"),
            ("Login a EndPoint", "login.png", "#0C4A6E", "#075985", "endpoints\\loginEndpoint.py"),
            ("Fecha Fin Grupo", "exploration.png", "#680148", "#7B0E59", "endpoints\\extraer_grupos.py"),
        ]

        self.llenar_pestaña_grilla(self.tabview.tab("📊 Utilidades de Datos"), self.datos_items)
        self.llenar_pestaña_grilla(self.tabview.tab("🔍 Consultas DB"), self.db_items)
        self.llenar_pestaña_grilla(self.tabview.tab("☁️ EndPoint API"), self.api_items)

        self.footer = ctk.CTkLabel(
            self, text="Gestionador de apps v3.0",
            font=ctk.CTkFont(size=12), text_color="#64748B"
        )
        self.footer.grid(row=2, column=0, pady=20)

    def centrar_ventana(self, ancho, alto):
        pantalla_ancho = self.winfo_screenwidth()
        pantalla_alto = self.winfo_screenheight()
        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    def obtener_imagen(self, nombre_archivo):
        if nombre_archivo == "placeholder":
            return None
        ruta = os.path.join(self.ruta_assets, nombre_archivo)

        if os.path.exists(ruta):
            try:
                img = Image.open(ruta)
                return ctk.CTkImage(light_image=img, dark_image=img, size=(22, 22))
            except Exception as e:
                print(f"[!!] No se pudo cargar {nombre_archivo}: {e}")
                return None
        else:
            print(f"[ERR] No existe: {ruta}")

        return None

    def llenar_pestaña_grilla(self, tab_objeto, items):
        tab_objeto.grid_columnconfigure(0, weight=1)
        tab_objeto.grid_columnconfigure(1, weight=1)

        for i, (texto, img_name, color, h_color, archivo) in enumerate(items):
            fila = i // 2
            columna = i % 2

            img_icon = self.obtener_imagen(img_name)

            btn = ctk.CTkButton(
                tab_objeto,
                text=texto,
                image=img_icon,
                compound="top",
                height=65,
                font=ctk.CTkFont(family="Bahnschrift", size=13 if img_icon else 15, weight="bold"),
                fg_color=color,
                hover_color=h_color,
                corner_radius=10,
                text_color="#FFFFFF"
            )
            btn.configure(command=lambda b=btn, a=archivo, c=color: self.animar_y_ejecutar(b, a, c))
            btn.grid(row=fila, column=columna, padx=12, pady=8, sticky="ew")

    def animar_y_ejecutar(self, boton, archivo, color_original):
        boton.configure(fg_color="#475569", text_color="#CBD5E1")
        self.after(150, lambda: boton.configure(fg_color=color_original, text_color="#FFFFFF"))
        self.after(250, lambda: self.ejecutar_archivo(archivo))

    def ejecutar_archivo(self, nombre_archivo):
        ruta_script = os.path.join(os.path.dirname(__file__), "logi", nombre_archivo)
        if os.path.exists(ruta_script):
            try:
                subprocess.Popen(
                    [sys.executable, ruta_script]
                )
            except Exception as e:
                messagebox.showerror("Error", f"Fallo al ejecutar:\n{e}")
        else:
            messagebox.showwarning("No encontrado", f"No existe el archivo:\n{ruta_script}")


if __name__ == "__main__":
    app = GestionAbblo()
    app.mainloop()
