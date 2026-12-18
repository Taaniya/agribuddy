# AgriBuddy

<div align="center">

**AI-Powered Agricultural Knowledge Assistant**

*Your intelligent companion for farming knowledge, government schemes, and sustainable agriculture practices*

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Latest-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-Apache%202.0-yellow.svg)](LICENSE)

[Features](#features) • [For Farmers](#for-farmers) • [For Developers](#for-developers) • [Deployment](#deployment)

</div>

## Demo
---

https://github.com/user-attachments/assets/4e89eb63-ba57-4970-aaf5-c0974eb148e3

---

## Overview

AgriBuddy is a production-ready AI-powered web knowledge assistant designed specifically for the agricultural sector. It leverages Retrieval-Augmented Generation (RAG) technology to provide accurate, context-aware answers to farming-related questions by querying a comprehensive knowledge base of agricultural handbooks, government schemes, and natural farming guidelines.

### What Makes AgriBuddy Different?

- **Local-First Privacy**: All AI processing happens locally on your infrastructure—your agricultural data never leaves your system
- **Specialized Knowledge Base**: Pre-loaded with official agricultural handbooks, government schemes, and natural farming manuals
- **Conversational Interface**: Natural chat interface with session persistence for follow-up questions
- **Real-Time Streaming**: See responses generate in real-time for a fluid user experience
- **Event-Driven Ingestion**: Automatically processes new documents as you add them
- **Hybrid Search**: Combines semantic understanding with keyword matching for precise results

### Use Cases

- **Farmers**: Get instant answers about crop diseases, government schemes, subsidies, and best practices
- **Agricultural Extension Workers**: Access comprehensive knowledge base for field support
- **Researchers**: Query agricultural literature and extract relevant information quickly
- **Policy Makers**: Understand farming guidelines and scheme implementation details
- **NGOs & Krishi Sakhis**: Support training programs with verified agricultural knowledge

---

## Features

### Core Capabilities

- **🤖 Intelligent Q&A**: Ask questions in natural language and receive accurate, sourced answers
- **📚 Knowledge Base**: Built-in repository of agricultural handbooks and government documents
- **💬 Conversational Memory**: Maintains context across multi-turn conversations
- **🔍 Hybrid Search**: Semantic + keyword search for comprehensive retrieval
- **📄 Document Ingestion**: Automatic processing of PDF documents with layout-aware parsing
- **🚀 Real-Time Streaming**: Watch responses generate token-by-token
- **🔒 Privacy-Centric**: All processing local—no external API calls for AI inference
- **📊 Monitoring**: Built-in tracing and observability with Phoenix

### Technical Highlights

- **Advanced RAG Pipeline**: Query rewriting, hybrid retrieval, BGE reranking
- **Event-Driven Architecture**: Watchdog + Redis + Celery for scalable document processing
- **Local LLM Inference**: Qwen3-8B (4-bit quantized) via Ollama
- **Structure-Aware Parsing**: Docling for high-fidelity document extraction
- **Vector Database**: Weaviate with BM25 + HNSW hybrid search
- **Session Persistence**: PostgreSQL for conversation history

---

## For Farmers

### How AgriBuddy Helps You

AgriBuddy is designed to be your digital farming companion. Whether you're a smallholder farmer, part of a cooperative, or an agricultural entrepreneur, AgriBuddy helps you:

- **Understand Government Schemes**: Get clear explanations of subsidies, loans, and support programs
- **Learn Natural Farming**: Access comprehensive guides on sustainable and chemical-free farming practices
- **Diagnose Crop Issues**: Identify symptoms and find solutions for crop diseases and pests
- **Access Training Material**: Browse through Krishi Sakhi training modules and awareness programs
- **Get Quick Answers**: No need to search through thick handbooks—just ask your question

### Example Questions You Can Ask

Based on the knowledge base of agricultural handbooks, government schemes, and natural farming guides:

**Government Schemes & Programs:**
- "What are the eligibility criteria for government agricultural schemes?"
- "What financial assistance is available for farmers under various government programs?"
- "How can farmers apply for agricultural credit schemes?"

**Natural Farming Practices:**
- "What are the key inputs used in natural farming?"
- "How do I prepare natural farming inputs like Jeevamrut?"
- "What are the best practices for sustainable natural farming?"

**Crop Protection & Nutrients:**
- "What are the organic methods for crop protection?"
- "How can I manage nutrients naturally without chemical fertilizers?"
- "What are the signs of nutrient deficiency in crops?"

**Basic Agriculture:**
- "What are the fundamental techniques for basic agriculture?"
- "How can I improve soil health sustainably?"
- "What are the key considerations for starting aquaculture?"

### Getting Started for Farmers

The easiest way to use AgriBuddy is through the web interface. If you have access to an AgriBuddy deployment:

1. Open your web browser and navigate to the AgriBuddy URL provided by your organization
2. Start typing your question in the chat box
3. Press Enter or click Send to get your answer
4. Ask follow-up questions to dive deeper into any topic

**Note**: AgriBuddy works best with questions related to the documents in its knowledge base. For general farming knowledge not covered in official documents, answers may be limited.

---

## For Developers

### Architecture Overview

AgriBuddy is built with a modern, event-driven architecture optimized for local deployment:

- **Backend**: FastAPI with async support for high-performance API handling
- **Frontend**: Streamlit for rapid UI development and deployment
- **Ingestion Pipeline**: Event-driven with Watchdog → Redis → Celery
- **Vector Database**: Weaviate for hybrid BM25 + HNSW search
- **Relational Database**: PostgreSQL for session persistence
- **LLM Serving**: Ollama for local model inference
- **Document Parsing**: Docling for structure-aware PDF extraction

### Tech Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| API Framework | FastAPI | High-performance async web framework |
| Frontend | Streamlit | Interactive web UI |
| LLM | Qwen3-8B (4-bit) | Local inference via Ollama |
| Embeddings | Qwen3-Embedding-0.6B | Semantic vector generation |
| Reranker | BGE Reranker Base | Retrieval result refinement |
| Vector DB | Weaviate | Hybrid search (BM25 + HNSW) |
| Relational DB | PostgreSQL | Session and message storage |
| Message Broker | Redis | Celery task queue |
| Task Queue | Celery | Async document processing |
| Document Parser | Docling | Layout-aware PDF parsing |
| Orchestration | LlamaIndex | RAG pipeline management |
| Monitoring | Phoenix | OpenTelemetry tracing |

### Development Setup

#### Prerequisites

- **Python 3.11+**
- **PostgreSQL** (with pgAdmin4 for database management)
- **Ollama** (for LLM and embedding services)
- **Docker** (for Weaviate vector database)
- **Redis** (for Celery task queue)

Refer to [Project Setup Instructions](docs/Set_up_instructions.md) for detailed setup steps for each dependency.

#### Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd AgriBuddy
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.sample .env
   # Edit .env with your configuration
   ```

5. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

### Running the Application

#### Option 1: Local Development (Recommended for Development)

Once all dependencies are set up, follow these steps to start the application:

**1. Start Weaviate (Vector Database)**

```bash
docker compose -f compose.yml up -d
```

**2. Start Ollama Server**

```bash
ollama serve
```

**3. Start Redis Server**

```bash
brew services start redis  # macOS
# or: sudo systemctl start redis  # Linux
```

**4. Launch the Backend API**

```bash
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

**5. Launch the Streamlit Frontend (in a new terminal)**

```bash
streamlit run frontend/app.py
```

The frontend will be available at http://localhost:8501

**6. Start Celery Worker (in a new terminal)**

```bash
celery -A src.ingestion.tasks.celery_app worker --loglevel=info
```

**7. Start the File Watchdog (in a new terminal)**

```bash
python -m src.ingestion.watcher
```

**8. Start Phoenix server for monitoring and debugging (optional)**

```bash
phoenix serve
```

The watchdog monitors the `data/handbooks/` directory for file changes and pushes ingestion tasks to the Redis queue processed by Celery.

#### Option 2: Docker Deployment (Recommended for Production)

For a fully containerized deployment, use Docker Compose:

```bash
# Copy environment file
cp .env.docker .env

# Start all services (includes.PostgreSQL, Redis, Weaviate, Ollama, backend, frontend, Celery, watchdog)
docker compose up -d

# Pull Ollama models (first time only)
docker compose exec ollama ollama pull qwen3:8b
docker compose exec ollama ollama pull qwen3-embedding:0.6b
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed Docker deployment instructions.

### API Documentation

Once the backend is running, access the interactive API documentation at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Testing

Run the test suite:

```bash
pytest
```

Run tests with coverage:

```bash
pytest --cov=src --cov-report=html
```

### Monitoring & Debugging with Phoenix

AgriBuddy uses [Arize Phoenix](https://arize.com/phoenix/) for OpenTelemetry-based tracing and observability. Phoenix helps you monitor and debug the RAG pipeline by providing insights into:

- **LLM Calls**: Track all LLM inference requests, responses, and latency
- **Retrieval Operations**: View retrieved chunks, scores, and reranking results
- **Ingestion Workflows**: Monitor document processing pipeline performance
- **Query Performance**: Analyze query rewriting and retrieval quality
- **Error Tracking**: Identify bottlenecks and failures in the pipeline

![Phoenix Tracing UI](/docs/Traces_on_Phoenix_UI.png)

**Starting Phoenix:**

```bash
# Local development
phoenix serve
```

Phoenix UI will be available at http://localhost:6006

**What You Can Monitor:**

- **Prompt Traces**: View the exact prompts sent to the LLM along with generated responses
- **Latency Metrics**: Track response times for LLM calls, retrieval, and embedding generation
- **Retrieval Quality**: See which chunks were retrieved and their relevance scores
- **Pipeline Performance**: Identify slow components in the ingestion and query pipelines
- **Error Analysis**: Debug failed requests and understand error patterns

**Integration:**

The system automatically initializes Phoenix tracing on startup. If Phoenix is unavailable, the system gracefully falls back to a no-op tracer to ensure uninterrupted operation.

### Contributing

All contributions are welcome! Please see contributing guidelines for details.

---

## For Researchers

### Using AgriBuddy for Agricultural Research

AgriBuddy serves as a powerful research tool for agricultural scientists, students, and policy researchers:

- **Literature Review**: Quickly query agricultural handbooks and government documents
- **Policy Analysis**: Understand implementation details of agricultural schemes
- **Cross-Reference**: Find connections between different guidelines and practices
- **Data Extraction**: Extract specific information from large agricultural manuals
- **Knowledge Discovery**: Discover relationships between farming practices and outcomes

### Research Use Cases

- **Comparative Analysis**: Compare different farming schemes and their eligibility criteria
- **Impact Studies**: Research the coverage and reach of government agricultural programs
- **Best Practices**: Extract evidence-based farming techniques from official manuals
- **Training Material**: Develop training modules based on verified agricultural knowledge

### Accessing the Knowledge Base

The knowledge base can be accessed through:
1. **Web Interface**: For interactive queries and exploration
2. **API**: For programmatic access and batch processing
3. **Direct Database Queries**: For advanced analytics (requires database access)

### API Usage Example

```python
import requests

# Create a chat session
session = requests.post(
    "http://localhost:8000/chat/sessions",
    json={"user_id": "researcher_001", "title": "Natural Farming Study"}
).json()

# Ask a question
response = requests.post(
    f"http://localhost:8000/chat/sessions/{session['session_id']}/stream",
    json={"query": "What are the key principles of natural farming?"}
)

# Stream the response
for chunk in response.iter_lines():
    print(chunk.decode('utf-8'))
```

---

## Deployment

### Production Deployment

For production deployment, we recommend using Docker Compose with the following considerations:

**Quick Docker Setup:**

```bash
# Copy environment file
cp .env.docker .env

# Start all services
docker compose up -d

# Pull Ollama models (first time only)
docker compose exec ollama ollama pull qwen3:8b
docker compose exec ollama ollama pull qwen3-embedding:0.6b

# Run database migrations
docker compose exec backend alembic upgrade head
```

**Production Checklist:**
- ✅ Change default passwords in `.env`
- ✅ Configure proper resource limits in `compose.yml`
- ✅ Set up secrets management
- ✅ Enable HTTPS with a reverse proxy (nginx/traefik)
- ✅ Configure backup strategy for volumes
- ✅ Set up monitoring and alerting
- ✅ Enable API authentication
- ✅ Use managed PostgreSQL for production

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md) and [Best Practices for Production](docs/Best_practices_for_production.md).

### System Requirements

**Minimum Requirements:**
- CPU: 4 cores
- RAM: 16 GB (for local LLM inference)
- Disk: 20 GB free space
- OS: Linux, macOS, or Windows with WSL2

**Recommended for Production:**
- CPU: 8+ cores
- RAM: 32 GB
- Disk: 50+ GB SSD
- GPU: NVIDIA GPU (for faster Ollama inference, optional)

---

## System Architecture

![System Architecture](/docs/System_Design_and_Architecture_2.png)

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

---

## Project Structure

```
AgriBuddy/
 ├─ alembic.ini              # Database migration configuration
 ├─ alembic/                 # Database migration scripts
 │   ├─ env.py              # Alembic environment configuration
 │   └─ versions/           # Migration version files
 ├─ src/                     # Backend source code
 │   ├─ api/                # FastAPI routers
 │   │   └─ routers/       # API endpoint definitions
 │   ├─ generation/         # LLM response generation
 │   │   ├─ llm_client.py   # Ollama client wrapper
 │   │   ├─ generator.py   # Response generation logic
 │   │   └─ prompt_templates/  # LLM prompt templates
 │   ├─ ingestion/          # Document ingestion pipeline
 │   │   ├─ components/     # Parsing, chunking, embeddings
 │   │   ├─ tasks.py        # Celery task definitions
 │   │   ├─ watcher.py      # File system monitor
 │   │   └─ pipeline.py     # Ingestion orchestration
 │   ├─ retrieval/          # Retrieval services
 │   │   ├─ retrievers/     # Vector and hybrid retrievers
 │   │   ├─ query_processor.py  # Query rewriting logic
 │   │   └─ service.py      # Retrieval service layer
 │   ├─ services/           # Business logic services
 │   ├─ utils/              # Utility functions
 │   ├─ config.py           # Application configuration
 │   └─ main.py             # FastAPI application entry point
 ├─ frontend/                # Streamlit frontend
 │   ├─ app.py              # Streamlit application
 │   ├─ Dockerfile          # Frontend Docker image
 │   └─ README.md           # Frontend documentation
 ├─ data/                    # Data directory
 │   ├─ handbooks/          # PDF documents for ingestion
 │   ├─ long_handbooks/     # Large PDF documents
 │   └─ kb_sources.md       # Knowledge base sources
 ├─ tests/                   # Test files
 │   ├─ conversation/       # Conversation API tests
 │   ├─ generation/         # LLM generation tests
 │   └─ ingestion/          # Ingestion pipeline tests
 ├─ docs/                    # Documentation
 │   ├─ Key_design_decisions.md
 │   ├─ Set_up_instructions.md
 │   └─ Best_practices_for_production.md
 ├─ db/                      # Database utilities
 ├─ scripts/                 # Utility scripts
 ├─ requirements.txt         # Python dependencies
 ├─ pyproject.toml          # Project configuration
 ├─ compose.yml              # Docker Compose configuration
 ├─ Dockerfile               # Backend Docker image
 ├─ DEPLOYMENT.md           # Docker deployment guide
 ├─ System_Architecture_and_Design.md  # System architecture documentation
 └─ README.md               # This file
```

---

## API Endpoints

### Conversation API (`/chat`)

Manage chat sessions and message streaming.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/chat/sessions` | POST | Create a new chat session |
| `/chat/sessions` | GET | List all sessions for a user |
| `/chat/sessions/{id}/messages` | GET | Get all messages in a session |
| `/chat/sessions/{id}` | DELETE | Delete a session |
| `/chat/sessions/{id}/stream` | POST | Stream chat response |

**Example: Create a session**
```bash
curl -X POST http://localhost:8000/chat/sessions \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_123", "title": "Natural Farming Query"}'
```

**Example: Stream a response**
```bash
curl -X POST http://localhost:8000/chat/sessions/{session_id}/stream \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Jeevamrut?"}'
```

### Ingestion API (`/ingest`)

Manage document ingestion and vector database operations.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/ingest` | POST | Trigger document ingestion |
| `/ingest/status` | GET | Get ingestion system status |
| `/ingest/collection` | DELETE | Delete Weaviate collection (destructive) |

**Example: Trigger ingestion**
```bash
curl -X POST http://localhost:8000/ingest
```

**Example: Check status**
```bash
curl http://localhost:8000/ingest/status | jq
```

### Retrieval API (`/retrieve`)

Retrieve documents with vector or hybrid search.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/retrieve` | POST | Retrieve documents |

**Example: Retrieve documents**
```bash
curl -X POST http://localhost:8000/retrieve \
  -H "Content-Type: application/json" \
  -d '{"query": "organic farming methods", "retriever_type": "hybrid", "top_k": 5}'
```

### Health API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | System health check |

**Example: Health check**
```bash
curl http://localhost:8000/health | jq
```

### Interactive API Documentation

Once the backend is running, access the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Document Ingestion

### Adding Documents

Place your PDF documents in the `data/handbooks/` directory. The watchdog service will automatically detect new or modified files and trigger ingestion.

### Supported Document Types

- PDF documents (including scanned PDFs with OCR support)
- Documents with tables, headers, and structured layouts
- Multi-page documents with complex formatting

### Ingestion Process

1. **Detection**: Watchdog monitors `data/handbooks/` for file changes
2. **Queuing**: File events are pushed to Redis message broker
3. **Processing**: Celery workers process documents asynchronously
4. **Parsing**: Docling extracts text with layout awareness
5. **Chunking**: Documents are split into context-aware chunks
6. **Embedding**: Qwen3-Embedding generates vector representations
7. **Indexing**: Chunks are indexed in Weaviate with BM25 + HNSW
8. **Caching**: Results are cached for incremental updates

### Manual Ingestion

To trigger ingestion manually via API:

```bash
curl -X POST http://localhost:8000/ingest
```

### Monitoring Ingestion

View Celery worker logs:
```bash
# Local development
celery -A src.ingestion.tasks.celery_app inspect active

# Docker deployment
docker compose logs -f celery_worker
```

---

## Troubleshooting

### Common Issues

**Backend cannot connect to Ollama**
- Ensure Ollama is running: `ollama serve`
- Check that models are pulled: `ollama pull qwen3:8b`
- Verify `OLLAMA_BASE_URL` in `.env`

**Frontend cannot connect to backend**
- Ensure both services are running
- Check `BACKEND_URL` environment variable
- View logs: `docker compose logs frontend`

**Documents not being ingested**
- Check that watchdog is running
- Verify Redis is running: `redis-cli ping`
- Check Celery worker status
- Review watchdog logs

**Database connection errors**
- Verify PostgreSQL is running
- Check database credentials in `.env`
- Run migrations: `alembic upgrade head`

### Getting Help

- Check the [System Architecture and Design](System_Architecture_and_Design.md) for technical details
- Review [DEPLOYMENT.md](DEPLOYMENT.md) for deployment issues
- See [Key Design Decisions](docs/Key_design_decisions.md) for technology choices
- Open an issue on GitHub for bug reports or feature requests

---



## License

This project is licensed under the Apache 2.0 License - see the LICENSE file for details.

---

## Acknowledgments

- **Qwen3 Models** by Alibaba Cloud for the excellent LLM and embedding models
- **Docling** by IBM Research for advanced document parsing
- **Weaviate** for the powerful vector database
- **LlamaIndex** for the RAG orchestration framework
- **Ollama** for making local LLM inference accessible

---

## Contact

For questions, feedback, or collaboration opportunities, please open an issue on the project repository.

---

## How to Cite

If you use AgriBuddy in your research, project, or publication, please cite it as follows:

**BibTeX:**
```bibtex
@software{agribuddy2024,
  title = {AgriBuddy: AI-Powered Agricultural Knowledge Assistant},
  author = {Arora, Taaniya},
  year = {2026},
  url = {https://github.com/taaniyaarora/AgriBuddy},
  license = {Apache-2.0}
}
```

**APA:**
```
Arora, T. (2026). AgriBuddy: AI-Powered Agricultural Knowledge Assistant. GitHub Repository. https://github.com/taaniya/AgriBuddy
```

**Plain Text:**
```
AgriBuddy: AI-Powered Agricultural Knowledge Assistant by Taaniya Arora (2024).
Available at: https://github.com/taaniya/AgriBuddy
```

---

## Author

**Taaniya Arora**

AgriBuddy is developed and maintained by Taaniya Arora. For more information, visit the project repository or open an issue.
