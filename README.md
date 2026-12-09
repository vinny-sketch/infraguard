# InfraGuard

A beginner-friendly DevOps project demonstrating containerized microservices, Docker images, and custom Docker networking.

## Project Overview

InfraGuard consists of two independent Python Flask services:

- **quotes-api:** Provides random motivational quotes through a REST API.
- **web:** Displays quotes retrieved from quotes-api.

The web service uses the `QUOTES_URL` environment variable to locate the API.

## Architecture

```mermaid
flowchart TD
    U[User's Browser]
    W[Web Container - Port 8080]
    A[Quotes API Container - Port 5000]
    N[Docker Network: infraguard]

    U --> W
    W -->|HTTP: quotes-api:5000/quote| N
    N --> A
```

## Technologies

- Python 3.12
- Flask
- Requests
- Docker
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
└── README.md
```

## API Endpoints

| Service | Endpoint | Purpose |
|---|---|---|
| Quotes API | `/quote` | Returns a random quote |
| Quotes API | `/health` | Checks API health |
| Web | `/` | Displays a motivational quote |
| Web | `/health` | Checks web service health |

## Build Docker Images

Run these commands from the project root:

```powershell
docker build -t infraguard-quotes-api ./quotes-api
docker build -t infraguard-web ./web
```

## Create the Docker Network

```powershell
docker network create infraguard
```

If the network already exists, reuse it rather than creating another one.

## Run the Containers

Start the quotes API:

```powershell
docker run -d --name quotes-api --network infraguard -p 5000:5000 infraguard-quotes-api
```

Start the web service:

```powershell
docker run -d --name web --network infraguard -p 8080:8080 -e QUOTES_URL=http://quotes-api:5000/quote infraguard-web
```

## Test the Application

Open the website:

http://localhost:8080

Test the API:

```powershell
Invoke-RestMethod http://127.0.0.1:5000/quote
Invoke-RestMethod http://127.0.0.1:5000/health
```

Test the web service:

```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
```

Verify container-to-container communication:

```powershell
docker exec web python -c "import requests; print(requests.get('http://quotes-api:5000/health', timeout=5).json())"
```

Check running containers:

```powershell
docker ps
```

## Docker Networking

Both containers connect to a user-defined bridge network named `infraguard`.

Docker's internal DNS allows the web container to reach the API using its container name:

`http://quotes-api:5000/quote`

This avoids using localhost for communication between containers.

## Week 1 Learning Outcomes

- Built two independent Flask services.
- Connected services using HTTP and an environment variable.
- Created Dockerfiles for both services.
- Built separate Docker images.
- Created a custom Docker bridge network.
- Ran both services in independent containers.
- Verified communication through Docker's internal DNS.

## Project Status

Week 1 core implementation and Docker integration tests completed.
