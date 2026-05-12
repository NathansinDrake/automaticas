import pandas as pd
import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

def leer_csv_seguro(ruta):
    try:
        df = pd.read_csv(ruta, sep=None, engine='python', encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(ruta, sep=None, engine='python', encoding='latin-1')
    except Exception as e:
        print(f"❌ No se pudo leer {os.path.basename(ruta)}: {e}")
        return None
    return df

def buscar_csvs_en_rutas(lista_de_carpetas):
    archivos_csv = []
    for c in lista_de_carpetas:
        for root_dir, _, files in os.walk(c):
            for file in files:
                if file.lower().endswith(".csv") and "consolidado" not in file.lower():
                    archivos_csv.append(os.path.join(root_dir, file))
    return archivos_csv

def seleccionar_multiples_carpetas():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)

    rutas = []
    print("📂 Modo Masivo: Selecciona carpetas (Cancela para terminar)")
    while True:
        carpeta = filedialog.askdirectory(title="Selecciona carpeta para añadir al escaneo")
        if not carpeta:
            break
        rutas.append(carpeta)
        print(f"✅ Añadida: {carpeta}")

    root.destroy()
    return buscar_csvs_en_rutas(rutas)

def seleccionar_una_carpeta():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)

    carpeta = filedialog.askdirectory(title="Selecciona la carpeta de trabajo")
    root.destroy()

    if carpeta:
        print(f"📂 Carpeta seleccionada: {carpeta}")
        return buscar_csvs_en_rutas([carpeta])
    return []

def _lanzar_script(nombre_archivo: str):
    carpeta_base = os.path.dirname(os.path.abspath(__file__))
    ruta = os.path.join(carpeta_base, nombre_archivo)

    if not os.path.exists(ruta):
        ctk.CTkToplevel().destroy()
        tk.TclError(
            "Archivo no encontrado",
            f"No se encontró '{nombre_archivo}' en:\n{carpeta_base}\n\n"
            "Asegúrate de que todos los scripts estén en la misma carpeta."
        )
        return

    subprocess.Popen([sys.executable, ruta])

class MenuPrincipal(ctk.CTk):
    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")

        self.title("Panel de Herramientas")
        self.geometry("480x560")
        self.resizable(False, False)
        self.configure(fg_color="#0A0F1E")

        self._construir_ui()

    def _construir_ui(self):

        header = ctk.CTkFrame(self, fg_color="#0F172A", corner_radius=0, height=90)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="⚙  PANEL DE HERRAMIENTAS",
            font=ctk.CTkFont(family="Segoe UI", size=19, weight="bold"),
            text_color="#F1F5F9",
        ).place(relx=0.5, rely=0.42, anchor="center")

        ctk.CTkLabel(
            header,
            text="Selecciona la herramienta que quieres abrir",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="#475569",
        ).place(relx=0.5, rely=0.72, anchor="center")

        ctk.CTkFrame(self, fg_color="#1E293B", height=2).pack(fill="x")

        contenedor = ctk.CTkFrame(self, fg_color="transparent")
        contenedor.pack(padx=35, pady=30, fill="both", expand=True)

        herramientas = [
            {
                "icono": "📤",
                "titulo": "Asignador de Actividades",
                "descripcion": "Carga masiva de actividades a grupos\nvía API. Lee IDs desde un .txt.",
                "color": "#059669",
                "hover": "#047857",
                "script": "uploader_gui.py",
            },
            {
                "icono": "🔄",
                "titulo": "Reset File Token",
                "descripcion": "Reinicia tokens de carga de archivo\npor número de identificación.",
                "color": "#7C3AED",
                "hover": "#6D28D9",
                "script": "reset_token_gui.py",
            },
        ]

        for h in herramientas:
            self._tarjeta(contenedor, h)

        ctk.CTkFrame(self, fg_color="#1E293B", height=2).pack(fill="x")

        ctk.CTkLabel(
            self,
            text=f"Scripts en: {os.path.dirname(os.path.abspath(__file__))}",
            font=ctk.CTkFont(family="Consolas", size=9),
            text_color="#334155",
        ).pack(pady=10)

    def _tarjeta(self, padre, datos: dict):
        """Crea una tarjeta de herramienta con botón de lanzamiento."""

        frame = ctk.CTkFrame(
            padre,
            fg_color="#1E293B",
            corner_radius=14,
            border_width=1,
            border_color="#334155",
        )
        frame.pack(fill="x", pady=10)

        fila = ctk.CTkFrame(frame, fg_color="transparent")
        fila.pack(fill="x", padx=18, pady=16)

        ctk.CTkLabel(
            fila,
            text=datos["icono"],
            font=ctk.CTkFont(size=30),
        ).pack(side="left", padx=(0, 14))

        textos = ctk.CTkFrame(fila, fg_color="transparent")
        textos.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            textos,
            text=datos["titulo"],
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color="#F1F5F9",
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            textos,
            text=datos["descripcion"],
            font=ctk.CTkFont(family="Bahnschrift", size=11),
            text_color="#64748B",
            anchor="w",
            justify="left",
        ).pack(anchor="w")

        # Botón
        script = datos["script"]
        ctk.CTkButton(
            fila,
            text="Abrir",
            width=70,
            height=34,
            font=ctk.CTkFont(family="Bahnschrift", size=13, weight="bold"),
            fg_color=datos["color"],
            hover_color=datos["hover"],
            corner_radius=8,
            command=lambda s=script: _lanzar_script(s),
        ).pack(side="right")

if __name__ == "__main__":
    app = MenuPrincipal()
    app.mainloop()