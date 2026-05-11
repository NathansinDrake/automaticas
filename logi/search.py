import os
import sys
from utilidades import seleccionar_una_carpeta, leer_csv_seguro

print("--- BUSCADOR VISUAL DE ESTUDIANTES ---")
archivos_csv = seleccionar_una_carpeta()

if not archivos_csv:
    print("❌ No hay archivos para buscar.")
    sys.exit()

termino = input("\n🔍 Ingresa el nombre o ID a buscar: ").strip().lower()
encontrado = False

for ruta in archivos_csv:
    df = leer_csv_seguro(ruta)
    if df is not None:
        mask = df.apply(lambda row: row.astype(str).str.contains(termino, case=False).any(), axis=1)
        resultados = df[mask]
        
        if not resultados.empty:
            encontrado = True
            print(f"\n✅ Coincidencia encontrada en: {os.path.dirname(ruta)}")
            print(f"\n📄 Archivo: {os.path.basename(ruta)}")
            print(resultados.to_string(index=False))

if not encontrado:
    print(f"\n❌ No se encontró a '{termino}' en las carpetas seleccionadas.")

input("\nPresiona Enter para salir...")