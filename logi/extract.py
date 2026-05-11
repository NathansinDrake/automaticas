import os
import sys
import pandas as pd

sys.path.append(os.path.dirname(__file__))
from utilidades import leer_csv_seguro, seleccionar_multiples_carpetas
from mailer import enviar_reporte

print("——— REPORTE AUTOMÁTICO: SOPORTE ABBLO ———")

lista_csv = seleccionar_multiples_carpetas()

if not lista_csv:
    print("❌ No se encontraron archivos CSV en las carpetas seleccionadas.")
    input("Presiona Enter para salir...")
    sys.exit()

dataframes = []
COLUMNAS_EXCLUIDAS = ["name", "llave", "Name", "Llave"]

print(f"\n📊 Procesando {len(lista_csv)} archivos detectados...")

for ruta in lista_csv:
    df = leer_csv_seguro(ruta)
    if df is not None:
        df.columns = [str(c).strip().lower() for c in df.columns]
        
        col_periodo = next((c for c in df.columns if 'period' in c or 'ciclo' in c), None)
        
        if col_periodo:
            valores_periodo = df[col_periodo]
            df = df.drop(columns=[c for c in df.columns if 'period' in c or 'ciclo' in c])
            df.insert(0, 'period', valores_periodo)
        
        df = df.loc[:, ~df.columns.duplicated()]
        df = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
        
        dataframes.append(df)
        print(f"✅ Normalizado: {os.path.basename(ruta)}")

if dataframes:
    df_final = pd.concat(dataframes, ignore_index=True)
    df_final.dropna(how="all", inplace=True)
    
    ruta_script = os.path.join(os.path.expanduser("~"), "Documents", "Documentacion", "Reportes_Abblo")
    output = os.path.join(ruta_script, "reporte_final.csv")
    
    df_final.to_csv(output, index=False, encoding="utf-8-sig")
    
    print("\n" + "═"*40)
    print(f"💾 Reporte generado en: {output}")
    print(f"👥 Estudiantes totales procesados: {len(df_final)}")
    
    opcion = input("\n📧 ¿Deseas enviar el reporte ahora? (s/n): ").strip().lower()
    if opcion in ['s', 'si', 'y', 'yes']:
        enviar_reporte(output, len(df_final))
else:
    print("\n❌ Error: No se pudo procesar ningún dato.")

input("\nPresiona Enter para finalizar...")