# Set up

Dependencies:
- Python 3.11
- pgadmin4
- PostgreSQL



```
brew install --cask pgadmin4
brew install postgresql@16
```



# Directory structure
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


# Steps to set up PostgresDB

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

