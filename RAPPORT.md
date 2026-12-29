# Rapport : Assistant Agentic RAG multi-sources
Module : Prompt Engineering & Agentic IA. Enseignante : Dr Ing Rihab LAAJILI. AU 2026/2027
Étudiant(s) : [à compléter]

## 1. Problématique
Un RAG classique fait une seule recherche dans des documents. Il ne sait ni interroger des
données chiffrées, ni accéder à des informations récentes, ni corriger une recherche ratée.
L'objectif est un système où le LLM choisit, enchaîne et vérifie les recherches.

## 2. Architecture et justification

```mermaid
flowchart TD
  Q[Question] --> G[Garde-fou]
  G -->|bloquée| F[Réponse]
  G --> A[Agent]
  A --> T[Documents / SQL / Web / Analyste]
  T --> A
  A --> R[Reflection]
  R -->|à corriger| A
  R --> F
```

Le Single Agent limite les appels au LLM et se débogue facilement. Le Multi-Agent spécialise
les prompts au prix d'appels supplémentaires. Les deux partagent guardrails, mémoire et traces.

## 3. Agents et outils
| Élément | Rôle |
| --- | --- |
| search_documents | Recherche vectorielle, source et page |
| query_database | SQL généré par le LLM, lecture seule (mode=ro, authorizer, délai) |
| search_web | Tavily, URL conservées |
| agent_analyste | Statistiques calculées en Python et graphiques |
| reflect | Vérifie la réponse par rapport aux preuves, une correction maximum |

Base : enseignants (1,n) cours (1,n) inscriptions.
Limites : 6 itérations, 1 correction, recursion_limit 30. Mémoire : checkpointer par thread_id.

## 4. Tests fonctionnels
| Test | Question | Outils appelés | Résultat |
| --- | --- | --- | --- |
| Documents | | | |
| SQL | | | |
| Web | | | |
| Deux sources | | | |
| Trois sources | | | |
| Mémoire | | | |
| Recherche infructueuse | | | |
| Erreur d'outil | | | |
| Hors périmètre | | | |

## 5. Analyse comparative
Protocole : même modèle, température 0, même index, 30 questions, 3 exécutions.
RAG et Agentic-docs : comparaison à sources identiques (types documents).
Agentic-full : valeur ajoutée du SQL et du Web.

[Coller ici les tableaux et graphiques de eval/resultats]

### Analyse critique
[Qualité, hallucinations, questions complexes, latence, tokens, appels, compromis]

## 6. Travaux supplémentaires
MCP (outil SQL), agent analyste, architecture Multi-Agent. [Ajouter la comparaison mesurée]

## 7. Conclusion, limites et perspectives
Limites : garde-fou par motifs contournable, injection possible via le Web, mémoire non
persistante, juge LLM à vérifier manuellement, petit corpus.
Perspectives : reranking, recherche hybride, mémoire persistante, classifieur de périmètre.
