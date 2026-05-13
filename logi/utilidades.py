import pandas as pd
import os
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

def centrar_ventana(ventana, ancho, alto):
    ventana.update_idletasks()
    pantalla_ancho = ventana.winfo_screenwidth()
    pantalla_alto = ventana.winfo_screenheight()
    
    x = (pantalla_ancho // 2) - (ancho // 3)
    y = (pantalla_alto // 2) - (alto // 2)
    
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

def construir_consola(ventana, color_texto="#10B981", alto=180):

    ctk.CTkLabel(
        ventana,
        text="DETALLE DE LA OPERACIÓN:",
        font=ctk.CTkFont(size=11, weight="bold"),
        text_color="#94A3B8",
    ).pack(anchor="w", padx=35)

    ventana.consola = ctk.CTkTextbox(
        ventana,
        height=alto,
        fg_color="#020617",
        text_color=color_texto,
        font=ctk.CTkFont(family="Consolas", size=11),
    )
    ventana.consola.pack(padx=40, pady=(5, 10), fill="x")

    def _log_ui(msg):
        ventana.consola.insert("end", f"> {msg}\n")
        ventana.consola.see("end")

    def log(msg):
        ventana.after(0, _log_ui, msg)

    ventana.log = log


def construir_progreso(ventana, color_barra="#3B82F6"):

    ventana.progress_label = ctk.CTkLabel(
        ventana,
        text="",
        font=ctk.CTkFont(family="Consolas", size=11),
        text_color="#94A3B8",
    )
    ventana.progress_label.pack(anchor="w", padx=45)

    ventana.progress_bar = ctk.CTkProgressBar(
        ventana, width=470, height=10, progress_color=color_barra
    )
    ventana.progress_bar.set(0)
    ventana.progress_bar.pack(padx=40, pady=(2, 8))

    def _progreso_ui(actual, total):
        p = actual / total if total else 0
        ventana.progress_bar.set(p)
        ventana.progress_label.configure(
            text=f"Progreso: {actual}/{total}  ({p * 100:.1f}%)"
        )

    def actualizar_progreso(actual, total):
        ventana.after(0, _progreso_ui, actual, total)

    ventana.actualizar_progreso = actualizar_progreso


def construir_botones_accion(ventana, texto_ejecutar, color_ejecutar, hover_ejecutar,
                              cmd_ejecutar, cmd_cancelar):
    frame_botones = ctk.CTkFrame(ventana, fg_color="transparent")
    frame_botones.pack(pady=(0, 10))

    ventana.btn_ejecutar = ctk.CTkButton(
        frame_botones,
        text=texto_ejecutar,
        height=45,
        font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
        fg_color=color_ejecutar,
        hover_color=hover_ejecutar,
        command=cmd_ejecutar,
    )
    ventana.btn_ejecutar.pack(side="left", padx=(0, 10))

    ventana.btn_cancelar = ctk.CTkButton(
        frame_botones,
        text="✖ CANCELAR",
        height=45,
        font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
        fg_color="#DC2626",
        hover_color="#B91C1C",
        state="disabled",
        command=cmd_cancelar,
    )
    ventana.btn_cancelar.pack(side="left")

    def restablecer_boton(texto_reset=texto_ejecutar):
        ventana.after(0, lambda: (
            ventana.btn_ejecutar.configure(state="normal", text=texto_reset),
            ventana.btn_cancelar.configure(state="disabled"),
        ))

    ventana.restablecer_boton = restablecer_boton
