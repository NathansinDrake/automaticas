import csv
import os
import sys
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.db import Database
from sql.queries import get_id_user, get_historico


def obtener_historico_masivo(cedulas: list[str], fecha: str):
    resultado_por_cedula = {}
    sin_id_en_profile = []
    sin_historico = []

    db = Database()
    try:
        for cedula in cedulas:
            id_user = db.get_id_user(cedula)
            if not id_user:
                sin_id_en_profile.append(cedula)
                continue

            rows = db.fetchall(get_historico(), (id_user, fecha))
            if rows:
                resultado_por_cedula[cedula] = {"id_user": id_user, "rows": rows}
            else:
                sin_historico.append((cedula, id_user))
    finally:
        db.close()

    return resultado_por_cedula, sin_historico, sin_id_en_profile


def exportar_reporte_historico_masivo(dir_salida: str, resultado_por_cedula: dict, sin_historico: list, sin_id_en_profile: list, timestamp: str = None):
    if timestamp is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    os.makedirs(dir_salida, exist_ok=True)
    ruta_csv = os.path.join(dir_salida, "historico_masivo.csv")

    with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Cedula", "ID_User", "Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"])

        sin_historico_set = {x[0] for x in sin_historico}
        sin_historico_map = dict(sin_historico)

        for cedula in resultado_por_cedula:
            data = resultado_por_cedula[cedula]
            for r in data["rows"]:
                writer.writerow([cedula, data["id_user"]] + list(r))

        for cedula, id_user in sin_historico:
            if cedula not in resultado_por_cedula:
                writer.writerow([cedula, id_user, "SIN HISTORICO", "", "", "", "", ""])

        for cedula in sin_id_en_profile:
            if cedula not in resultado_por_cedula and cedula not in sin_historico_set:
                writer.writerow([cedula, "NO EXISTE", "", "", "", "", "", ""])

    return ruta_csv
