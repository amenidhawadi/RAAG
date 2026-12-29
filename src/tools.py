"""Les trois outils : documents, SQL (lecture seule) et Web."""
import os
import sqlite3
import time

from langchain_core.tools import tool

from src.config import DB_PATH, TOP_K
from src.ingest import get_store


@tool(response_format="content_and_artifact")
def search_documents(query: str):
    """Cherche dans les documents internes (règlement des examens, guide des cours)."""
    try:
        docs = get_store().similarity_search(query, k=TOP_K)
    except Exception as e:
        return f"ERREUR DOCUMENTS: {e}", []
    if not docs:
        return "AUCUN_RESULTAT", []
    labels = [f"{d.metadata.get('source')} p.{d.metadata.get('page', 1)}" for d in docs]
    text = "\n\n".join(f"[{s}]\n{d.page_content}" for s, d in zip(labels, docs))
    return text, sorted(set(labels))


def _connect():
    return sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)


def _authorize(action, *args):
    allowed = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
    return sqlite3.SQLITE_OK if action in allowed else sqlite3.SQLITE_DENY


def get_schema() -> str:
    con = _connect()
    try:
        rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    finally:
        con.close()
    return "\n".join(r[0] for r in rows)


def run_sql(sql: str):
    if not sql.lstrip().lower().startswith(("select", "with")):
        return "ERREUR: seules les requêtes de lecture sont autorisées.", []
    try:
        con = _connect()                        # 1. base ouverte en lecture seule
    except sqlite3.Error as e:
        return f"ERREUR SQL: {e}. Lancez python db/init_db.py", []
    con.set_authorizer(_authorize)              # 2. liste blanche d'opérations
    start = time.time()                         # 3. durée limitée à 3 secondes
    con.set_progress_handler(lambda: time.time() - start > 3, 1000)
    try:
        cur = con.execute(sql)                  # une seule instruction acceptée
        cols = [c[0] for c in cur.description]
        rows = cur.fetchmany(100)
    except (sqlite3.Error, sqlite3.Warning) as e:
        return f"ERREUR SQL: {e}. Corrige la requête.", []
    finally:
        con.close()
    if not rows:
        return "AUCUN_RESULTAT", []
    return str([dict(zip(cols, r)) for r in rows]), [f"SQL: {sql}"]


@tool(response_format="content_and_artifact")
def query_database(sql: str):
    """Exécute UNE requête SELECT SQLite sur les tables enseignants, cours, inscriptions."""
    return run_sql(sql)


@tool(response_format="content_and_artifact")
def search_web(query: str):
    """Cherche sur le Web des informations externes ou récentes."""
    if not os.getenv("TAVILY_API_KEY"):
        return "ERREUR WEB: clé TAVILY_API_KEY absente.", []
    try:
        from langchain_tavily import TavilySearch
        results = TavilySearch(max_results=4).invoke({"query": query}).get("results", [])
    except Exception as e:
        return f"ERREUR WEB: {e}", []
    if not results:
        return "AUCUN_RESULTAT", []
    text = "\n\n".join(f"[{r['url']}]\n{r['content'][:800]}" for r in results)
    return text, [r["url"] for r in results]


TOOLS = [search_documents, query_database, search_web]
