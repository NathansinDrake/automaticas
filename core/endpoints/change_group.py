import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import ApiClient


def cambiar_grupo(client: ApiClient, uid: str, periodo: str, id_level_course: int):
    params = {
        "identification_number": uid,
        "period": periodo,
        "id_level_course": id_level_course,
    }
    return client.get(params=params)
