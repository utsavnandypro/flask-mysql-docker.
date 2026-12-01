
# Docker & Multi-Tier Architecture Reference Note

## 1. Core Building Blocks (What Does What)

| Component / File | What It Is | What It Does |
| :--- | :--- | :--- |
| **`Dockerfile`** (no file extension) | Single-container blueprint | Builds **one** custom image step-by-step (`FROM` base OS -> `COPY requirements.txt` -> `RUN pip install` -> `COPY app.py` -> `CMD`). |
| **Docker Image** | Frozen, read-only template | Packaged snapshot of your code, runtime, and libraries created by `docker build`. |
| **Docker Container** | Live running process | Isolated instance launched from an image (`docker run` or `docker compose up`). |
| **`compose.yaml`** | Multi-container orchestrator | Connects multiple containers (`web` + `db`) on a private virtual network, maps ports, attaches persistent volumes, and controls startup order. |
| **Docker Hub** | Cloud image registry (`hub.docker.com`) | Website where Docker pulls official base images (`python`, `mysql`, `nginx`, `redis`) and where you push custom images for cloud deployment. |
| **Named Volume** (`mysql_data`) | Persistent storage outside containers | Keeps database records safe on disk even when containers are stopped or destroyed (`docker compose down`). |
| **`.env` + `.gitignore`** | Secret & config management | Stores passwords and hostnames outside code (`MYSQL_PASSWORD`, `DB_HOST`). Always add `.env` to `.gitignore` so secrets never reach GitHub. |
| **Nginx Reverse Proxy** | Public traffic gatekeeper | Sits in front of your backend containers (`8080:80`), forwarding requests internally (`proxy_pass http://app:5000;`) so Flask and databases never expose ports directly to the outside world. |

## 2. Key Dockerfile & Compose Concepts

- **`host="0.0.0.0"` (in Flask):** Forces Flask to listen on all network interfaces inside the container so traffic mapped from your host (`-p 5000:5000`) can reach it (`127.0.0.1` blocks external traffic).
- **Layer Caching (`COPY requirements.txt` before `COPY app.py`):** Docker caches unchanged layers—editing Python code rebuilds in under 1 second without re-downloading `pip` packages.
- **`DB_HOST=db`:** Inside Docker Compose, `localhost` points to the container itself. Compose's internal DNS resolves the service name (`db`) directly to the MySQL container's private IP.
- **`MYSQL_ROOT_PASSWORD` vs. `MYSQL_PASSWORD`:** Principle of Least Privilege—`root` is the super-admin for server maintenance/health checks, while `MYSQL_USER` (`devops_user`) only has access to `devops_db` for your application.
- **`healthcheck` + `depends_on: condition: service_healthy`:** Prevents Flask from crashing on startup by waiting until MySQL's `mysqladmin ping` confirms the database is initialized and ready for queries.

## 3. Essential Commands Cheat Sheet

| Goal | Command |
| :--- | :--- |
| **Build & start full stack in background** | `docker compose up --build -d` |
| **Check container status & health** | `docker compose ps` |
| **Watch live logs for one service** | `docker compose logs -f web` (or `db`) |
| **Open a MySQL shell inside the container** | `docker compose exec db mysql -u devops_user -p devops_db` |
| **Stop & remove containers (keep DB data)** | `docker compose down` |
| **Stop & wipe everything (including DB volume)** | `docker compose down -v` |


