import os
import pandas as pd
from datetime import datetime
from core.shared import leer_csv_seguro


def contar_csv(ruta: str) -> dict:
    df = leer_csv_seguro(ruta)
    if df is not None:
        return {
            "Archivo": os.path.basename(ruta),
            "Cantidad": len(df),
            "Ruta": ruta,
        }
    return None


def exportar_conteo_excel(resultados: list[dict], total: int, output_dir: str) -> str:
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"conteo_alumnos_{timestamp}.xlsx"
    ruta_final = os.path.join(output_dir, filename)

    df_reporte = pd.DataFrame(resultados)
    total_row = pd.DataFrame([{"Archivo": "TOTAL GENERAL", "Cantidad": total, "Ruta": ""}])
    df_reporte = pd.concat([df_reporte, total_row], ignore_index=True)

    df_reporte.to_excel(ruta_final, index=False)
    return ruta_final
