"""Configuración local y nombres del catálogo docente."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env", override=False)

MONGODB_URI = os.getenv("MONGODB_URI", "").strip()
MONGODB_DB = os.getenv("MONGODB_DB", "estudia_e7").strip()
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "reservas_e7").strip()

SPACES = {
    "sala-a": {"id": "sala-a", "name": "Sala A", "capacity": 12},
    "sala-b": {"id": "sala-b", "name": "Sala B", "capacity": 8},
}
