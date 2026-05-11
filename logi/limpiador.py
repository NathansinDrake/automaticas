import os
import sys
import pandas as pd
from utilidades import leer_csv_seguro, seleccionar_una_carpeta

print("————— LIMPIADOR DE COLUMNAS ——————")
archivos_csv = seleccionar_una_carpeta()

if not archivos_csv:
    print("❌ No se seleccionaron archivos para limpiar.")
    sys.exit()

COLUMNAS_A_BORRAR = ["Name", "Llave", "name", "llave"] 

print(f"\n🧹 Se procesarán {len(archivos_csv)} archivos.")
confirmar = input(f"¿Estás seguro de eliminar las columnas {COLUMNAS_A_BORRAR} en todos los archivos? (s/n): ").lower()

if confirmar == 's':
    for ruta in archivos_csv:
        df = leer_csv_seguro(ruta)
        
        if df is not None:
            df.columns = df.columns.astype(str).str.strip().str.lower()
            df_limpio = df.drop(columns=COLUMNAS_A_BORRAR, errors="ignore")
            df_limpio.to_csv(ruta, index=False, encoding="utf-8")
            print(f"✅ Columnas eliminadas en: {os.path.basename(ruta)}")
            
    print("\n✨ Proceso de limpieza finalizado con éxito.")
else:
    print("\n⏭️ Operación cancelada por el usuario.")

input("\nPresiona Enter para cerrar...")