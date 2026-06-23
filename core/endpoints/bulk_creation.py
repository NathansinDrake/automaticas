import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import ApiClient


def cargar_csv_masivo(client: ApiClient, ruta_csv: str):
    return client.post_file(ruta_csv)
