import os
from core.shared import leer_csv_seguro, extraer_nivel_columna


def buscar_multiples_terminos(archivos_csv: list[str], terminos: list[str]):
    niveles_por_termino = {t: [] for t in terminos}

    for ruta in archivos_csv:
        df = leer_csv_seguro(ruta)
        if df is not None:
            col_nivel_idx = extraer_nivel_columna(df)
            df_str = df.astype(str).apply(lambda x: x.str.lower())

            for t in terminos:
                mask = df_str.apply(
                    lambda row: row.str.contains(t, na=False).any(), axis=1
                )
                coincidencias = df[mask]

                if not coincidencias.empty:
                    for _, fila in coincidencias.iterrows():
                        valor_nivel = "N/A"
                        if col_nivel_idx is not None:
                            valor_nivel = str(fila.iloc[col_nivel_idx]).strip()
                        if valor_nivel not in niveles_por_termino[t]:
                            niveles_por_termino[t].append(valor_nivel)

    return niveles_por_termino


def generar_resumen(niveles_por_termino: dict) -> list[dict]:
    resumen = []
    for t, niveles in niveles_por_termino.items():
        encontrado = len(niveles) > 0
        resumen.append({
            "IDENTIFICACION": t,
            "ESTADO": "Aparece en plantilla de cargue" if encontrado else "No aparece en plantilla de cargue",
            "NIVEL INGLES": ", ".join(niveles) if encontrado else "",
        })
    return resumen
