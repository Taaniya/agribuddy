# Set up

Dependencies:
- Python 3.11
- pgadmin4
- PostgreSQL
- Docker


Refer [Project setup](docs/Set_up_instructions.md) for instructions to set up this project in local.

Once the set up is done, follow below steps -
1. Start Docker Desktop:
   * Open Docker Desktop from your Applications folder
   * Or run: open -a Docker

2. Launch the backend API:

```aiignore
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

3. Launch the Streamlit frontend (in a new terminal):

```aiignore
streamlit run frontend/app.py
```

The frontend will be available at http://localhost:8501

4. Start redis server in local
```aiignore
brew services start redis
```

5. Start celery from project root in local through CLI
```
celery -A src.ingestion.tasks.celery_app worker --loglevel=info
```

5. Start the file watcher from project root -
```aiignore
python -m src.ingestion.watcher
```
This is to detect filesystem changes and push tasks into a Redis queue processed by Celery

# Project structure
```
AgriBuddy/
 |-alembic.ini     # Created by Alembic initialization
 |-alembic/        # Created by Alembic initialization
    |-env.py       # Configuration file for database migrations
    |-versions/    # Directory for migration scripts
 |-models.py       # Database schemas / ORM models
 |-database.py     # Database engine setup
 |-main.py
 |-requirements.txt
 |-pyproject.toml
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