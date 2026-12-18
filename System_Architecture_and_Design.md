
# System Architecture

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer"
        UI[Streamlit UI]
    end

    subgraph "Backend API Layer"
        API[FastAPI Backend]
        Router1[Ingestion Router]
        Router2[Conversation Router]
        Router3[Health Router]
    end

    subgraph "Event-Driven Ingestion Pipeline"
        Watchdog[Watchdog<br/>File System Monitor]
        Redis[(Redis<br/>Message Broker)]
        Celery[Celery Workers<br/>Task Queue]
    end

    subgraph "Document Processing"
        Docling[Docling<br/>Document Parser]
        Chunking[Chunking<br/>Component]
        Embedding[Qwen3-Embedding<br/>via Ollama]
    end

    subgraph "Reranking Layer"
        BGE[BGE Reranker<br/>bge-reranker-base]
    end

    subgraph "Vector Database"
        Weaviate[(Weaviate<br/>Hybrid Search<br/>BM25 + HNSW)]
    end

    subgraph "Relational Database"
        Postgres[(PostgreSQL<br/>Session Persistence)]
    end

    subgraph "LLM Inference Layer"
        Ollama[Ollama Server<br/>Local Model Serving]
        QwenLLM[Qwen3-8B<br/>4-bit Quantized]
    end

    subgraph "Caching Layer"
        Cache[Ingestion Cache<br/>pipeline_cache.json]
        DocStore[Docstore<br/>docstore.json]
    end

    subgraph "Observability"
        Phoenix[Arize Phoenix<br/>Tracing & Monitoring]
    end

    subgraph "Data Storage"
        Docs[Document Storage<br/>data/handbooks/]
    end

    UI -->|HTTP Requests| API
    API --> Router1
    API --> Router2
    API --> Router3

    Router1 -->|Trigger Ingestion| Watchdog
    Watchdog -->|File Events| Redis
    Redis -->|Task Messages| Celery
    Celery --> Docling
    Docling --> Chunking
    Chunking --> Embedding
    Embedding --> Weaviate
    Celery --> Cache
    Celery --> DocStore

    API --> Phoenix
    Celery --> Phoenix

    Docs --> Watchdog

    Router2 -->|Query| Weaviate
    Weaviate -->|Retrieved Chunks| BGE
    BGE -->|Reranked Chunks| API
    API -->|Generate Response| Ollama
    Ollama --> QwenLLM
    QwenLLM --> API
    API --> UI

    Router2 -->|Save/Load Sessions| Postgres

    Embedding --> Ollama
    Ollama --> QwenLLM

    style UI fill:#e1f5ff
    style API fill:#fff4e1
    style Watchdog fill:#ffe1e1
    style Redis fill:#ffe1e1
    style Celery fill:#ffe1e1
    style Weaviate fill:#e1ffe1
    style Postgres fill:#e1ffe1
    style Ollama fill:#f0e1ff
    style Cache fill:#f5f5f5
    style DocStore fill:#f5f5f5
    style Phoenix fill:#ffe1ff
    style Docs fill:#f5f5f5
    style BGE fill:#ffe1ff
```

## Tech Stack by Functional Layers

Tech stack by functional layers to show exactly how data and inference flow through the system:

## Data Flow Overview

```mermaid
flowchart LR
    subgraph "Ingestion Flow"
        A[PDF Documents] --> B[Watchdog Monitor]
        B --> C[Redis Queue]
        C --> D[Celery Worker]
        D --> E[Docling Parser]
        E --> F[Chunking]
        F --> G[Qwen3-Embedding]
        G --> H[Weaviate DB]
        D --> I[Cache Check]
    end
    
    subgraph "Query Flow"
        J[User Query] --> K[Streamlit UI]
        K --> L[FastAPI Backend]
        L --> M[PostgreSQL<br/>Load History]
        M --> L
        L --> N[Query Rewrite<br/>with History]
        N --> O[Qwen3-Embedding]
        O --> P[Weaviate Hybrid Search]
        P --> Q[Retrieved Chunks]
        Q --> R[BGE Reranker]
        R --> S[Reranked Chunks]
        S --> T[Qwen3-8B LLM]
        T --> U[Generated Response]
        U --> L
        L --> V[PostgreSQL<br/>Save Session]
        L --> K
    end

    style A fill:#f5f5f5
    style H fill:#e1ffe1
    style J fill:#e1f5ff
    style K fill:#e1f5ff
    style L fill:#fff4e1
    style M fill:#e1ffe1
    style S fill:#e1ffe1
    style U fill:#e1ffe1
