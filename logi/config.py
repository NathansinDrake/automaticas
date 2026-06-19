import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))


# ─── DB ─────────────────────────────────────────────────────────
DB_CONFIG: dict = {
    "host": os.getenv("DB_HOST", ""),
    "database": os.getenv("DB_NAME", ""),
    "user": os.getenv("DB_USER", ""),
    "password": os.getenv("DB_PASS", ""),
    "port": os.getenv("DB_PORT", ""),
}


# ─── Endpoints públicos ─────────────────────────────────────────
URL_ACADEMICO: str = "http://190.60.75.134/searches/abblo_academico_financiero.json"
URL_DOCENTES: str = "http://190.60.75.134/searches/ingles_docente_grupo.json"


# ─── Document paths ─────────────────────────────────────────────
DIR_DOCS: str = os.path.join(os.path.expanduser("~"), "Documents", "Documentacion")
DIR_GRUPOS_FIN: str = os.path.join(DIR_DOCS, "Grupos Fin")
DIR_HISTORICO: str = os.path.join(DIR_DOCS, "Historico Estudiantes")
DIR_HISTORICO_MASIVO: str = os.path.join(DIR_DOCS, "Historico Masivo")
DIR_LOG: str = os.path.join(DIR_DOCS, "logs")
