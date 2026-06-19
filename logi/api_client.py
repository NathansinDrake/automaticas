import requests
import time
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))


class ApiClient:
    def __init__(self, token_var=None, endpoint_var=None):
        token = os.getenv(token_var) if token_var else None
        self.token = token.strip() if token else ""
        self.endpoint = os.getenv(endpoint_var, "").strip() if endpoint_var else None
        self.delay = 0.0

    def set_delay(self, seconds):
        self.delay = seconds

    def _headers(self, extra=None):
        h = {"Authorization": f"Bearer {self.token}"}
        if extra:
            h.update(extra)
        return h

    def get(self, endpoint=None, params=None):
        return requests.get(
            endpoint or self.endpoint or "",
            params=params,
            headers=self._headers(),
            timeout=15
        )

    def post_json(self, payload, endpoint=None, extra_headers=None):
        h = self._headers({"Content-Type": "application/json"})
        if extra_headers:
            h.update(extra_headers)
        return requests.post(
            endpoint or self.endpoint or "",
            json=payload,
            headers=h,
            timeout=15
        )

    def post_file(self, filepath, endpoint=None, field_name="file", timeout=60):
        with open(filepath, 'rb') as f:
            files = {field_name: f}
            return requests.request(
                method="POST",
                url=endpoint or self.endpoint or "",
                headers=self._headers(),
                files=files,
                timeout=timeout
            )

    def wait(self):
        if self.delay > 0:
            time.sleep(self.delay)

    @staticmethod
    def parse_response(response):
        try:
            return response.json()
        except Exception:
            return response.text

    @staticmethod
    def is_ok(status):
        return status in (200, 201)

    def validar(self):
        if not self.endpoint:
            return "URL del endpoint vacia en .env"
        if not self.token:
            return "Token vacio en .env"
        return None


# ─── Public endpoint helpers (sin token) ────────────────────────

def get_json(url: str, params: dict | None = None, timeout: int = 20) -> list | None:
    """GET request → parse JSON → ensure list. Returns None on error."""
    try:
        resp = requests.get(url, params=params, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
        return data if isinstance(data, list) else [data]
    except Exception:
        return None
