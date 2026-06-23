import psycopg2
from typing import Optional
from infra.config import DB_CONFIG

class Database:
    """Helper for PostgreSQL connections and queries."""

    def __init__(self):
        self.conn = None
        self.cur = None

    def connect(self) -> None:
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.cur = self.conn.cursor()

    def execute(self, query: str, params: tuple = ()):
        if not self.cur:
            self.connect()
            assert self.cur is not None
        self.cur.execute(query, params)
        return self.cur

    def fetchone(self, query: str, params: tuple = ()):
        cur = self.execute(query, params)
        return cur.fetchone()

    def fetchall(self, query: str, params: tuple = ()):
        cur = self.execute(query, params)
        return cur.fetchall()

    def close(self) -> None:
        try:
            if self.cur:
                self.cur.close()
        except Exception:
            pass
        try:
            if self.conn:
                self.conn.close()
        except Exception:
            pass

    def get_id_user(self, cedula: str) -> Optional[str]:
        row = self.fetchone(
            "SELECT id_user FROM profile WHERE identification_number = %s;",
            (cedula,)
        )
        return str(row[0]) if row else None
