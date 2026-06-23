import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import get_json
from infra.db import Database
from infra.config import URL_ACADEMICO, URL_DOCENTES


def consultar_docente(cedula: str, periodo: str):
    data_academico = get_json(URL_ACADEMICO, {"periodos": periodo, "id": cedula})
    if not data_academico:
        return {"error": "No se encontraron datos academicos"}

    alumno = data_academico[0]
    id_grupo_real = alumno.get("id_grupo")
    grupo_real = str(alumno.get("num_grupo", ""))
    materia = alumno.get("nom_materia", "")
    nombre = alumno.get("nombre_cliente", "")

    data_docentes = get_json(URL_DOCENTES, {"periodos": periodo})

    docente_real = None
    if data_docentes:
        for d in data_docentes:
            if d.get("id_grupo") == id_grupo_real:
                docente_real = d
                break

    grupo_bd = None
    docente_bd = None
    db = Database()
    try:
        id_user = db.get_id_user(cedula)
        if id_user:
            row = db.fetchone(
                "SELECT ext_group_id FROM course_token WHERE id_user = %s AND period = %s AND is_active = 1 LIMIT 1;",
                (id_user, periodo)
            )
            if row:
                grupo_bd = str(row[0] or "")
            if grupo_bd and data_docentes:
                for d in data_docentes:
                    if d.get("num_grupo") == grupo_bd:
                        docente_bd = d
                        break
    except Exception:
        pass
    finally:
        db.close()

    coinciden = bool(grupo_bd and str(grupo_real) == str(grupo_bd))

    nom_doc_real = docente_real.get("nom_docente", "") if docente_real else ""
    doc_id_real = docente_real.get("doc_docente", "") if docente_real else ""
    nom_doc_bd = docente_bd.get("nom_docente", "") if docente_bd else ""
    doc_id_bd = docente_bd.get("doc_docente", "") if docente_bd else ""

    return {
        "cedula": cedula,
        "nombre": nombre,
        "materia": materia,
        "coinciden": coinciden,
        "grupo_real": grupo_real,
        "docente_real_nombre": nom_doc_real,
        "docente_real_id": doc_id_real,
        "grupo_bd": grupo_bd,
        "docente_bd_nombre": nom_doc_bd,
        "docente_bd_id": doc_id_bd,
    }
