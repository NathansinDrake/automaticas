import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog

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
    """Recorre una lista de rutas y devuelve todos los CSV encontrados."""
    archivos_csv = []
    for c in lista_de_carpetas:
        for root_dir, _, files in os.walk(c):
            for file in files:
                # Filtramos para que sea CSV y no sea un consolidado previo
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
        return buscar_csvs_en_rutas([carpeta]) # Lo enviamos como lista de un solo elemento
    return []