"""Small shared configuration; paths work from any working directory."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
PDF_DIR = ROOT / "data" / "pdfs"
DB_DIR = ROOT / "data" / "chroma"
COLLECTION = "company_policy_qa_v1"
EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-6-luna")
# Luna accepts temperature only with reasoning disabled.
CHAT_OPTIONS = {"model": CHAT_MODEL, "temperature": 0}
if CHAT_MODEL == "gpt-6-luna":
    CHAT_OPTIONS["reasoning_effort"] = "none"
MAX_DISTANCE = float(os.getenv("MAX_DISTANCE", "0.65"))


def api_key(name):
    key = os.getenv(name, "").strip()
    if not key:
        raise ValueError(f"Set {name} in the project's .env file first.")
    return key
