# Architecture Guide

## End-to-End Flow

```mermaid
flowchart TD
    A["Data engineering docs<br/>Runbooks, schema contracts, DQ rules"] --> B["DocumentLoader<br/>Filesystem or Unstructured"]
    B --> C["Chunker<br/>SectionAware or Unstructured chunk_by_title"]
    C --> D["EmbeddingProvider"]
    D --> D1["LocalHashEmbedding<br/>demo/test"]
    D --> D2["OpenAI Embeddings<br/>production"]
    D1 --> E["SQLiteKnowledgeStore"]
    D2 --> E
    E --> F["HybridRetriever"]
    F --> G["Reranker"]
    G --> H["AnswerGenerator"]
    H --> H1["LocalExtractiveAnswer<br/>demo/test"]
    H --> H2["OpenAI Responses API<br/>production"]
    H1 --> I["Answer + citations"]
    H2 --> I
```

## Query-Time Call Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as CLI / API
    participant Service as RagService
    participant Store as SQLiteKnowledgeStore
    participant Emb as EmbeddingProvider
    participant Ret as HybridRetriever
    participant Ans as AnswerGenerator

    User->>CLI: ask(question)
    CLI->>Service: answer(question)
    Service->>Emb: embed_query(question)
    Emb-->>Service: query_vector
    Service->>Store: load all indexed chunks
    Store-->>Service: chunks + vectors + metadata
    Service->>Ret: retrieve(question, query_vector, chunks)
    Ret-->>Service: top ranked context chunks
    Service->>Ans: generate(question, contexts)
    Ans-->>Service: grounded answer
    Service-->>CLI: answer + citations + scores
    CLI-->>User: print response
```

## Why These Tools

- **Filesystem loader**: easiest way to understand the connector boundary for local Markdown demos.
- **Unstructured loader**: production parser for mixed files such as PDF, DOCX, HTML, CSV/XLSX, and Markdown. It converts raw files into typed document elements before chunking.
- **Unstructured title chunker**: production chunker using `chunk_by_title` to preserve detected section boundaries and table integrity.
- **Chunker**: keeps each retrieved unit small and citation-friendly.
- **Embedding provider interface**: lets us use local embeddings for cost-free learning and OpenAI embeddings for real semantic search.
- **SQLite store**: keeps the project runnable without Docker. The store interface mirrors what pgvector/Qdrant/OpenSearch would provide.
- **Hybrid retrieval**: data engineering questions often include exact names like `orders_silver`, `schema drift`, or `SLA`; keyword search helps preserve those exact matches.
- **Reranker**: boosts chunks that contain operational terms relevant to the query.
- **Answer generator**: separates retrieval from final answer composition and citation formatting.
- **FastAPI**: represents the production service boundary for a UI, Slack bot, incident tool, or portal.

## Production Connections

```mermaid
flowchart LR
    Confluence["Confluence / SharePoint"] --> Airflow["Airflow or Dagster reindex job"]
    Git["Git dbt docs + runbooks"] --> Airflow
    S3["S3 data contracts"] --> Airflow
    Airflow --> Embed["OpenAI Embeddings"]
    Embed --> VectorDB["pgvector / Qdrant / OpenSearch"]
    API["FastAPI RAG Service"] --> VectorDB
    API --> OpenAI["OpenAI Responses API"]
    UI["Internal portal / Slack bot"] --> API
    API --> Obs["Logs, traces, eval metrics"]
```
