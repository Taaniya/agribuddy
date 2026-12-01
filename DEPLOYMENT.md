# AgriBuddy Docker Deployment Guide

This guide explains how to deploy AgriBuddy using Docker Compose on any machine or environment.

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- At least 8GB RAM available (Ollama requires additional memory)
- 15GB free disk space

## Quick Start

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd AgriBuddy
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.docker .env
   # Edit .env to change passwords and configurations as needed
   ```

3. **Start all services:**
   ```bash
   docker compose up -d
   ```

4. **Pull Ollama models (first time only):**
   ```bash
   docker compose exec ollama ollama pull qwen3:8b
   docker compose exec ollama ollama pull qwen3-embedding:0.6b
   ```

5. **Check service status:**
   ```bash
   docker compose ps
   ```

6. **Access the application:**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Services

The Docker Compose setup includes the following services:

| Service | Port | Description |
|---------|------|-------------|
| postgres | 5432 | PostgreSQL database |
| redis | 6379 | Redis for Celery task queue |
| weaviate | 8080, 50051 | Vector database for embeddings |
| ollama | 11434 | LLM and embedding service |
| backend | 8000 | FastAPI backend service |
| frontend | 8501 | Streamlit frontend interface |
| celery_worker | - | Celery worker for async tasks |
| celery_beat | - | Celery beat for scheduled tasks |
| watchdog | - | File system watcher for auto-ingestion |

## Configuration

### Environment Variables

Key environment variables in `.env`:

- **POSTGRES_USER/POSTGRES_PASSWORD**: PostgreSQL credentials (change these in production)
- **OLLAMA_BASE_URL**: URL to your Ollama instance
- **OLLAMA_LLM_MODEL**: LLM model to use (default: qwen3:8b)
- **OLLAMA_EMBED_MODEL**: Embedding model (default: qwen3-embedding:0.6b)

### Using External Ollama

If you prefer to use an external Ollama instance instead of running it in Docker:

1. Comment out the `ollama` service in `compose.yml`
2. Comment out the `ollama_data` volume
3. Change `OLLAMA_BASE_URL` in `.env` to `http://host.docker.internal:11434`
4. Restart the services:
   ```bash
   docker compose down
   docker compose up -d
   ```

### GPU Support for Ollama

If you have an NVIDIA GPU and want to use it for Ollama:

1. Install nvidia-docker2
2. Uncomment the GPU configuration in the `ollama` service in `compose.yml`
3. Restart the services

## Data Persistence

The following volumes are created for data persistence:

- `postgres_data`: PostgreSQL database data
- `redis_data`: Redis data
- `weaviate_data`: Weaviate vector database data
- `backend_cache`: Application cache
- `ollama_data`: Ollama model storage

To backup data:
```bash
docker compose run --rm postgres pg_dump -U agribuddy agribuddy > backup.sql
```

To restore data:
```bash
cat backup.sql | docker compose exec -T postgres psql -U agribuddy agribuddy
```

## Running Database Migrations

After starting the services, run Alembic migrations:

```bash
docker compose exec backend alembic upgrade head
```

## Ingesting Documents

Place your PDF documents in the `data/handbooks/` directory before starting the services. They will be mounted into the backend container.

### Automatic Ingestion (Watchdog)

The watchdog service monitors the `data/handbooks/` directory and automatically triggers ingestion when new or modified PDF files are detected. No manual action required - just add your documents and they will be processed automatically.

### Manual Ingestion via API

To trigger ingestion manually:
```bash
curl -X POST http://localhost:8000/ingestion/documents \
  -H "Content-Type: application/json" \
  -d '{"file_path": "/app/data/handbooks/your-document.pdf"}'
```

### Monitor Celery Tasks

View active Celery tasks:
```bash
docker compose exec celery_worker celery -A src.ingestion.tasks.celery_app inspect active
```

View Celery worker logs:
```bash
docker compose logs -f celery_worker
```

## Monitoring Logs

View logs for all services:
```bash
docker compose logs -f
```

View logs for a specific service:
```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f celery_worker
docker compose logs -f watchdog
docker compose logs -f ollama
docker compose logs -f postgres
```

## Stopping Services

Stop all services:
```bash
docker compose down
```

Stop services and remove volumes (deletes all data):
```bash
docker compose down -v
```

## Troubleshooting

### Services not starting

Check service health:
```bash
docker compose ps
```

View logs for the failing service:
```bash
docker compose logs <service-name>
```

### Backend cannot connect to Ollama

- Ensure Ollama is running on your host machine
- Check that `host.docker.internal` resolves correctly (works on Docker Desktop for Mac/Windows)
- On Linux, you may need to add `--add-host=host.docker.internal:host-gateway` to the backend service

### Frontend cannot connect to backend

- Ensure both services are running: `docker compose ps`
- Check the `BACKEND_URL` environment variable in the frontend service
- View frontend logs: `docker compose logs frontend`

### Database connection issues

- Check PostgreSQL is healthy: `docker compose ps postgres`
- Verify database credentials in `.env`
- View PostgreSQL logs: `docker compose logs postgres`

## Production Deployment

For production deployment:

1. **Change default passwords** in `.env`
2. **Use secrets management** instead of environment variables
3. **Enable HTTPS** using a reverse proxy (nginx, traefik)
4. **Set up proper logging** and monitoring
5. **Configure resource limits** in `compose.yml`
6. **Use a production-grade database** (managed PostgreSQL)
7. **Enable authentication** for the API
8. **Set up backups** for all volumes

Example resource limits:
```yaml
backend:
  deploy:
    resources:
      limits:
        cpus: '2'
        memory: 4G
      reservations:
        cpus: '1'
        memory: 2G
```

## Updating the Application

To update the application after code changes:

```bash
docker compose down
docker compose build --no-cache
docker compose up -d
```

For a zero-downtime deployment, consider using rolling updates or a production orchestration tool like Kubernetes.
