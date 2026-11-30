# Containerized 2-Tier Incident Tracker (Flask + MySQL 8.4)

A multi-container DevOps project demonstrating service orchestration, internal DNS networking, persistent storage, health-checked startup dependencies, and secret isolation using **Docker** and **Docker Compose**.

---

## Architecture

```text
Client (Port 5000) ──► [ Web Container: Python Flask ] ──(Docker Internal DNS: db:3306)──► [ DB Container: MySQL 8.4 ]
                                                                                                   │
                                                                                                   ▼
                                                                                     [ Named Volume: mysql_data ]
```

### Key DevOps & Security Practices
* **Network Isolation:** Only the `web` service publishes port `5000` to the host. The `db` service exposes zero host ports and communicates strictly over Compose's private bridge network via internal DNS (`DB_HOST=db`).
* **Principle of Least Privilege:** Separates the MySQL `root` superuser (used exclusively for container health checks) from a scoped application user (`MYSQL_USER`) restricted to `devops_db`.
* **Health-Checked Orchestration:** Uses `mysqladmin ping` health checks combined with `depends_on: condition: service_healthy` so the Flask API waits until MySQL is fully initialized before accepting traffic.
* **Data Persistence:** Stores `/var/lib/mysql` inside a Docker-managed named volume (`mysql_data`) and bootstraps schema creation automatically via `/docker-entrypoint-initdb.d/init.sql`.
* **Optimized Image Layering:** Copies `requirements.txt` before application source code in `app/Dockerfile` to leverage Docker layer caching during rebuilds.

---

## Project Structure

```text
flask-db-project/
├── app/
│   ├── app.py              # Flask REST API (/ and /incidents endpoints)
│   ├── Dockerfile          # Multi-layer Python 3.13-slim container build
│   └── requirements.txt    # Pinned Flask & mysql-connector-python dependencies
├── compose.yaml            # Multi-container orchestration, healthchecks, and volumes
├── init.sql                # Automatic MySQL schema initialization on first boot
├── .gitignore              # Excludes .env credentials from version control
└── README.md
```

---

## Quick Start

### 1. Clone the Repository
```bash
git clone [https://github.com/utsavnandypro/flask-mysql-devops.git](https://github.com/utsavnandypro/flask-mysql-devops.git)
cd flask-mysql-devops
```

### 2. Configure Environment Variables
Create a `.env` file in the project root (ignored by Git):
```env
MYSQL_ROOT_PASSWORD=your_strong_root_password
MYSQL_DATABASE=devops_db
MYSQL_USER=devops_user
MYSQL_PASSWORD=your_strong_app_password
DB_HOST=db
```

### 3. Build and Launch the Stack
```bash
docker compose up --build -d
```

Verify both containers are running and `db` reports `(healthy)`:
```bash
docker compose ps
```

---

## API Usage & Verification

### Check Service Health
```bash
curl http://localhost:5000/
```
**Response:**
```json
{"message": "2-Tier Flask + MySQL Stack is Live!"}
```

### Log a New Incident (`POST /incidents`)
```bash
curl -X POST http://localhost:5000/incidents \
  -H "Content-Type: application/json" \
  -d '{"service": "nginx-node", "status": "restarted"}'
```

### Retrieve All Incidents (`GET /incidents`)
```bash
curl http://localhost:5000/incidents
```

### Verify Volume Persistence
Destroy both running containers, recreate them, and confirm stored records survive:
```bash
docker compose down
docker compose up -d
curl http://localhost:5000/incidents
```

---

## Cleanup

Stop and remove containers while preserving database records:
```bash
docker compose down
```

Stop containers and wipe all persisted database volumes:
```bash
docker compose down -v
```
