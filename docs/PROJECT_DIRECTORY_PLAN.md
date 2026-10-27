# Project Directory Plan

## Overview
This document outlines the recommended directory structure for the AgriBuddy RAG system based on the system architecture design.

## Directory Structure

```
AgriBuddy/
├── alembic/                          # Database migrations (existing)
│   ├── versions/
│   └── env.py
├── alembic.ini
├── db/                               # Database-related files (existing)
│   ├── connection.py                 # Database connection management
│   ├── repositories/                 # Database repository classes
│   │   ├── chat_history_repository.py
│   │   └── document_repository.py
│   └── seed_data/                    # Initial data seeding scripts
├── src/                              # Main source code (existing)
│   ├── api/                          # FastAPI application and routes
│   │   ├── main.py                   # FastAPI app entry point
│   │   ├── routes/
│   │   │   ├── chat.py               # Chat/conversation endpoints
│   │   │   ├── ingestion.py          # Document ingestion endpoints
│   │   │   └── health.py             # Health check endpoints
│   │   ├── middleware/
│   │   │   ├── auth.py               # Authentication middleware
│   │   │   └── logging.py            # Logging middleware
│   │   └── dependencies.py           # FastAPI dependencies
│   ├── ingestion/                    # Document ingestion pipeline
│   │   ├── parsers/
│   │   │   ├── pdf_parser.py         # PDF document parser
│   │   │   ├── text_parser.py        # Plain text parser
│   │   │   └── base_parser.py        # Base parser interface
│   │   ├── chunkers/
│   │   │   ├── text_chunker.py       # Text chunking strategies
│   │   │   └── base_chunker.py       # Base chunker interface
│   │   ├── embeddings/
│   │   │   ├── embedding_client.py   # Embedding model client (vLLM/Qwen3)
│   │   │   └── embedding_service.py  # Embedding generation service
│   │   ├── vector_store/
│   │   │   ├── weaviate_client.py    # Weaviate vector DB client
│   │   │   └── bm25_index.py         # BM25 index management
│   │   ├── pipeline.py               # Ingestion pipeline orchestrator
│   │   └── config.py                 # Ingestion configuration
│   ├── retrieval/                    # RAG retrieval system
│   │   ├── retrievers/
│   │   │   ├── vector_retriever.py   # Vector similarity search
│   │   │   ├── hybrid_retriever.py   # Hybrid (vector + BM25) retrieval
│   │   │   └── base_retriever.py     # Base retriever interface
│   │   ├── rerankers/
│   │   │   ├── reranker_client.py    # Reranking model client (vLLM/Qwen3)
│   │   │   └── reranker_service.py   # Reranking service
│   │   └── query_processor.py        # Query preprocessing and expansion
│   ├── generation/                   # LLM generation layer
│   │   ├── llm_client.py             # LLM client (vLLM/Qwen3)
│   │   ├── prompt_templates/
│   │   │   ├── chat_template.py      # Chat conversation template
│   │   │   └── qa_template.py        # Q&A prompt template
│   │   └── generator.py              # Response generation service
│   ├── conversation/                 # Conversational interface (LangGraph)
│   │   ├── graph/
│   │   │   ├── chat_graph.py         # LangGraph conversation graph
│   │   │   └── nodes/
│   │   │       ├── retrieval_node.py
│   │   │       ├── generation_node.py
│   │   │       └── context_node.py
│   │   ├── state/
│   │   │   └── conversation_state.py # Conversation state management
│   │   └── history/
│   │       ├── history_manager.py    # Chat history persistence
│   │       └── memory_store.py       # In-memory or DB-based storage
│   ├── models/                       # Pydantic models
│   │   ├── api/
│   │   │   ├── chat_models.py        # Chat request/response models
│   │   │   ├── ingestion_models.py   # Ingestion request/response models
│   │   │   └── health_models.py      # Health check models
│   │   ├── database/
│   │   │   └── db_models.py          # SQLAlchemy ORM models
│   │   └── internal/
│   │       ├── document.py           # Internal document models
│   │       └── retrieval.py          # Internal retrieval models
│   ├── services/                     # Business logic services
│   │   ├── chat_service.py           # Chat orchestration service
│   │   ├── ingestion_service.py      # Ingestion orchestration service
│   │   └── index_service.py          # Index management (setup/reset)
│   ├── config/                       # Configuration management
│   │   ├── settings.py               # Application settings (Pydantic Settings)
│   │   ├── logging_config.py         # Logging configuration
│   │   └── llm_config.py             # LLM/vLLM configuration
│   ├── utils/                        # Utility functions
│   │   ├── text_processing.py        # Text cleaning and preprocessing
│   │   ├── file_utils.py             # File handling utilities
│   │   └── tracing.py                # OpenTelemetry/tracing setup
│   └── exceptions/                   # Custom exceptions
│       ├── ingestion_exceptions.py
│       ├── retrieval_exceptions.py
│       └── llm_exceptions.py
├── frontend/                         # Frontend application
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx     # Main chat UI component
│   │   │   ├── IngestionPanel.tsx    # Document ingestion panel
│   │   │   └── ControlPanel.tsx      # Setup/Reset control buttons
│   │   ├── hooks/
│   │   │   ├── useChat.ts            # Chat API hook
│   │   │   └── useIngestion.ts       # Ingestion API hook
│   │   ├── services/
│   │   │   └── api.ts                # API client
│   │   ├── types/
│   │   │   └── index.ts              # TypeScript type definitions
│   │   ├── App.tsx                   # Main app component
│   │   └── main.tsx                  # Entry point
│   ├── public/
│   │   └── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts                # Vite config
│   └── tailwind.config.js            # Tailwind CSS config
├── retrieval_knowledge_base/         # Knowledge base sources (existing)
│   └── kb_sources.md
├── docs/                             # Documentation (existing)
│   ├── architecture/
│   │   ├── AgriBuddy_Architecture_Ingestion.png
│   │   ├── AgriBuddy_Architecture_HLD.png
│   │   └── AgriBuddy_Architecture_RAG_system.png
│   ├── api/
│   │   └── openapi.json              # Auto-generated API docs
│   ├── diagrams/
│   │   ├── sequence_diagram.mermaid  # Sequence diagram
│   │   └── deployment_diagram.mermaid
│   └── design/
│       └── architectural_decisions.md
├── tests/                            # Test suite
│   ├── unit/
│   │   ├── ingestion/
│   │   │   ├── test_parsers.py
│   │   │   └── test_chunkers.py
│   │   ├── retrieval/
│   │   │   └── test_retrievers.py
│   │   └── conversation/
│   │       └── test_graph.py
│   ├── integration/
│   │   ├── test_ingestion_pipeline.py
│   │   └── test_rag_pipeline.py
│   ├── e2e/
│   │   └── test_chat_flow.py
│   └── conftest.py                   # Pytest configuration
├── scripts/                          # Utility scripts
│   ├── setup_indices.py              # Setup vector and BM25 indices
│   ├── reset_indices.py              # Reset/delete indices
│   ├── seed_documents.py             # Seed documents for testing
│   └── migrate_db.py                 # Run database migrations
├── documents/                        # Document storage
│   ├── raw/                          # Original uploaded documents
│   └── processed/                    # Processed/chunked documents
├── .env                              # Environment variables (existing)
├── .env.sample                       # Environment template (existing)
├── .gitignore                        # Git ignore (existing)
├── requirements.txt                   # Python dependencies (existing)
├── pyproject.toml                    # Python project config (existing)
├── database.py                       # Database setup (existing)
├── models.py                         # Database models (existing)
├── main.py                           # Application entry point (existing)
├── README.md                         # Project documentation (existing)
├── System_Architecture_and_Design.md # Architecture doc (existing)
└── PROJECT_DIRECTORY_PLAN.md         # This file
```

