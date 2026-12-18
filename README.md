# AgriBuddy: AI-Powered Agricultural Knowledge Assistant

## Prerequisites

Before running the application, ensure you have set up the following dependencies:

- **Python 3.11+**
- **PostgreSQL** (with pgAdmin4 for database management)
- **Ollama** (for LLM and embedding services)
- **Docker** (for Weaviate vector database)
- **Redis** (for Celery task queue)

Refer to [Project Setup Instructions](docs/Set_up_instructions.md) for detailed setup steps for each dependency.

## Quick Start

Once all dependencies are set up, follow these steps to start the application:

### 1. Start Weaviate (Vector Database)

```bash
docker compose -f compose.yml up -d
```

### 2. Start Ollama Server

```bash
ollama serve
```

### 3. Start Redis Server

```bash
brew services start redis
```

### 4. Launch the Backend API

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Launch the Streamlit Frontend (in a new terminal)

```bash
streamlit run frontend/app.py
```

The frontend will be available at http://localhost:8501

### 6. Start Celery Worker (in a new terminal)

```bash
celery -A src.ingestion.tasks.celery_app worker --loglevel=info
```

### 7. Start the File Watchdog (in a new terminal)

```bash
python -m src.ingestion.watcher
```

8. Start Phoenix server for monitoring and debugging - 

```aiignore
phoenix serve
```

This monitors the `data/handbooks/` directory for file changes and pushes ingestion tasks to the Redis queue processed by Celery.

## Docker Deployment (Alternative)

For a fully containerized deployment, use Docker Compose:

```bash
# Copy environment file
cp .env.docker .env

# Start all services (includes postgres, redis, weaviate, ollama, backend, frontend, celery, watchdog)
docker compose up -d

# Pull Ollama models (first time only)
docker compose exec ollama ollama pull qwen3:8b
docker compose exec ollama ollama pull qwen3-embedding:0.6b
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed Docker deployment instructions.

## System Architecture

For detailed system architecture, design diagrams, and technical decisions, refer to [System Architecture and Design](System_Architecture_and_Design.md). This document includes:

- **High-Level System Architecture** - Complete overview of frontend, backend, databases, event handling, and caching
- **Component Design Diagram** - Detailed breakdown of each module with internal structure and responsibilities
- **Event-Driven Ingestion Pipeline** - Sequence diagram showing document ingestion flow with Watchdog, Redis, and Celery
- **RAG Query Flow** - Sequence diagram showing the retrieval-augmented generation process with query rewriting
- **Data Flow Overview** - Ingestion and query flow diagrams
- **Database Schema Diagram** - PostgreSQL ER diagram and Weaviate collection schema
- **API Specification Overview** - Visual representation of all API endpoints and request/response models
- **Deployment Architecture** - Docker Compose stack visualization with all services and volumes
- **Key Design Decisions** - Rationale for technology choices (Docling, Qwen3, Ollama, Weaviate)

## Project Structure

```
AgriBuddy/
 |-alembic.ini     # Created by Alembic initialization
 |-alembic/        # Created by Alembic initialization
    |-env.py       # Configuration file for database migrations
    |-versions/    # Directory for migration scripts
 |-src/            # Source code
    |-api/         # API routers
    |-generation/  # LLM generation
    |-ingestion/   # Document ingestion pipeline
    |-retrieval/   # Retrieval services
    |-services/    # Business logic services
    |-utils/       # Utility functions
    |-config.py    # Configuration
    |-main.py      # FastAPI application entry point
 |-frontend/       # Streamlit frontend
    |-app.py       # Streamlit application
 |-data/           # Data directory
    |-handbooks/   # PDF documents for ingestion
 |-tests/          # Test files
 |-requirements.txt
 |-pyproject.toml
 |-compose.yml     # Docker Compose configuration
 |-Dockerfile      # Backend Docker image
 |-DEPLOYMENT.md   # Docker deployment guide
 |-README.md
```

## API Endpoints

### Ingestion

Trigger ingestion

```aiignore
curl -X POST http://localhost:8000/ingest
```

Check ingestion status:

```aiignore
curl http://localhost:8000/ingest/status | jq
```

Delete collection (To delete all persisted documents in DB)

```aiignore
curl -X DELETE http://localhost:8000/ingest/collection
```

Health check:
```aiignore
curl http://localhost:8000/health | jq
```

View API documentation:
```aiignore
open http://localhost:8000/docs
```