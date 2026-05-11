import os
import sys
import pandas as pd
from utilidades import seleccionar_una_carpeta, leer_csv_seguro

print("--- BUSCADOR MASIVO (REPORTES Y DOCUMENTACIÓN) ---")
archivos_csv = seleccionar_una_carpeta()

if not archivos_csv:
    print("❌ No hay archivos para buscar.")
    sys.exit()

ruta_reportes = os.path.join(os.path.expanduser("~"), "Documents", "Documentacion", "Reportes_Abblo")

if not os.path.exists(ruta_reportes):
    os.makedirs(ruta_reportes)

entrada = input("\n🔍 Ingresa los IDs o nombres a buscar (separados por coma): ").strip()
terminos = [t.strip().lower() for t in entrada.split(",") if t.strip()]

if not terminos:
    print("❌ No ingresaste términos válidos.")
    sys.exit()

niveles_por_termino = {t: [] for t in terminos} 

print(f"⏳ Buscando en {len(archivos_csv)} archivos...\n")

for ruta in archivos_csv:
    df = leer_csv_seguro(ruta)
    if df is not None:
        columnas_lower = [str(c).lower().strip() for c in df.columns]
        col_nivel_idx = None
        for i, nombre in enumerate(columnas_lower):
            if 'level' in nombre or 'nivel' in nombre:
                col_nivel_idx = i
                break

        df_str = df.astype(str).apply(lambda x: x.str.lower())
        
        for t in terminos:
            mask = df_str.apply(lambda row: row.str.contains(t, na=False).any(), axis=1)
            coincidencias = df[mask]
            
            if not coincidencias.empty:
                for _, fila in coincidencias.iterrows():
                    valor_nivel = "N/A"
                    if col_nivel_idx is not None:
                        valor_nivel = str(fila.iloc[col_nivel_idx]).strip()
                    
                    if valor_nivel not in niveles_por_termino[t]:
                        niveles_por_termino[t].append(valor_nivel)
                
                print(f"✅: {t} en {os.path.basename(ruta)}")

resumen_final = []
for t in terminos:
    encontrado = len(niveles_por_termino[t]) > 0
    resumen_final.append({
        'IDENTIFICACION': t,
        'ESTADO': "Aparece en plantilla de cargue" if encontrado else "No aparece en plantilla de cargue",
        'NIVEL INGLES': ", ".join(niveles_por_termino[t]) if encontrado else ""
    })

df_excel = pd.DataFrame(resumen_final)
nombre_excel = "estudiantes_en_plantilla_de_cargue_ingles_nivel.xlsx"
ruta_final = os.path.join(ruta_reportes, nombre_excel)

try:
    df_excel.to_excel(ruta_final, index=False)
    print("\n")
    print(f"💾 REPORTE GUARDADO EN: {ruta_final}")
    print(f"\n")

except Exception as e:
    print(f"\n❌ Error al guardar el reporte: {e}")

print(f"{'IDENTIFICACION':<25} | {'ESTADO':<45} | {'NIVEL'}")
print("-" * 70)
for r in resumen_final:
    print(f"{r['IDENTIFICACION']:<25} | {r['ESTADO']:<15} | {r['NIVEL INGLES']}")

input("\nPresiona Enter para salir...")