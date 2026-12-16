# KicMPi × Data Science

Data-science project for **KicMPi** (Kennis- en Innovatiecentrum Maintenance Procesindustrie):
applying modern data-science methods to KicMPi's knowledge questions — and demonstrating the
results as a working **RAG (Retrieval-Augmented Generation) knowledge assistant**.

## Repository layout

| Directory | What's inside |
|---|---|
| [`modelling/`](modelling/) | The data-science work: CRISP-DM iterations, experiments, evaluation datasets and notebooks — the analysis behind the project report. Currently a placeholder; content lands here as iterations progress. |
| [`webapp/`](webapp/) | The RAG concept web app: upload a PDF, video, audio, image or text → it is converted to Markdown, chunked, embedded and stored in Qdrant → Dutch queries retrieve chunks with scores and source (page / timestamp) plus a grounded AI summary with citations. React + FastAPI + Qdrant, all in Docker; the four model servers (embedding, summary, visual-to-text, audio-to-text) run on a separate GPU machine on the LAN and are reached only via IP:port. |

Start here for details:

- [`webapp/README.md`](webapp/README.md) — architecture, setup and operating runbook for the app
- [`webapp/model-servers/MODELS.md`](webapp/model-servers/MODELS.md) — setting up the model system

## Principles

- **Data never leaves our own infrastructure** — app and models run on project-owned machines
  (an AVG/GDPR requirement for the client).
- **Dutch-first** — UI, summaries and the document corpus are Dutch.
- **A concept built to iterate** — driven by the data-science work, not a one-off demo.
