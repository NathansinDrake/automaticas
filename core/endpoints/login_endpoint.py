import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "logi"))
from infra.api_client import ApiClient


def login_admin(client: ApiClient, email: str, password: str):
    payload = {"email": email, "password": password}
    return client.post_json(payload, extra_headers={"Content-Type": "application/json"})
