import os
import sys
from utilidades import seleccionar_una_carpeta, leer_csv_seguro

print("——— CONTADOR DE ESTUDIANTES ———")

archivos_csv = seleccionar_una_carpeta()

if not archivos_csv:
    print("❌ Sin archivos para contar.")
    sys.exit()

total_general = 0

for ruta in archivos_csv:
    df = leer_csv_seguro(ruta)
    if df is not None:
        conteo = len(df)
        total_general += conteo
        print(f"📈 {os.path.basename(ruta)}: {conteo} estudiantes")

print(f"\n{'—'*40}")
print(f"🏆 TOTAL GLOBAL: {total_general} estudiantes")
print(f"{'—'*40}")

input("\nPresiona Enter para salir...")