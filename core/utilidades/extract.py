import os
import pandas as pd
from core.shared import leer_csv_seguro, normalizar_columnas, COLUMNAS_EXCLUIDAS


def procesar_csvs(lista_csv: list[str]):
    dataframes = []

    for ruta in lista_csv:
        df = leer_csv_seguro(ruta)
        if df is not None:
            df = normalizar_columnas(df)
            df = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
            dataframes.append(df)

    if not dataframes:
        return None

    df_final = pd.concat(dataframes, ignore_index=True)
    df_final.dropna(how="all", inplace=True)
    return df_final


def guardar_reporte_csv(df, output_dir: str, filename: str = "reporte_final.csv") -> str:
    os.makedirs(output_dir, exist_ok=True)
    output = os.path.join(output_dir, filename)
    df.to_csv(output, index=False, encoding="utf-8-sig")
    return output
