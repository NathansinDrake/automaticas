import os
import sys
from utilidades import seleccionar_una_carpeta, leer_csv_seguro

print("--- BUSCADOR VISUAL DE ESTUDIANTES ---")
archivos_csv = seleccionar_una_carpeta()

if not archivos_csv:
    print("❌ No hay archivos para buscar.")
    sys.exit()

while True:
    termino = input("\n🔍 Ingresa NOMBRE o ID (o escribe 's' para salir): ").strip().lower()
    if termino == 's':
        print("👋 Saliendo del buscador...")
        break

    encontrado = False

    for ruta in archivos_csv:
        df = leer_csv_seguro(ruta)
        if df is not None:
            mask = df.apply(lambda row: row.astype(str).str.contains(termino, case=False).any(), axis=1)
            resultados = df[mask]
            
            if not resultados.empty:
                encontrado = True
                print(f"\n✅ Coincidencia encontrada en: {os.path.basename(ruta)}")
                print("-" * 50)
                print(resultados.to_string(index=False))
                print("-" * 50)

    if not encontrado:
        print(f"\n❌ No se encontró a '{termino}' en los archivos seleccionados.")

    continuar = input("\n[F] Nueva búsqueda | [S] Salir: ").strip().lower()
    
    if continuar == 's':
        print("👋 Saliendo...")
        break