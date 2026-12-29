"""Outil SQL de l'agent qui passe par le serveur MCP (USE_MCP=1)."""
import asyncio
import sys

from langchain_core.tools import tool
from langchain_mcp_adapters.client import MultiServerMCPClient

from src.config import ROOT


async def _call(sql: str) -> str:
    client = MultiServerMCPClient({"sql": {
        "transport": "stdio", "command": sys.executable,
        "args": ["-m", "src.mcp_server"], "cwd": str(ROOT)}})
    tools = {t.name: t for t in await client.get_tools()}
    result = await tools["sql_readonly"].ainvoke({"sql": sql})
    if isinstance(result, list):
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in result)
    return str(result)


@tool(response_format="content_and_artifact")
def query_database(sql: str):
    """Exécute UNE requête SELECT SQLite (via MCP) sur enseignants, cours, inscriptions."""
    text = asyncio.run(_call(sql))
    ok = not text.startswith(("ERREUR", "AUCUN"))
    return text, [f"SQL via MCP: {sql}"] if ok else []
