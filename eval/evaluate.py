"""Compare RAG classique, Agentic (documents), Agentic complet et Multi-agent.

python -m eval.evaluate --runs 1 --limit 3     (essai rapide)
python -m eval.evaluate --runs 3               (mesures finales)
"""
import argparse
import json
import time
import uuid

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pydantic import BaseModel

from src.config import ROOT, get_llm, text_of, usage
from src.factory import build_single_agent
from src.graph import ask, build_graph
from src.multi_agent import build_multi_agent
from src.tools import search_documents

OUT = ROOT / "eval" / "resultats"


class Score(BaseModel):
    exactitude: int
    pertinence: int
    hallucination: bool


def rag(question):
    context = search_documents.invoke({"query": question})
    msg = get_llm().invoke(
        f"Réponds uniquement avec ce contexte.\n{context}\nQuestion : {question}")
    return text_of(msg), [usage(msg)], context


def agentic(graph):
    def run(question):
        out = ask(graph, question, str(uuid.uuid4()))
        context = "\n".join(text_of(m) for m in out["messages"] if m.type == "tool")
        return text_of(out["messages"][-1]), out["calls"], context
    return run


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runs", type=int, default=3)
    p.add_argument("--limit", type=int)
    p.add_argument("--pause", type=float, default=0, help="secondes entre deux essais")
    args = p.parse_args()

    lines = (ROOT / "eval" / "questions.jsonl").read_text(encoding="utf-8").splitlines()
    questions = [json.loads(x) for x in lines if x.strip()][: args.limit]
    systems = {"RAG": rag,
               "Agentic-docs": agentic(build_graph([search_documents])),
               "Agentic-full": agentic(build_single_agent()),
               "Multi-agent": agentic(build_multi_agent())}
    judge = get_llm().with_structured_output(Score)
    OUT.mkdir(exist_ok=True)
    rows = []
    for run_no in range(args.runs):
        for item in questions:
            for name, fn in systems.items():
                row = {"systeme": name, "id": item["id"], "type": item["type"], "run": run_no}
                try:
                    start = time.perf_counter()
                    answer, calls, context = fn(item["q"])
                    row.update(latence=time.perf_counter() - start, appels=len(calls),
                               tok_in=sum(c[0] for c in calls),
                               tok_out=sum(c[1] for c in calls), reponse=answer)
                    score = judge.invoke(   # non compté dans les coûts mesurés
                        f"Question : {item['q']}\nRéférence : {item['ref']}\n"
                        f"Contexte : {context[:6000]}\nRéponse : {answer}\n"
                        "Note exactitude et pertinence de 0 à 5. hallucination = vrai si "
                        "une affirmation est inventée ou absente du contexte.")
                    row.update(score.model_dump())
                except Exception as e:
                    row["erreur"] = str(e)
                rows.append(row)
                print(run_no, item["id"], name, row.get("erreur", "ok"))
                pd.DataFrame(rows).to_csv(OUT / "resultats.csv", index=False)
                time.sleep(args.pause)
    report(pd.DataFrame(rows))


def report(df):
    metrics = [m for m in ["exactitude", "pertinence", "hallucination", "latence",
                           "tok_in", "tok_out", "appels"] if m in df]
    if not metrics:
        print("Aucune mesure : voir la colonne erreur.")
        return
    df[metrics] = df[metrics].astype(float)
    by_type = df.groupby(["type", "systeme"])[metrics].mean()
    by_type.to_csv(OUT / "moyennes_par_type.csv")
    means = df.groupby("systeme")[metrics].mean()
    print(means.to_markdown())
    totals = df.groupby("systeme")[[m for m in ["tok_in", "tok_out", "appels"] if m in df]].sum()
    totals.to_csv(OUT / "totaux.csv")
    print(totals.to_markdown())
    for m in metrics:
        by_type[m].unstack().plot.bar(title=m, figsize=(9, 4))
        plt.tight_layout()
        plt.savefig(OUT / f"{m}.png")
        plt.close()


if __name__ == "__main__":
    main()
