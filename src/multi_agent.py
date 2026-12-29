"""Architecture 2 : un orchestrateur et des agents spécialisés."""
from langchain.agents import create_agent
from langchain_core.tools import tool

from src.analyst import make_analyst
from src.config import get_llm, text_of, usage
from src.graph import build_graph
from src.tools import get_schema, query_database, search_documents, search_web


def specialist(name, tools, prompt, description):
    sub = create_agent(model=get_llm(), tools=tools, system_prompt=prompt)

    @tool(name, description=description, response_format="content_and_artifact")
    def delegate(task: str):
        msgs = sub.invoke({"messages": [{"role": "user", "content": task}]},
                          {"recursion_limit": 10})["messages"]
        return text_of(msgs[-1]), {
            "calls": [usage(m) for m in msgs if m.type == "ai"],
            "sources": [s for m in msgs if m.type == "tool" for s in (m.artifact or [])]}

    return delegate


def build_multi_agent():
    agents = [
        specialist("agent_documents", [search_documents],
                   "Réponds uniquement avec les documents et cite-les.",
                   "Règlement des examens et guide des cours."),
        specialist("agent_sql", [query_database],
                   "Expert SQLite en lecture seule. Schéma :\n" + get_schema(),
                   "Données sur les enseignants, cours, inscriptions et notes."),
        specialist("agent_web", [search_web],
                   "Cherche sur le Web et cite les URL.",
                   "Informations externes et actualisées."),
        make_analyst(),
    ]
    # le graphe joue le rôle d'orchestrateur : mêmes guardrails, reflection et mémoire
    return build_graph(agents)
