# Project Set up 

## Database Postgres

1. Install PostgreSQL
```
brew install postgresql@16
```
2. Start PostgresDB service. It will keep running in the background
```
brew services start postgresql@16
```
3. List DB users through CLI
```
# Open terminal and login 
psql postgres

# List users
\du
```

4. Set up password for pgAdmin / Alembic

Note: When you install PostgreSQL on a Mac via Homebrew, it initializes the database cluster using your **Macbook profile username** as the default master superuser instead of `postgres` [local]. This is perfectly normal behavior.
Your current username acts exactly like the administrative `postgres` user. You can use it for your entire project setup.

Because Homebrew installations allow passwordless access inside the terminal, you must explicitly assign a password to your current user profile so that external tools like **pgAdmin** and **Alembic** can log in securely.

```
# Enter below command in PostgreSQL CLI
ALTER USER your_mac_username WITH PASSWORD 'your_secure_password';
```

4. Install pgadmin 
```
brew install --cask pgadmin4
```
5. Register your connection string on pgAdmin
* Open pgAdmin. When registering your server in pgAdmin, fill out the connection tab using these credentials:
* Host name/address: localhost 
* Port: 5432 
* Maintenance database: postgres 
* Username: `your_mac_username`
* Password: The password you just set in Step 1

6. Create DB through pgAdmin interface

* Create the Database
  * Open pgAdmin and connect to your local server. 
  * Right-click on Databases → Create → Database... 
  * In the Database field, type: `agribuddy_dev` (for development env) 
  * Leave the Owner dropdown set to your Mac profile username (default). 
  * Click Save.

* Configure your connection string in `alembic.ini` & `database.py`
```
sqlalchemy.url = "postgresql://[USER]:[PASSWORD]@[HOST]:[PORT]/[DATABASE_NAME]"
```
E.g.,
agribuddy_dev

7. Come out of Postgres CLI and enter below command in terminal
```
alembic init alembic
```

8.Generate and Run the First Migration

Since PostgreSQL needs extensions enabled before tables can use them, your first script should explicitly instantiate uuid-ossp.

* Generate an empty migration skeleton
```
alembic revision -m "init_extensions"
```

9. Open the newly created file inside alembic/versions/xxxx_init_extensions.py and modify its upgrade function
```
def upgrade() -> None:
    # Enable extensions manually before running model definitions
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";')

def downgrade() -> None:
    op.execute('DROP EXTENSION IF EXISTS "uuid-ossp";')
```

10. Execute the extension migration to prepare the database
```
alembic upgrade head
```

11. Now, let Alembic auto-generate your model tables cleanly:
```
alembic revision --autogenerate -m "create_chatbot_tables"
```

12. Push the changes permanently to your live database instance:
```
alembic upgrade head

```

## Set up Embedding and LLM service

1. Install [Ollama](https://ollama.com/download)
* Mac / Linux
```
curl -fsSL https://ollama.com/install.sh | sh
```

* Windows / Powershell
```
irm https://ollama.com/install.ps1 | iex
```

2. Download the [qwen3:8b](https://ollama.com/library/qwen3:8b) model, optimized for 4-bit local execution, from Ollama's online model registry into local machine
```
ollama pull qwen3:8b
```

* By default, Ollama pulls the Optimized Variant: 4-bit quantized (Q4_K_M) GGUF file, roughly 4.8 GB in size.(Quantization compresses the model size so it runs efficiently without exhausting your local machine's RAM. 
* Caches the Model Locally: It saves the model files inside your local directory (~/.ollama/models/). Once downloaded, you never need an internet connection to run this model again.

3. Download the [Qwen-3 Embedding-0.6B Model](https://ollama.com/library/qwen3-embedding) 
```aiignore
ollama pull qwen3-embedding:0.6b

```

4. Start the Ollama server daemon manually by running below command in terminal or launch the application manually from installed applications in your local machine.

```
ollama serve
```

5. Test by querying local server with below request

Testing Embedding model -
```
curl http://localhost:11434/api/embed -d '{
  "model": "qwen3-embedding:0.6b",
  "input": "Sample document text to embed"
}'

```

Testing LLM -
```
curl http://localhost:11434/api/generate -d '{
  "model": "qwen3:8b",
  "prompt": "what is Ollama?",
  "stream": false
}'
```


## Set up Docker
References - 
* https://docs.docker.com/get-started/get-docker/
* [Steps to install Docker for Mac](https://docs.docker.com/desktop/setup/install/mac-install/)

## Set up Weaviate

Run below command to start Weaviate instance inside docker container
```
docker compose -f compose.yml up -d
```
Reference -
* https://docs.weaviate.io/weaviate/quickstart/local

## Set up Redis
Install using Homebrew on Mac

```
brew install redis
```

Start the server: Run Redis in the background so it automatically starts when you log in.
```aiignore
brew services start redis
```

Verify the connection: Test that the server is running on the default port (6379) by pinging it via the CLI:
```
redis-cli ping
```
To stop the background service:
```
brew services stop redis
```

