import csv
import os
import sys
from datetime import datetime
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.db import Database


QUERY_BASE = """
    SELECT p.identification_number, ct.id_user,
           ct.id_level_course, ct.ext_group_id, ct.is_active
    FROM profile p
    INNER JOIN course_token ct ON p.id_user = ct.id_user
    WHERE p.identification_number = %s AND ct.period = %s;
"""


def rastrear_ids_en_bd(ids: list[str], periodo: str):
    encontrados = []
    no_encontrados = []

    db = Database()
    try:
        for uid in ids:
            row = db.fetchone(QUERY_BASE, (uid, periodo))
            if row:
                encontrados.append(row)
            else:
                no_encontrados.append(uid)
    finally:
        db.close()

    return encontrados, no_encontrados


def exportar_reporte_rastreo(periodo: str, ids: list, encontrados: list, no_encontrados: list, dir_base: str):
    os.makedirs(dir_base, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nombre_base = f"rastreo_masivo_{timestamp}"
    ruta_txt = os.path.join(dir_base, f"{nombre_base}.txt")
    ruta_csv = os.path.join(dir_base, f"{nombre_base}.csv")

    ids_set_encontrados = {r[0] for r in encontrados}

    with open(ruta_txt, "w", encoding="utf-8") as f:
        f.write(f"RASTREO MASIVO BD - Periodo: {periodo}\n")
        f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Total IDs: {len(ids)}\n")
        f.write(f"Encontrados: {len(encontrados)}\n")
        f.write(f"No encontrados: {len(no_encontrados)}\n")
        f.write("=" * 70 + "\n\n")
        if encontrados:
            f.write("--- ENCONTRADOS ---\n")
            for r in encontrados:
                f.write(f"-> {r[0]} | User: {r[1]} | Nivel: {r[2]} | Grupo: {r[3]} | Active: {r[4]}\n")
            f.write("\n")
        if no_encontrados:
            f.write("--- NO ENCONTRADOS ---\n")
            for uid in no_encontrados:
                f.write(f"  {uid}\n")
            f.write("\n")
        f.write("=" * 70 + "\n")
        f.write("FIN DEL REPORTE\n")

    with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Identificacion", "Estado", "ID User", "Nivel", "Grupo", "Activo"])
        for uid in ids:
            if uid in ids_set_encontrados:
                row = next(r for r in encontrados if r[0] == uid)
                writer.writerow([uid, "ENCONTRADO", row[1], row[2], row[3], row[4]])
            else:
                writer.writerow([uid, "NO ENCONTRADO", "", "", "", ""])

    return ruta_txt, ruta_csv
