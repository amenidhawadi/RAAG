"""Bonus : agent analyste (statistiques fiables et graphique)."""
import statistics
import uuid

from langchain.agents import create_agent
from langchain_core.tools import tool

from src.config import OUTPUTS, get_llm, text_of, usage
from src.tools import get_schema, query_database


@tool(response_format="content_and_artifact")
def compute_stats(values: list[float], labels: list[str] | None = None, title: str = "Analyse"):
    """Calcule les statistiques d'une liste de valeurs. Avec labels, trace un graphique."""
    if not values:
        return "ERREUR: liste vide.", []
    result = {"n": len(values), "moyenne": round(statistics.fmean(values), 2),
              "mediane": round(statistics.median(values), 2),
              "ecart_type": round(statistics.pstdev(values), 2),
              "min": min(values), "max": max(values),
              "taux_sup_10_pct": round(100 * sum(v >= 10 for v in values) / len(values), 1)}
    files = []
    if labels and len(labels) == len(values):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        OUTPUTS.mkdir(exist_ok=True)
        path = OUTPUTS / f"chart_{uuid.uuid4().hex[:8]}.png"
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(labels, values, color="#1f6f78")
        ax.set_title(title)
        ax.tick_params(axis="x", rotation=45)
        fig.tight_layout()
        fig.savefig(path)
        plt.close(fig)
        files.append(str(path))
    return str(result), files


def make_analyst():
    sub = create_agent(model=get_llm(), tools=[query_database, compute_stats], system_prompt=(
        "Tu es un analyste de données. Récupère les données en SQL, puis utilise "
        "compute_stats. Ne calcule jamais toi-même. Schéma :\n" + get_schema()))

    @tool("agent_analyste", response_format="content_and_artifact")
    def agent_analyste(task: str):
        """Statistiques (moyenne, médiane, écart-type, taux de réussite) et graphiques."""
        msgs = sub.invoke({"messages": [{"role": "user", "content": task}]},
                          {"recursion_limit": 12})["messages"]
        return text_of(msgs[-1]), {
            "calls": [usage(m) for m in msgs if m.type == "ai"],
            "sources": [s for m in msgs if m.type == "tool" for s in (m.artifact or [])]}

    return agent_analyste