## Key Design Decisions

### Backend Structure (`src/`)
- **api/**: FastAPI application with modular route organization
- **ingestion/**: Document ingestion pipeline with pluggable parsers and chunkers
- **retrieval/**: RAG retrieval system with hybrid search capabilities
- **generation/**: LLM generation layer with prompt templates
- **conversation/**: LangGraph-based conversational interface with history persistence
- **models/**: Separated Pydantic models for API, database, and internal use
- **services/**: Business logic orchestration layer
- **config/**: Centralized configuration management
- **utils/**: Shared utility functions
- **exceptions/**: Custom exceptions for better error handling

### Frontend Structure (`frontend/`)
- Modern React + TypeScript + Vite setup
- Component-based architecture with clear separation
- Custom hooks for API interactions
- Tailwind CSS for styling
- shadcn/ui components for modern UI

### Database Layer (`db/`)
- Repository pattern for database operations
- Clear separation between connection management and data access
- Seed data scripts for development/testing

### Testing (`tests/`)
- Three-tier testing: unit, integration, and e2e
- Organized by module/domain
- Shared pytest configuration

### Documentation (`docs/`)
- Architecture diagrams (existing)
- API documentation (auto-generated)
- Sequence and deployment diagrams
- Architectural decision records

### Scripts (`scripts/`)
- Standalone scripts for common operations (setup/reset indices)
- Database migration scripts
- Document seeding for development

## Migration Notes

### Existing Files to Reorganize:
- `database.py` → Move to `db/connection.py`
- `models.py` → Move to `src/models/database/db_models.py`
- `main.py` → Move to `src/api/main.py` (FastAPI entry point)

### New Directories to Create:
- `src/api/`, `src/ingestion/`, `src/retrieval/`, `src/generation/`, `src/conversation/`
- `src/services/`, `src/config/`, `src/utils/`, `src/exceptions/`
- `frontend/` (if building web UI)
- `tests/`
- `scripts/`
- `documents/`

## Implementation Priority (V1 Baseline)

1. **Core Backend Structure**
   - Set up `src/api/` with basic FastAPI app
   - Create `src/models/` with Pydantic models
   - Set up `src/config/` with settings management

2. **Ingestion Pipeline**
   - Implement `src/ingestion/parsers/` for PDF and text
   - Create `src/ingestion/embeddings/` with vLLM client
   - Set up `src/ingestion/vector_store/` with Weaviate
   - Implement ingestion pipeline orchestrator

3. **RAG System**
   - Build `src/retrieval/retrievers/` for vector search
   - Implement `src/generation/` with LLM client
   - Create basic chat endpoint

4. **Conversational Interface**
   - Set up `src/conversation/graph/` with LangGraph
   - Implement chat history persistence
   - Add conversation state management

5. **Frontend (if applicable)**
   - Create React + TypeScript app
   - Build chat interface
   - Add ingestion control panel

6. **Testing & Documentation**
   - Add unit tests for core components
   - Create API documentation
   - Add sequence diagrams

## Future Scope (V2) Additions

- `src/ingestion/parsers/hindi_parser.py` - Hindi/Devanagari support
- `src/ingestion/parsers/image_parser.py` - Image parsing
- `src/ingestion/embeddings/multimodal_embeddings.py` - Multimodal embeddings
- `src/ingestion/embeddings/matriyoshka_embeddings.py` - Matriyoshka embeddings
- `src/queue/` - Message queue integration for async processing