```

    

* **Document Parsing & Ingestion:** [Docling](https://docling.ai/) — Used for high-fidelity document parsing, layout analysis, and chunk-ready text extraction.
* **Orchestration & Data Framework:** [LlamaIndex](https://developers.llamaindex.ai/python/framework/) — Manages the RAG pipeline data workflow, including data ingestion, node parsing, index management, and query routing.
* **Vector Embeddings:** 
  * [Qwen-3-Embedding-0.6B Model](https://ollama.com/library/qwen3-embedding) (`qwen3-embedding:0.6b`) — Generates high-density semantic vector representations of text chunks for indexing and retrieval. This model version is best for high-throughput, low-latency, or edge/CPU deployments. 
  * Outputs up to 1,024 dimensions by default.
* **Local Inference & Model Serving:** [Ollama](https://docs.ollama.com/) — Serves as the orchestration layer for running, managing, and containerizing local LLMs and embedding models.
* **Large Language Model (LLM):** [Qwen3-8B](https://ollama.com/library/qwen3:8b) (4-bit Quantized) — A resource-optimized, quantized local LLM utilized for synthesis, reasoning, and generating the final response.
* **Reranker:** [BGE Reranker Base](https://huggingface.co/BAAI/bge-reranker-base) — A cross-encoder model that refines retrieval results by re-scoring retrieved chunks based on their relevance to the query. It improves retrieval precision by ranking the top-k results from hybrid search before passing them to the LLM.
* **Database for hybrid search:** [Weaviate](https://docs.weaviate.io/deploy/installation-guides/docker-installation) - Open-source database capable of running hybrid search in production. Combines BM25 keyword search with HNSW vector indexing using relative score fusion by default.
* Conversation session persistence - [PostGreSQL](https://www.postgresql.org/docs/online-resources/), an industry-standard choice for persisting chat messages and sessions for long term memory, support RBAC/Row-Level Security (RLS) for multi-tenant isolation, offers high write scalability.
* **Event-driven ingestion** - The document ingestion pipeline uses an asynchronous, event-driven architecture composed of three decoupled components: [Watchdog](https://python-watchdog.readthedocs.io/en/stable/) (File System Event Listener / Producer), [Redis](https://www.ibm.com/think/topics/redis) (Message Broker), and [Celery](https://docs.celeryq.dev/en/stable/) (distributed task queue and worker execution layer).
* **Ingestion Cache Layer** - The ingestion pipeline uses two complementary disk-based caching mechanisms to enable efficient incremental ingestion:

  - **`pipeline_cache.json`** - LlamaIndex's ingestion cache that tracks transformation results (parsing, chunking, embedding outputs) to avoid redundant processing of identical document transformations. This stores the results of each transformation step, so if the same document content is processed again, the pipeline can skip expensive operations like embedding generation.

  - **`docstore.json`** - LlamaIndex's document store that maintains document hashes and metadata for deduplication. It stores unique identifiers (hashes) for each processed document along with its metadata. Used with `DocstoreStrategy.UPSERTS`, it enables the pipeline to skip documents that have already been indexed in the vector store, preventing duplicate entries and ensuring idempotent ingestion runs.

  Together, these caches work in tandem: `docstore.json` identifies which documents have already been processed at the document level, while `pipeline_cache.json` caches the intermediate transformation results. This dual-layer caching reduces the computational overhead and embedding generation costs, which is especially critical for local deployments where embedding generation is resource-intensive. When a new document is added or an existing document is modified, the caches are checked first—only new or changed documents trigger the full parsing, chunking, and embedding pipeline.
* **Observability & Tracing** - [Arize Phoenix](https://arize.com/docs/phoenix) provides OpenTelemetry-based observability for monitoring and debugging the RAG pipeline. It traces LLM calls, retrieval operations, and ingestion workflows to help identify performance bottlenecks, evaluate retrieval quality, and debug generation issues. The tracer is initialized with batch mode enabled for production to minimize latency overhead. If Phoenix is unavailable, the system gracefully falls back to a no-op tracer to ensure uninterrupted operation.  

## Core architectural advantages: -

* **Local-First & Privacy-Centric:** All embedding generation and LLM inference happen locally via Ollama, ensuring no proprietary data leaves the infrastructure boundary. 
* **Resource-Optimized Inference:** Utilizing a 4-bit quantized Qwen-3 model significantly reduces VRAM footprint and hardware requirements while maintaining high response accuracy. 
* **Advanced Layout Parsing:** Docling provides structural layout awareness (tables, headers, hierarchy) during extraction, preventing loss of context during chunking.

## Ingestion

### Event-Driven Ingestion Pipeline

```mermaid
sequenceDiagram
    participant User as User/API
    participant Watchdog as Watchdog<br/>File Monitor
    participant Redis as Redis<br/>Message Broker
    participant Celery as Celery Worker
    participant Docling as Docling Parser
    participant Chunking as Chunking
    participant Embedding as Qwen3-Embedding
    participant Weaviate as Weaviate DB
    participant Cache as Ingestion Cache

    User->>Watchdog: Add/Modify Document
    Watchdog->>Watchdog: Detect File Event
    Watchdog->>Redis: Publish Task Message
    Redis->>Celery: Queue Task
    Celery->>Cache: Check Cache (Skip if processed)
    alt Document Not Cached
        Celery->>Docling: Parse Document
        Docling->>Chunking: Extract Chunks
        Chunking->>Embedding: Generate Embeddings
        Embedding->>Weaviate: Index Chunks (BM25 + Vector)
        Celery->>Cache: Update Cache
        Celery-->>User: Ingestion Complete
    else Document Already Cached
        Celery-->>User: Skipped (Already Processed)
    end
