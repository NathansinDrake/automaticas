import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog

# ── Constantes compartidas ─────────────────────────────────────────

COLUMNAS_EXCLUIDAS = ["name", "llave", "Name", "Llave"]

PATHS = {
    "DOCS_BASE": os.path.expanduser("~/Documents/Documentacion"),
    "REPORTES_DIR": os.path.join(
        os.path.expanduser("~"), "Documents", "Documentacion", "Reportes_Abblo"
    ),
    "PERIODOS_DIR": os.path.join(
        os.path.expanduser("~"), "Documents", "Documentacion", "periodo 2026 - 1"
    ),
}

# ── CSV helpers ───────────────────────────────────────────────────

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

def normalizar_columnas(df):
    df.columns = [str(c).strip().lower() for c in df.columns]
    col_periodo = next((c for c in df.columns if 'period' in c or 'ciclo' in c), None)
    if col_periodo:
        valores_periodo = df[col_periodo]
        df = df.drop(columns=[c for c in df.columns if 'period' in c or 'ciclo' in c])
        df.insert(0, 'period', valores_periodo)
    df = df.loc[:, ~df.columns.duplicated()]
    return df

def buscar_en_csvs(archivos, termino):
    resultados = []
    for ruta in archivos:
        df = leer_csv_seguro(ruta)
        if df is not None:
            mask = df.apply(
                lambda row: row.astype(str).str.contains(termino, case=False).any(),
                axis=1
            )
            coincidencias = df[mask]
            if not coincidencias.empty:
                resultados.append((ruta, coincidencias))
    return resultados

def extraer_nivel_columna(df):
    col_lower = [str(c).lower().strip() for c in df.columns]
    for i, nombre in enumerate(col_lower):
        if 'level' in nombre or 'nivel' in nombre:
            return i
    return None

# ── File selection ────────────────────────────────────────────────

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

def seleccionar_un_archivo(titulo, tipos=None):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta = filedialog.askopenfilename(title=titulo, filetypes=tipos or [])
    root.destroy()
    return ruta
