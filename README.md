# Set up

Dependencies:
- Python 3.11
- pgadmin4
- PostgreSQL
- Docker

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


Refer [Project setup](docs/Set_up_instructions.md) for instructions to set up this project in local.