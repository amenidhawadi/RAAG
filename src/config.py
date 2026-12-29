import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DOCS_DIR = ROOT / "data" / "docs"
CHROMA_DIR = ROOT / "chroma_db"
DB_PATH = ROOT / "db" / "univ.db"
OUTPUTS = ROOT / "outputs"
TOP_K = 4
MAX_ITER = 6
MAX_REFLECT = 1


@lru_cache
def get_llm():
    from langchain.chat_models import init_chat_model
    name = os.getenv("LLM_MODEL", "groq:llama-3.3-70b-versatile")
    return init_chat_model(name, temperature=0)


def text_of(message) -> str:
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)


def usage(message):
    """(tokens en entrée, tokens en sortie) d'une réponse du LLM."""
    u = getattr(message, "usage_metadata", None) or {}
    return (u.get("input_tokens", 0), u.get("output_tokens", 0))
