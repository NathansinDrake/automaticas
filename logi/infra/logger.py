import os
from datetime import datetime
from typing import Optional
from infra.config import DIR_LOG

class Logger:
    """Simple execution logger to file."""

    def __init__(self, module_name: str = "app"):
        self.module = module_name
        os.makedirs(DIR_LOG, exist_ok=True)
        self.path: str = os.path.join(DIR_LOG, f"{module_name}_{datetime.now():%Y%m%d}.log")

    def write(self, msg: str) -> None:
        try:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(f"[{datetime.now():%H:%M:%S}] {msg}\n")
        except Exception:
            pass
