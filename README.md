# InfraGuard

A beginner-friendly DevOps project demonstrating containerized microservices, Docker Compose orchestration, PostgreSQL integration, persistent storage, and service health checks.

## Project Overview

InfraGuard consists of three services:

- **web:** A Flask frontend that displays motivational quotes and provides a form for submitting new quotes.
- **quotes-api:** A Flask REST API that retrieves, stores, and serves quotes.
- **db:** A PostgreSQL database that stores quotes persistently.

Docker Compose orchestrates all three services and manages their networking and dependencies.

## Architecture

```mermaid
flowchart TD
    U[User's Browser]
    W[Web Container]
    A[Quotes API Container]
    D[(PostgreSQL Database)]
    V[Named Persistent Volume]

    U -->|HTTP :8081| W
    W -->|HTTP| A
    A -->|SQL| D
    D --> V
```

## Technologies

- Python 3.12
- Flask
- Requests
- PostgreSQL 18
- Psycopg
- Docker
- Docker Compose
- Docker Bridge Networking
- Git and GitHub

## Project Structure

```text
infraguard/
├── quotes-api/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── web/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Week 2: Docker Compose Orchestration

### Environment Configuration

The application uses environment variables to configure PostgreSQL and the API connection.

Create your local environment file from the example:

```powershell
Copy-Item .env.example .env
```

Update `.env` with your own database credentials and matching connection URL.

Example structure:

```env
POSTGRES_DB=infraguard
POSTGRES_USER=infraguard_user
POSTGRES_PASSWORD=your_secure_password
DATABASE_URL=postgresql://infraguard_user:your_secure_password@db:5432/infraguard
```

**Security:** Never commit `.env` or expose real database credentials. The `.env` file is excluded through `.gitignore`. Use `.env.example` to document required variables without sharing secrets.

### Start the Application

From the project root, run:

```powershell
docker compose -p infraguard-week2 up --build -d
```

This starts:

| Service | Purpose | Access |
|---|---|---|
| web | Frontend | http://localhost:8081 |
| quotes-api | REST API | Internal port 5000 |
| db | PostgreSQL | Internal port 5432 |

The API waits for PostgreSQL to pass its health check before starting.

### Verify Services

Check the Compose services:

```powershell
docker compose -p infraguard-week2 ps
```

Check the web health endpoint:

```powershell
Invoke-RestMethod http://127.0.0.1:8081/health
```

Check the API health endpoint from inside its container:

```powershell
docker compose -p infraguard-week2 exec -T quotes-api python -c "import urllib.request; print(urllib.request.urlopen('http://localhost:5000/health').read().decode())"
```

### API Endpoints

| Service | Endpoint | Method | Purpose |
|---|---|---|---|
| Quotes API | `/quote` | GET | Returns a random quote from PostgreSQL |
| Quotes API | `/quote` | POST | Saves a new quote |
| Quotes API | `/health` | GET | Checks API and database connectivity |
| Web | `/` | GET | Displays a quote and submission form |
| Web | `/submit` | POST | Submits a quote through the API |
| Web | `/health` | GET | Checks web service health |

Example API submission:

```json
{
  "quote": "Great things are built one step at a time.",
  "author": "InfraGuard Tester"
}
```

### Database and Persistent Storage

PostgreSQL stores quotes in a `quotes` table.

The API automatically creates the table and seeds five default quotes when the database is empty.

Inspect stored quotes:

```powershell
docker compose -p infraguard-week2 exec -T db psql -U infraguard_user -d infraguard -c "SELECT id, quote, author FROM quotes;"
```

Check the number of stored quotes:

```powershell
docker compose -p infraguard-week2 exec -T db psql -U infraguard_user -d infraguard -c "SELECT COUNT(*) FROM quotes;"
```

Docker Compose uses a named volume called `infraguard_week2_postgres_data` to preserve database data.

### Test Data Persistence

Stop the Week 2 services:

```powershell
docker compose -p infraguard-week2 down
```

Start them again:

```powershell
docker compose -p infraguard-week2 up -d
```

Check that previously submitted quotes still exist in PostgreSQL.

**Important:** Do not use `docker compose down -v` when testing persistence, because that removes the named volume.

### Stop the Application

```powershell
docker compose -p infraguard-week2 down
```

This stops and removes the Week 2 containers and network without deleting the persistent database volume.

## Week 1: Standalone Docker Implementation

The original Week 1 implementation demonstrated two independent Flask services communicating over a custom Docker bridge network.

Build the original images:

```powershell
docker build -t infraguard-quotes-api ./quotes-api
docker build -t infraguard-web ./web
```

Create the network if it does not already exist:

```powershell
docker network create infraguard
```

Run the API:

```powershell
docker run -d --name quotes-api --network infraguard -p 5000:5000 infraguard-quotes-api
```

Run the web service:

```powershell
docker run -d --name web --network infraguard -p 8080:8080 -e QUOTES_URL=http://quotes-api:5000/quote infraguard-web
```

These standalone instructions describe the original Week 1 setup. Use the Docker Compose instructions above for the current Week 2 application.

## Docker Networking

Docker Compose creates an internal network for the services.

The web container communicates with the API using its service name:

`http://quotes-api:5000`

The API connects to PostgreSQL using the database service name:

`db:5432`

Docker's internal DNS resolves these service names, allowing communication without exposing internal service ports to the host.

## Learning Outcomes

### Week 1

- Built two independent Flask microservices.
- Created separate Dockerfiles and images.
- Connected services using HTTP.
- Configured a custom Docker bridge network.
- Verified container-to-container communication.

### Week 2

- Orchestrated multiple services using Docker Compose.
- Integrated PostgreSQL with a Flask REST API.
- Implemented database-backed quote retrieval and submission.
- Added automatic database initialization and seed data.
- Configured persistent named volumes.
- Implemented database health checks and service dependencies.
- Used environment variables to protect database credentials.
- Verified data persistence across container restarts.

## Project Status

- Week 1: Core implementation and Docker integration completed.
- Week 2: Docker Compose orchestration, PostgreSQL integration, quote submission, health checks, and persistence tested successfully.