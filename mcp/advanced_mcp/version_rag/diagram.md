# Version 2 · Agentic RAG with Qdrant

![Illustrated steps: Agentic RAG with Qdrant](diagram.png)

[Open full-size PNG](diagram.png) · [Editable SVG](diagram.svg)

Keeps version 1's resource and prompt. Ingestion prepares the policy collection.
The model decides when to search policies and when to request live banking data.


Example: account `1002` has INR 48,000. Retrieved policy requires INR 50,000 for a
current account, so the model calculates a top-up of INR 2,000.
