import os
from datetime import datetime


def calcular_nombre_carpeta(base_path: str):
    fecha = datetime.now().strftime("%d-%m-%Y")
    os.makedirs(base_path, exist_ok=True)

    carpetas = [c for c in os.listdir(base_path) if c.startswith(fecha)]
    max_num = 0
    mapa = {"primero": 1, "segundo": 2, "tercero": 3,
            "cuarto": 4, "quinto": 5, "sexto": 6}
    mapa_inverso = {v: k for k, v in mapa.items()}

    for c in carpetas:
        resto = c.replace(f"{fecha}", "").strip(" -")
        if resto == "":
            num = 1
        elif resto.isdigit():
            num = int(resto)
        else:
            num = mapa.get(resto, 0)
        max_num = max(max_num, num)

    siguiente = max_num + 1
    nombre_final = f"{fecha}" if siguiente == 1 else (
        f"{fecha} - {mapa_inverso.get(siguiente, siguiente)}"
    )
    return os.path.join(base_path, nombre_final), nombre_final


def crear_carpeta_trabajo(ruta_final: str):
    os.makedirs(os.path.join(ruta_final, "logs"), exist_ok=True)
    return ruta_final
