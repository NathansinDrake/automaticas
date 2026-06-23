import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import get_json
from infra.db import Database
from infra.config import URL_ACADEMICO, URL_DOCENTES
from sql.queries import get_id_user, get_ext_group_id


def parse_ext_group_id(raw: str | None):
    if not raw:
        return None, None
    parts = str(raw).split("-")
    return parts[0] if parts else None, parts[-1] if parts else None


def consultar_estudiante(cedula: str, periodo: str) -> dict:
    data_academico = get_json(URL_ACADEMICO, {"periodos": periodo, "id": cedula})
    if not data_academico:
        return {"error": "No se encontraron datos academicos"}

    alumno = data_academico[0]
    id_grupo_real = str(alumno.get("id_grupo") or "")
    grupo_real = alumno.get("num_grupo", "")
    materia = alumno.get("nom_materia", "")
    nombre = alumno.get("nombre_cliente", "")

    data_docentes = get_json(URL_DOCENTES, {"periodos": periodo})

    docente_real = None
    if data_docentes and id_grupo_real:
        for d in data_docentes:
            if str(d.get("id_grupo") or "") == id_grupo_real:
                docente_real = d
                break

    ext_group_id = None
    id_user = None
    db = Database()
    try:
        id_user = db.get_id_user(cedula)
        if id_user:
            row = db.fetchone(get_ext_group_id(), (id_user, periodo))
            if row:
                ext_group_id = str(row[0] or "")
    except Exception:
        pass
    finally:
        db.close()

    id_grupo_bd, grupo_nombre_bd = parse_ext_group_id(ext_group_id)

    docente_bd = None
    if data_docentes and id_grupo_bd:
        for d in data_docentes:
            if str(d.get("id_grupo") or "") == id_grupo_bd:
                docente_bd = d
                break

    coinciden = bool(id_grupo_bd and id_grupo_real == id_grupo_bd)

    nom_doc_real = docente_real.get("nom_docente", "") if docente_real else ""
    doc_id_real = docente_real.get("doc_docente", "") if docente_real else ""
    nom_doc_bd = docente_bd.get("nom_docente", "") if docente_bd else ""
    doc_id_bd = docente_bd.get("doc_docente", "") if docente_bd else ""

    return {
        "cedula": cedula,
        "nombre": nombre,
        "materia": materia,
        "coinciden": coinciden,
        "id_grupo_real": id_grupo_real,
        "grupo_real": grupo_real,
        "docente_real_nombre": nom_doc_real,
        "docente_real_id": doc_id_real,
        "ext_group_id": ext_group_id,
        "id_grupo_bd": id_grupo_bd,
        "grupo_nombre_bd": grupo_nombre_bd,
        "docente_bd_nombre": nom_doc_bd,
        "docente_bd_id": doc_id_bd,
        "data_docentes_count": len(data_docentes) if data_docentes else 0,
    }
