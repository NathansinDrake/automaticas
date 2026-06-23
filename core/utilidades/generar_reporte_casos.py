import csv
import os
from datetime import datetime


def leer_casos_csv(ruta_csv: str):
    with open(ruta_csv, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        return list(reader)


def filtrar_casos(filas: list[dict], solo_completos: bool = False):
    resultados = []

    for row in filas:
        cedula = row.get("Cedula", "").strip()
        actual_nivel = row.get("Actual_Nivel", "").strip()
        actual_grupo = row.get("Actual_Grupo", "").strip()
        actual_docente = row.get("Actual_Docente", "").strip()
        correcto_nivel = row.get("Correcto_Nivel", "").strip()
        correcto_grupo = row.get("Correcto_Grupo", "").strip()
        correcto_docente = row.get("Correcto_Docente", "").strip()
        docente_id = row.get("Docente_ID", "").strip()

        if solo_completos and not (cedula and actual_nivel and correcto_nivel):
            continue

        resultados.append({
            "cedula": cedula,
            "actual_nivel": actual_nivel,
            "actual_grupo": actual_grupo,
            "actual_docente": actual_docente,
            "correcto_nivel": correcto_nivel,
            "correcto_grupo": correcto_grupo,
            "correcto_docente": correcto_docente,
            "docente_id": docente_id,
        })

    return resultados


def formatear_bloques(casos: list[dict]) -> list[str]:
    bloques = []
    for c in casos:
        bloque = []
        bloque.append(f"Usuario: {c['cedula']}")
        bloque.append(f"Actualmente: {c['actual_nivel']} -- {c['actual_grupo']} -- {c['actual_docente']}")
        bloque.append(f"Deberia estar: {c['correcto_nivel']} -- {c['correcto_grupo']} -- {c['correcto_docente']}")
        if c["docente_id"]:
            bloque.append(f"Docente ID: {c['docente_id']}")
        bloques.append("\n".join(bloque))
    return bloques


def exportar_bloques_txt(bloques: list[str], dir_salida: str) -> str:
    os.makedirs(dir_salida, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta_txt = os.path.join(dir_salida, f"reporte_casos_{timestamp}.txt")
    with open(ruta_txt, "w", encoding="utf-8") as f:
        f.write("\n\n".join(bloques))
    return ruta_txt