```

### Parsing with `Docling`
Provides an elegant, out-of-the-box pipeline that handles scanned elements, recovers the text buried inside diagrams, and seamlessly structures everything into Markdown chunks for your vector database.

The Ingestion pipeline saves the ingestion cache to disk at `cache_path` (which is pipeline_cache.json in the cache directory).

Purpose: The cache tracks which documents have been processed by the ingestion pipeline. By persisting it to disk after a successful run, the pipeline can perform incremental upserts on subsequent runs - only processing new or changed documents instead of re-processing everything.

## LLM Choice

LLM - 8B Qwen 3 model optimized for 4-bit local execution


## Database for hybrid search

Weaviate, an open-source database, stands out for native multi-tenancy (one shard per tenant) and modular integrations that handle vectorization and reranking inside the database.
It supports multiple installation and deployment options for managed and self-hosted services including embedded weaviate for experimentation & prototyping on local, through Docker for small scale development and testing or on Kubernetes for scalable production deployment. 

---

## Component Design Diagram

```mermaid
graph TB
    subgraph "API Layer"
        Main[FastAPI Main<br/>src/main.py]
        ConvRouter[Conversation Router<br/>api/routers/conversation.py]
        IngestRouter[Ingestion Router<br/>api/routers/ingestion.py]
        RetrRouter[Retrieval Router<br/>api/routers/retrieval.py]
    end

    subgraph "Service Layer"
        ConvSvc[Conversation Service<br/>services/conversation/service.py]
        IngestSvc[Ingestion Service<br/>services/ingestion/service.py]
        RetrSvc[Retrieval Service<br/>retrieval/service.py]
    end

    subgraph "Generation Module"
        Generator[Response Generator<br/>generation/generator.py]
        LLMClient[LLM Client<br/>generation/llm_client.py]
        ChatTemplate[Chat Template<br/>generation/prompt_templates/chat_template.py]
        QATemplate[QA Template<br/>generation/prompt_templates/qa_template.py]
    end

    subgraph "Ingestion Module"
        Pipeline[Ingestion Pipeline<br/>ingestion/pipeline.py]
        Watcher[File Watcher<br/>ingestion/watcher.py]
        Tasks[Celery Tasks<br/>ingestion/tasks.py]
        DoclingReader[Docling Reader<br/>ingestion/components/reader.py]
        Chunking[Chunking Component<br/>ingestion/components/chunking.py]
        Embeddings[Embeddings Component<br/>ingestion/components/embeddings.py]
        WeaviateStore[Weaviate Store<br/>ingestion/vector_store/weaviate_client.py]
    end

    subgraph "Retrieval Module"
        QueryProcessor[Query Processor<br/>retrieval/query_processor.py]
        VectorRetriever[Vector Retriever<br/>retrieval/retrievers/vector_retriever.py]
        HybridRetriever[Hybrid Retriever<br/>retrieval/retrievers/hybrid_retriever.py]
    end

    subgraph "Utilities"
        Database[Database Utils<br/>utils/database.py]
        Tracing[Tracing Utils<br/>utils/tracing.py]
        Logging[Logging Config<br/>utils/logging_config.py]
        Config[Configuration<br/>config.py]
    end

    subgraph "Data Models"
        ConvModels[Conversation Models<br/>models/conversation.py]
        DBModels[Database Models<br/>models/database/db_models.py]
        NodeMetadata[Node Metadata<br/>ingestion/models/node_metadata.py]
    end

    Main --> ConvRouter
    Main --> IngestRouter
    Main --> RetrRouter

    ConvRouter --> ConvSvc
    IngestRouter --> IngestSvc
    RetrRouter --> RetrSvc

    ConvSvc --> Generator
    ConvSvc --> RetrSvc
    ConvSvc --> Database

    Generator --> LLMClient
    Generator --> ChatTemplate
    Generator --> QATemplate
    Generator --> Tracing

    IngestSvc --> Pipeline
    IngestSvc --> Watcher
    IngestSvc --> Database

    Pipeline --> DoclingReader
    Pipeline --> Chunking
    Pipeline --> Embeddings
    Pipeline --> WeaviateStore
    Pipeline --> Tracing

    Watcher --> Tasks
    Tasks --> Pipeline

    RetrSvc --> QueryProcessor
    RetrSvc --> VectorRetriever
    RetrSvc --> HybridRetriever
    RetrSvc --> Tracing

    QueryProcessor --> VectorRetriever
    QueryProcessor --> HybridRetriever

    VectorRetriever --> WeaviateStore
    HybridRetriever --> WeaviateStore

    Chunking --> NodeMetadata
    ConvSvc --> ConvModels
    Database --> DBModels

    Main --> Config
    Main --> Logging

    style Main fill:#fff4e1
    style ConvRouter fill:#fff4e1
    style IngestRouter fill:#fff4e1
    style RetrRouter fill:#fff4e1
    style ConvSvc fill:#e1f5ff
    style IngestSvc fill:#e1f5ff
    style RetrSvc fill:#e1f5ff
    style Generator fill:#f0e1ff
    style LLMClient fill:#f0e1ff
    style ChatTemplate fill:#f0e1ff
    style QATemplate fill:#f0e1ff
    style Pipeline fill:#ffe1e1
    style Watcher fill:#ffe1e1
    style Tasks fill:#ffe1e1
    style DoclingReader fill:#ffe1e1
    style Chunking fill:#ffe1e1
    style Embeddings fill:#ffe1e1
    style WeaviateStore fill:#ffe1e1
    style QueryProcessor fill:#e1ffe1
    style VectorRetriever fill:#e1ffe1
    style HybridRetriever fill:#e1ffe1
    style Database fill:#f5f5f5
    style Tracing fill:#f5f5f5
    style Logging fill:#f5f5f5
    style Config fill:#f5f5f5
    style ConvModels fill:#f5f5f5
    style DBModels fill:#f5f5f5
    style NodeMetadata fill:#f5f5f5
