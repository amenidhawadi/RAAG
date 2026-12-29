"""Choix de la configuration utilisée par l'interface et l'évaluation."""
import os

from src.analyst import make_analyst
from src.graph import build_graph
from src.tools import query_database, search_documents, search_web


def build_single_agent():
    sql = query_database
    if os.getenv("USE_MCP") == "1":
        from src.mcp_client import query_database as sql
    return build_graph([search_documents, sql, search_web, make_analyst()])
