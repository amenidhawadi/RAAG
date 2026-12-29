"""Tests sans clé API : SQL, guardrails et flux du graphe (faux LLM).

python -m tests.test_offline
"""
from langchain_core.messages import AIMessage

from src.graph import ask, build_graph
from src.tools import query_database, run_sql


class FakeLLM:
    def __init__(self, replies):
        self.replies = iter(replies)

    def bind_tools(self, tools):
        return self

    def invoke(self, messages):
        return next(self.replies)


def call(sql, n):
    return AIMessage("", tool_calls=[{"name": "query_database", "args": {"sql": sql}, "id": n}])


def main():
    assert "4" in run_sql("SELECT COUNT(*) AS n FROM cours")[0]
    for bad in ["DELETE FROM cours", "WITH x AS (SELECT 1) DELETE FROM cours",
                "SELECT 1; DROP TABLE cours", "PRAGMA table_info(cours)"]:
        assert run_sql(bad)[0].startswith("ERREUR"), bad
    assert run_sql("SELECT * FROM cours WHERE id=99")[0] == "AUCUN_RESULTAT"

    llm = FakeLLM([call("SELECT titre FROM cours", "1"), AIMessage("Quatre cours."),
                   AIMessage("Vous avez demandé les cours.")])
    graph = build_graph([query_database], llm=llm, reflection=False)
    out = ask(graph, "Liste les cours", "t1")
    assert out["messages"][-1].content == "Quatre cours."
    assert len(out["calls"]) == 2 and out["trace"][1]["sources"]
    out = ask(graph, "Qu'ai-je demandé ?", "t1")          # mémoire et remise à zéro
    assert len(out["calls"]) == 1 and out["trace"] == []

    out = ask(build_graph([query_database], llm=FakeLLM([])), "DROP TABLE cours", "t2")
    assert out["blocked"]

    loop = FakeLLM([call("SELECT 1", str(i)) for i in range(10)])
    out = ask(build_graph([query_database], llm=loop, reflection=False), "boucle", "t3")
    assert "Limite" in out["messages"][-1].content
    print("Tous les tests sont passés.")


if __name__ == "__main__":
    main()
