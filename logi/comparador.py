import os
import pandas as pd
import tkinter as tk
from tkinter import filedialog
import warnings

warnings.filterwarnings("ignore")

def seleccionar_archivo(titulo):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta = filedialog.askopenfilename(title=titulo)
    root.destroy()
    return ruta

def extraer_identificaciones_maestro(ruta):
    ext = os.path.splitext(ruta)[1].lower()
    try:
        if ext in ['.xlsx', '.xls']:
            df = pd.read_excel(ruta, header=None)
        else:
            df = pd.read_csv(ruta, sep=None, engine='python', header=None, encoding='latin-1')

        todo_el_texto = df.astype(str).values.flatten()

        limpio = {str(dato).strip().replace('.0', '') for dato in todo_el_texto if dato != 'nan'}
        return limpio
    except Exception as e:
        print(f"❌ Error procesando el archivo maestro: {e}")
        return set()

def comparador_abblo_v3():
    print("—"*60)
    print("🚀 COMPARADOR)")
    print("—"*60)
    print("\n selecciona el Reporte (xlsx, csv)\n")
    print("—"*60)

    file_maestro = seleccionar_archivo("SELECCIONA EL REPORTE (Excel con encabezados)")

    print("\n selecciona la lista TXT (ID's) \n")
    print("—"*60)
    file_lista = seleccionar_archivo("SELECCIONA LA LISTA TXT (IDs)")

    if not file_maestro or not file_lista:
        print("❌ Operación cancelada.")
        return

    print("⏳ Analizando estructura del reporte...")
    universo_maestro = extraer_identificaciones_maestro(file_maestro)

    if not universo_maestro:
        print("❌ No se pudo extraer información del maestro.")
        return

    try:
        with open(file_lista, 'r', encoding='latin-1', errors='ignore') as f:
            ids_a_buscar = [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"❌ Error leyendo el TXT: {e}")
        return

    print("\n" + "—"*70)
    print(f"{'IDENTIFICACIÓN BUSCADA':<30} | {'ESTADO EN REPORTE'}")
    print("—"*70)

    encontrados = 0
    faltantes = 0

    for id_target in ids_a_buscar:
        if id_target in universo_maestro:
            print(f"{id_target:<30} | ✅ ENCONTRADO")
            encontrados += 1
        else:
            print(f"{id_target:<30} | ❌ NO ESTÁ")
            faltantes += 1

    print("—"*70)
    print(f"📊 RESULTADO: {encontrados} encontrados | {faltantes} no aparecen.")
    print("—"*70)
    
    input("\nPresiona Enter para finalizar...")

if __name__ == "__main__":
    comparador_abblo_v3()