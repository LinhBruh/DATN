import os
from pathlib import Path

APP_DIR = Path(__file__).parent

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen2.5:3b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "bge-m3")
PG_DSN = os.getenv("PG_DSN", "postgresql://airq:airq_dev_pw@localhost:5432/airq")
CUBE_API_URL = os.getenv("CUBE_API_URL", "http://localhost:4000/cubejs-api/v1")
CUBEJS_API_SECRET = os.getenv("CUBEJS_API_SECRET", "change-me-dev-secret")
AWS_REGION = os.getenv("AWS_REGION", "ap-southeast-1")
DDB_LATEST_TABLE = os.getenv("DDB_LATEST_TABLE", "airq-dev-aq-latest")
LOCATIONS_FILE = Path(os.getenv("LOCATIONS_FILE", APP_DIR.parents[1] / "config" / "locations.json"))
