
Best Practices for Production Setups for using Docker compose 

* Use the canonical filename. Name your primary file `compose.yaml` rather than the legacy `docker-compose.yml`. According to the Docker Compose Documentation, `compose.yaml` is the preferred standard, though Docker still supports legacy filenames for backward compatibility. 
* Layer files for production overrides. Keep your base service definitions in `compose.yaml` and create a separate `compose.production.yaml` for production settings like `restart: always`, production image tags, and removing local code volume mounts. As outlined in the Docker Production Guide, you can merge and deploy them using `docker compose -f compose.yaml -f compose.production.yaml up -d`. 
* Protect your build context with `.dockerignore`. When compose.yaml sits in the project root, Docker sends the root directory to the daemon during image builds. Include a `.dockerignore` file at the root to exclude `.env`, .`git`, local logs, and cached dependencies so secrets are never baked into image layers. 
* Manage secrets outside version control. Keep a `.env`.example template in your repository so developers know which variables are needed, while adding `.env` and any local `compose.override.yaml` files to `.gitignore`. 
* Adjust for multi-repo microservices. If your services live in completely separate Git repositories, maintain a dedicated infrastructure or deployment repository with `compose.yaml` at its root that pulls pre-built container images from a registry rather than building from local source paths.
