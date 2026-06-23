import os
from core.shared import leer_csv_seguro


def buscar_termino_en_csv(archivos_csv: list[str], termino: str):
    termino = termino.strip().lower()
    resultados = []

    for ruta in archivos_csv:
        df = leer_csv_seguro(ruta)
        if df is not None:
            mask = df.apply(
                lambda row: row.astype(str).str.contains(termino, case=False).any(),
                axis=1
            )
            coincidencias = df[mask]
            if not coincidencias.empty:
                resultados.append((ruta, coincidencias))

    return resultados
