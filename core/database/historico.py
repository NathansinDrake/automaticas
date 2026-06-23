import csv
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.db import Database
from sql.queries import get_id_user, get_historico
from infra.config import DIR_HISTORICO


def obtener_historico(cedula: str, fecha: str):
    db = Database()
    try:
        id_user = db.get_id_user(cedula)
        if not id_user:
            return None, f"La cedula {cedula} no existe en profile."

        rows = db.fetchall(get_historico(), (id_user, fecha))
        return id_user, rows
    except Exception as e:
        return None, f"ERROR DE BD: {str(e)}"
    finally:
        db.close()


def exportar_historico(cedula: str, id_user: str, rows: list, headers: list = None):
    if headers is None:
        headers = ["Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"]

    os.makedirs(DIR_HISTORICO, exist_ok=True)
    dir_salida = os.path.join(DIR_HISTORICO, f"historial_{cedula}")
    os.makedirs(dir_salida, exist_ok=True)

    linea_sep = "-" * 80
    txt_rows = [
        linea_sep,
        f"HISTORICO ACADEMICO - Cedula: {cedula} | id_user: {id_user}",
        linea_sep,
        "",
    ]
    txt_rows.append(f"{'ACTIVIDAD':<54} | {'%':<6} | {'INTENTOS':<5} | {'CREADO':<20} | {'ACTUALIZADO':<20} | {'UNIDAD':<25} | {'NIVEL'}")
    txt_rows.append(linea_sep)
    for r in rows:
        txt_rows.append(f"{str(r[0] or ''):<54} | {r[1] or 0:<6} | {r[2] or 0:<5} | {str(r[3] or ''):<20} | {str(r[4] or ''):<20} | {str(r[5] or ''):<25} | {r[6] or ''}")
    txt_rows.append(linea_sep)
    txt_rows.append(f"TOTAL: {len(rows)} registro(s).")

    ruta_txt = os.path.join(dir_salida, f"{cedula}.txt")
    with open(ruta_txt, "w", encoding="utf-8") as f:
        f.write("\n".join(txt_rows))

    ruta_csv = os.path.join(dir_salida, f"{cedula}.csv")
    with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)

    return ruta_txt, ruta_csv, dir_salida
