"""Bonus MCP : expose l'outil SQL en lecture seule."""
from mcp.server.fastmcp import FastMCP

from src.tools import run_sql

mcp = FastMCP("universite-sql")


@mcp.tool()
def sql_readonly(sql: str) -> str:
    """Exécute une requête SELECT sur la base universitaire."""
    return run_sql(sql)[0]


if __name__ == "__main__":
    mcp.run()
