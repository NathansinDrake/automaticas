from core.shared import leer_csv_seguro, COLUMNAS_EXCLUIDAS


def limpiar_columnas_csv(archivos: list[str]):
    resultados = []

    for ruta in archivos:
        df = leer_csv_seguro(ruta)
        if df is not None:
            df.columns = df.columns.astype(str).str.strip().str.lower()
            df_limpio = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
            df_limpio.to_csv(ruta, index=False, encoding="utf-8")
            resultados.append(ruta)

    return resultados
