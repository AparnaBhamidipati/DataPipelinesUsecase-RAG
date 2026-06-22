# Data Engineering Production RAG

A medium-complex RAG scenario for a data engineering organization. The assistant answers questions about pipeline runbooks, schema contracts, data quality rules, lineage, incidents, and release procedures.

It is production-shaped but runnable locally:

- **CLI** for ingestion and asking questions.
- **FastAPI app** for service-style integration.
- **SQLite store** with document metadata, chunks, embeddings, and lexical search.
- **Hybrid retrieval** combining vector similarity and keyword signals.
- **Reranking** using data-engineering term overlap.
- **OpenAI adapters** for real embeddings/generation.
- **Local deterministic mode** for learning, demos, tests, and zero-cost execution.

## Tool Stack

| Layer | Tool | Why it is used |
|---|---|---|
| Document source | Filesystem markdown docs | Simulates Confluence/runbooks/schema docs exported to files. |
| Ingestion | Python pipeline + optional Unstructured parser | Loads docs, parses enterprise formats, chunks content, extracts metadata, embeds chunks. |
| Embeddings | OpenAI `text-embedding-3-small` or local hash embeddings | OpenAI for production semantic vectors; local mode for free demos/tests. |
| Vector and metadata store | SQLite | Simple local stand-in for pgvector, Qdrant, Pinecone, or OpenSearch. |
| Keyword retrieval | SQLite FTS-compatible LIKE fallback | Keeps the example dependency-light while showing hybrid search. |
| Reranking | Python scoring policy | Boosts chunks with pipeline/schema/DQ/incident term matches. |
| Generation | OpenAI Responses API or local extractive answer | OpenAI for production answers; local mode for transparent demos. |
| Service API | FastAPI | Production-style HTTP boundary for apps, Slack bots, or internal portals. |
| Tests | pytest | Protects chunking, retrieval, and answer behavior. |

## Architecture

See [docs/architecture.md](docs/architecture.md) for diagrams and a guided explanation.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Local mode works without an API key.

## Step 1: Ingest Data Engineering Knowledge

Local learning mode uses the lightweight filesystem Markdown loader:

```bash
env PYTHONPATH=src python3 -m de_rag.cli ingest data/knowledge --db data/index/de_rag.sqlite3
```

Production parser + chunker mode uses Unstructured partitioning and `chunk_by_title`:

```bash
pip install -e ".[parsing]"
env PYTHONPATH=src python3 -m de_rag.cli ingest data/knowledge   --loader unstructured   --chunker unstructured-by-title   --db data/index/de_rag.sqlite3
```

What happens:

1. Documents are loaded from `data/knowledge`.
2. In `filesystem` mode, Markdown is read directly.
3. In `unstructured` mode, files are partitioned into elements such as titles, narrative text, list items, and tables.
4. With `--chunker unstructured-by-title`, Unstructured `chunk_by_title` preserves detected title/section boundaries.
5. With `--chunker section-aware`, parsed text is normalized into Markdown-like text and split by local section logic.
6. Chunks are embedded.
7. Metadata, text, and vectors are stored in SQLite.

## Step 2: Ask A Data Engineering Question

```bash
env PYTHONPATH=src python3 -m de_rag.cli ask "Why did the orders silver pipeline fail and what should the on-call do?" --db data/index/de_rag.sqlite3
```

What happens:

1. The question is embedded.
2. Candidate chunks are fetched from SQLite.
3. Hybrid retrieval scores vector similarity plus keyword matches.
4. Reranking boosts operationally relevant chunks.
5. The answer generator returns an answer with citations.

## Step 3: Run The API

```bash
env PYTHONPATH=src uvicorn de_rag.api:app --reload --port 8000
```

Then call:

```bash
curl -X POST http://127.0.0.1:8000/query   -H 'Content-Type: application/json'   -d '{"question":"Which schema change needs approval before publishing orders gold?"}'
```


## Production Chunker Choice

For production chunking, this project supports **Unstructured `chunk_by_title`** through `UnstructuredTitleChunker`. This chunker works on Unstructured document elements rather than raw plain text. It keeps sections started by detected `Title` elements together where possible, isolates tables, and only falls back to text splitting when an element is too large.

Use it with:

```bash
--loader unstructured --chunker unstructured-by-title
```

Keep `--chunker section-aware` for simple Markdown learning and deterministic local behavior.

## Production Parser Choice

For production parsing, this project supports **Unstructured** through `UnstructuredDocumentLoader`. Unstructured is useful because real data-engineering knowledge is rarely only Markdown. It may include PDFs, Word runbooks, HTML exports, spreadsheets, incident notes, and data contracts. The loader uses `unstructured.partition.auto.partition(...)` to detect supported file types and turn documents into structured elements before chunking.

Use `--loader filesystem` for transparent local learning. Use `--loader unstructured` when you install the optional parser dependency and want production-style document parsing.

## Production Upgrade Path

For production, swap these local components:

- SQLite vector store -> pgvector, Qdrant, Pinecone, Weaviate, or OpenSearch.
- Filesystem connector -> Confluence, Git, SharePoint, S3, dbt docs, Airflow metadata DB.
- Local reranker -> learned reranker or LLM reranking for high-value queries.
- Local answerer -> OpenAI Responses API with grounded prompt and citations.
- CLI schedule -> Airflow/Dagster asset that reindexes changed documents.
- Logs -> OpenTelemetry traces and retrieval quality metrics.

## OpenAI Mode

Set `.env`:

```bash
OPENAI_API_KEY=your_key
DE_RAG_EMBEDDING_PROVIDER=openai
DE_RAG_LLM_PROVIDER=openai
DE_RAG_EMBEDDING_MODEL=text-embedding-3-small
DE_RAG_GENERATION_MODEL=gpt-5.4-mini
```

Then rerun ingest and ask.

## This can be integrated to the pipelines. When pipeline fails, send error message to RAG API to understand the next steps related to On call support
## Use requests.post() inside a notebook task.
## Use taskValues to pass failed check context between tasks.
## Deploy the RAG API to a reachable HTTPS endpoint.
## Write the answer back to Delta, Slack, Teams, or incident tooling.