```

## Database Schema Diagram

### PostgreSQL Schema

```mermaid
erDiagram
    User ||--o{ ChatSession : "has many"
    ChatSession ||--o{ ChatMessage : "contains"

    User {
        UUID id PK
        string email UK
        datetime created_at
        datetime updated_at
    }

    ChatSession {
        UUID id PK
        UUID user_id FK
        string title
        datetime created_at
        datetime updated_at
    }

    ChatMessage {
        UUID id PK
        UUID session_id FK
        enum role
        text content
        jsonb metadata
        datetime created_at
    }

    User }|--|| ChatSession : "user_id"
    ChatSession }|--o{ ChatMessage : "session_id"
```

### Weaviate Collection Schema

```mermaid
graph TB
    subgraph "Weaviate Collection: agribuddy_chunks"
        TEXT[TEXT<br/>DataType: TEXT<br/>Vectorized: Yes<br/>Filterable: Yes<br/>Searchable: Yes]
        DOMAIN[DOMAIN<br/>DataType: TEXT<br/>Vectorized: No<br/>Filterable: Yes<br/>Searchable: Yes]
        SOURCE_FILE[SOURCE_FILE<br/>DataType: TEXT<br/>Vectorized: No<br/>Filterable: Yes<br/>Searchable: No]
        SECTION_HIERARCHY[SECTION_HIERARCHY<br/>DataType: TEXT<br/>Vectorized: No<br/>Filterable: Yes<br/>Searchable: Yes]
        PAGE_NUMBER[PAGE_NUMBER<br/>DataType: INT<br/>Vectorized: No<br/>Filterable: Yes<br/>Searchable: No]
        DOCUMENT_HASH[DOCUMENT_HASH<br/>DataType: TEXT<br/>Vectorized: No<br/>Filterable: Yes<br/>Searchable: No]
    end

    subgraph "Vector Index"
        HNSW[HNSW Vector Index<br/>Distance: COSINE<br/>Quantizer: None]
    end

    subgraph "Inverted Index (BM25)"
        BM25[BM25 Keyword Index<br/>b: 0.75<br/>k1: 1.2]
    end

    TEXT --> HNSW
    TEXT --> BM25
    DOMAIN --> BM25
    SECTION_HIERARCHY --> BM25

    style TEXT fill:#e1ffe1
    style DOMAIN fill:#fff4e1
    style SOURCE_FILE fill:#fff4e1
    style SECTION_HIERARCHY fill:#fff4e1
    style PAGE_NUMBER fill:#fff4e1
    style DOCUMENT_HASH fill:#fff4e1
    style HNSW fill:#f0e1ff
    style BM25 fill:#ffe1e1
```

**Collection Properties:**
- **TEXT**: Main chunk content (vectorized for semantic search)
- **DOMAIN**: Domain tag for filtering (e.g., "agriculture")
- **SOURCE_FILE**: Source document filename
- **SECTION_HIERARCHY**: Document structure/hierarchy context
- **PAGE_NUMBER**: Page number in source document
- **DOCUMENT_HASH**: Unique hash for deduplication

**Indexes:**
- **HNSW Vector Index**: Cosine similarity for semantic search
- **BM25 Inverted Index**: Keyword search with configurable parameters

## API Specification Overview

```mermaid
graph TB
    subgraph "Conversation API (/chat)"
        POST1["POST /chat/sessions<br/>Create new session"]
        GET1["GET /chat/sessions<br/>List user sessions"]
        GET2["GET /chat/sessions/:id/messages<br/>Get session messages"]
        DEL1["DELETE /chat/sessions/:id<br/>Delete session"]
        POST2["POST /chat/sessions/:id/stream<br/>Stream chat response"]
    end

    subgraph "Ingestion API (/ingest)"
        POST3["POST /ingest<br/>Trigger ingestion"]
        GET3["GET /ingest/status<br/>Get ingestion status"]
        DEL2["DELETE /ingest/collection<br/>Delete collection"]
    end

    subgraph "Retrieval API (/retrieve)"
        POST4["POST /retrieve<br/>Retrieve documents"]
    end

    subgraph "Health API"
        GET4["GET /health<br/>Health check"]
    end

    POST1 -->|201 Created| R1[SessionResponse]
    GET1 -->|200 OK| R2[SessionListResponse]
    GET2 -->|200 OK| R3[MessageResponse]
    DEL1 -->|204 No Content| -
    POST2 -->|200 OK| R4[StreamingResponse]

    POST3 -->|200 OK| R5[IngestionResponse]
    GET3 -->|200 OK| R6[StatusDict]
    DEL2 -->|200 OK| R7[DeleteCollectionResponse]

    POST4 -->|200 OK| R8[RetrievalResponse]
    GET4 -->|200 OK| R9[HealthStatus]

    style POST1 fill:#e1ffe1
    style GET1 fill:#fff4e1
    style GET2 fill:#fff4e1
    style DEL1 fill:#ffe1e1
    style POST2 fill:#e1ffe1
    style POST3 fill:#e1ffe1
    style GET3 fill:#fff4e1
    style DEL2 fill:#ffe1e1
    style POST4 fill:#e1ffe1
    style GET4 fill:#fff4e1
```

### API Endpoints Summary

**Conversation API (`/chat`)**
- `POST /chat/sessions` - Create new chat session
- `GET /chat/sessions?user_id={id}` - List all sessions for a user
- `GET /chat/sessions/{session_id}/messages` - Get all messages in a session
- `DELETE /chat/sessions/{session_id}` - Delete a session
- `POST /chat/sessions/{session_id}/stream` - Stream chat response with query rewriting and retrieval

**Ingestion API (`/ingest`)**
- `POST /ingest?file_path={path}` - Trigger document ingestion (optional specific file)
- `GET /ingest/status` - Get ingestion system status
- `DELETE /ingest/collection` - Delete Weaviate collection (destructive)

**Retrieval API (`/retrieve`)**
- `POST /retrieve` - Retrieve documents with vector or hybrid search
  - Parameters: `query`, `retriever_type` (vector/hybrid), `top_k`, `alpha`, `process_query`

**Health API**
- `GET /health` - System health check

### Request/Response Models

**Conversation Models:**
- `ChatRequest` - query, user_id, session_id, chat_id
- `SessionCreate` - user_id, title
- `SessionResponse` - session_id, user_id, title, created_at, updated_at
- `MessageResponse` - id, session_id, role, content, created_at

**Ingestion Models:**
- `IngestionResponse` - status, message, nodes_count, nodes
- `DeleteCollectionResponse` - status, message, collection_name

**Retrieval Models:**
- `RetrievalRequest` - query, retriever_type, top_k, alpha, process_query
- `RetrievalResponse` - query, results, count
- `RetrievedNode` - node_id, text, score, metadata

## Deployment Architecture (Docker Compose)

```mermaid
graph TB
    subgraph "Docker Compose Stack"
        subgraph "Application Services"
            Frontend[Streamlit Frontend<br/>:8501]
            Backend[FastAPI Backend<br/>:8000]
            CeleryWorker[Celery Worker<br/>Task Processing]
            Watchdog[Watchdog Service<br/>File Monitor]
        end

        subgraph "Databases & Caching"
            WeaviateDB[Weaviate<br/>:8080]
            PostgresDB[PostgreSQL<br/>:5432]
            RedisBroker[Redis<br/>:6379]
        end

        subgraph "External Services"
            OllamaSvc[Ollama Server<br/>:11434<br/>Host Machine]
        end

        subgraph "Volumes"
            DataVol[data/handbooks/]
            CacheVol[.cache/]
            PostgresVol[postgres_data/]
        end
    end

    Frontend --> Backend
    Backend --> WeaviateDB
    Backend --> PostgresDB
    Backend --> OllamaSvc
    CeleryWorker --> WeaviateDB
    CeleryWorker --> RedisBroker
    CeleryWorker --> OllamaSvc
    Watchdog --> RedisBroker
    Watchdog --> DataVol

    DataVol --> Watchdog
    CacheVol --> CeleryWorker
    PostgresVol --> PostgresDB

    style Frontend fill:#e1f5ff
    style Backend fill:#fff4e1
    style CeleryWorker fill:#fff4e1
    style Watchdog fill:#fff4e1
    style WeaviateDB fill:#e1ffe1
    style PostgresDB fill:#e1ffe1
    style RedisBroker fill:#ffe1e1
    style OllamaSvc fill:#f0e1ff
    style DataVol fill:#f5f5f5
    style CacheVol fill:#f5f5f5
    style PostgresVol fill:#f5f5f5
```

### Deployment Commands

```bash
# Start all services
docker compose up --build

# Start in detached mode
docker compose up -d --build

# Stop all services
docker compose down

# View logs
docker compose logs -f
```

---

### RAG System

```mermaid
sequenceDiagram
    participant User as User
    participant UI as Streamlit UI
    participant API as FastAPI Backend
    participant Postgres as PostgreSQL
    participant Weaviate as Weaviate DB
    participant Embedding as Qwen3-Embedding
    participant BGE as BGE Reranker
    participant Ollama as Ollama Server
    participant QwenLLM as Qwen3-8B LLM

    User->>UI: Enter Query
    UI->>API: POST /chat (query + session_id)
    API->>Postgres: Load Chat History
    Postgres-->>API: Previous Messages

    API->>API: Query Rewrite (with History)
    API->>Embedding: Embed Rewritten Query
    Embedding->>Ollama: Generate Query Embedding
    Ollama-->>Embedding: Query Vector
    Embedding-->>API: Query Vector

    API->>Weaviate: Hybrid Search (BM25 + Vector)
    Weaviate-->>API: Retrieved Chunks

    API->>BGE: Rerank Chunks
    BGE-->>API: Reranked Chunks

    API->>Ollama: Generate Response (Context + Query + History)
    Ollama->>QwenLLM: Inference
    QwenLLM-->>Ollama: Generated Response
    Ollama-->>API: Final Response

    API->>Postgres: Save Chat Session
    API-->>UI: Response
    UI-->>User: Display Answer
```


---


