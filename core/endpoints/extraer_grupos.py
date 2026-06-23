import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
import csv
import os as _os
from infra.api_client import get_json
from infra.config import URL_ACADEMICO, URL_DOCENTES, DIR_GRUPOS_FIN


def consultar_grupo_estudiante(periodo: str, cedula: str):
    data_academico = get_json(URL_ACADEMICO, {"periodos": periodo, "id": cedula})
    if not data_academico:
        return {"error": "No se encontraron datos academicos"}

    alumno = data_academico[0]
    id_grupo = str(alumno.get("id_grupo") or "")
    resultado = {
        "cedula": cedula,
        "nombre": alumno.get("nombre_cliente", ""),
        "materia": alumno.get("nom_materia", ""),
        "id_grupo": id_grupo,
        "num_grupo": alumno.get("num_grupo", ""),
    }

    data_docentes = get_json(URL_DOCENTES, {"periodos": periodo})
    if data_docentes and id_grupo:
        for d in data_docentes:
            if str(d.get("id_grupo") or "") == id_grupo:
                resultado["docente"] = d
                break

    return resultado


def consultar_docentes(periodo: str):
    return get_json(URL_DOCENTES, {"periodos": periodo}, timeout=30)


def filtrar_por_fecha(data: list, fecha: str):
    matching = []
    for d in data:
        fec_fin = d.get("fec_fin", "")
        if isinstance(fec_fin, str) and fec_fin.startswith(fecha):
            matching.append(d)
    return matching


def exportar_grupos_csv(grupos: list, fecha: str, dir_salida: str = None):
    if dir_salida is None:
        dir_salida = DIR_GRUPOS_FIN
    _os.makedirs(dir_salida, exist_ok=True)
    csv_path = _os.path.join(dir_salida, f"grupos_fin_{fecha}.csv")

    rows = []
    for g in grupos:
        fec_fin = g.get("fec_fin") or ""
        fec_fin_clean = fec_fin.split("T")[0] if "T" in str(fec_fin) else fec_fin
        rows.append({
            "id_grupo": g.get("id_grupo") or "",
            "num_grupo": g.get("num_grupo") or "",
            "materia": g.get("nom_materia") or "",
            "docente_nombre": g.get("nom_docente") or "",
            "docente_id": g.get("doc_docente") or "",
            "fecha_fin": fec_fin_clean,
        })

    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["id_grupo", "num_grupo", "materia", "docente_nombre", "docente_id", "fecha_fin"])
        writer.writeheader()
        writer.writerows(rows)

    return csv_path
