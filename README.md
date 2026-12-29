# Assistant Agentic RAG multi-sources

Assistant universitaire (LangChain + LangGraph) qui choisit et combine trois sources :
documents (Chroma), base SQL (SQLite, lecture seule) et Web (Tavily).

## Installation (Windows PowerShell, dans ce dossier)

    py -3.11 -m venv .venv
    Set-ExecutionPolicy -Scope Process RemoteSigned
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    copy .env.example .env      # puis ajouter GROQ_API_KEY et TAVILY_API_KEY
    python db/init_db.py
    python -m src.ingest
    streamlit run app.py

Linux / Mac : `python3 -m venv .venv && source .venv/bin/activate`, puis les mêmes étapes.

## Vos documents
Mettre les PDF du projet RAG précédent dans `data/docs`, supprimer les deux fichiers .md
fictifs, puis relancer `python -m src.ingest`. Si le thème change, adapter aussi
`db/`, le prompt `SYSTEM` (src/graph.py) et `eval/questions.jsonl`.

## Tests et évaluation

    python -m tests.test_offline                 # sans clé API
    python -m eval.evaluate --runs 1 --limit 3   # essai
    python -m eval.evaluate --runs 3 --pause 5   # mesures finales (eval/resultats/)

## Architecture
garde-fou -> agent -> outils -> agent -> reflection -> réponse (boucles bornées).
- Single Agent : documents, SQL, Web + agent analyste (bonus).
- Multi-Agent (bonus) : orchestrateur + agents documents, SQL, Web, analyste.
- MCP (bonus) : `USE_MCP=1` dans .env fait passer le SQL par `src/mcp_server.py`.
