import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import ApiClient


def asignar_actividad(client: ApiClient, uid: str, id_group: int, start_date: str, final_date: str):
    payload = {
        "id_group": id_group,
        "id_activity": int(uid),
        "start_date": start_date,
        "final_date": final_date,
    }
    return client.post_json(payload)
