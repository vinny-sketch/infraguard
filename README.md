# InfraGuard

A beginner-friendly DevOps and Infrastructure as Code (IaC) project demonstrating containerized microservices, Docker networking, Docker Compose orchestration, Nginx reverse proxying, PostgreSQL persistence, health checks, graceful service failure handling, and Terraform-managed infrastructure.

## Project Overview

InfraGuard is developed incrementally across four weeks:

- **Week 1:** Build and run independent Flask microservices using Docker.
- **Week 2:** Orchestrate the application services using Docker Compose and integrate PostgreSQL persistence.
- **Week 3:** Introduce Nginx as a reverse proxy and single public entry point, with health checks and graceful failure handling.
- **Week 4:** Manage a separate Docker-based application environment using Terraform.

The application consists of three main services:

- **web:** A Flask frontend that displays motivational quotes and provides a form for submitting new quotes.
- **quotes-api:** A Flask REST API that retrieves, stores, and serves quotes.
- **db:** A PostgreSQL database that stores quotes persistently.

Each week builds on the previous learning objectives while keeping its deployment environment and resources separate where appropriate.

## Technologies

- Python 3.12
- Flask
- Requests
- PostgreSQL 18
- Psycopg
- Docker
- Docker Compose
- Docker Bridge Networking
- Nginx Reverse Proxy
- Terraform
- Terraform Docker Provider
- Infrastructure as Code (IaC)
- Git and GitHub
- PowerShell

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
├── nginx/
│   └── nginx.conf
├── infra/
│   ├── main.tf
│   ├── variables.tf
│   ├── images.tf
│   ├── containers.tf
│   └── .terraform.lock.hcl
├── docker-compose.yml
├── docker-compose.week3.yml
├── .env.example
├── .gitignore
└── README.md
```

Terraform-generated local files, including `.terraform/`, Terraform state, plan files, and local variable files, are intentionally excluded from version control.

---

# Week 1: Standalone Docker Implementation

The original Week 1 implementation demonstrated two independent Flask services communicating over a custom Docker bridge network.

### Build the Docker Images

Run these commands from the project root:

```powershell
docker build -t infraguard-quotes-api ./quotes-api
docker build -t infraguard-web ./web
```

### Create the Docker Network

```powershell
docker network create infraguard
```

If the network already exists, Docker will report that it cannot create a duplicate network.

### Run the API

```powershell
docker run -d --name quotes-api --network infraguard -p 5000:5000 infraguard-quotes-api
```

### Run the Web Service

```powershell
docker run -d --name web --network infraguard -p 8080:8080 -e QUOTES_URL=http://quotes-api:5000/quote infraguard-web
```

These standalone instructions describe the original Week 1 setup. Use the Docker Compose instructions for the later application environments.

---

# Week 2: Docker Compose Orchestration

Week 2 introduces Docker Compose to manage the web frontend, Quotes API, and PostgreSQL database.

## Week 2 Architecture

```mermaid
flowchart TD
    U[User's Browser]
    W[Web Container]
    A[Quotes API Container]
    D[(PostgreSQL Database)]
    V[Week 2 Persistent Volume]

    U -->|HTTP :8081| W
    W -->|HTTP| A
    A -->|SQL| D
    D --> V
```

## Environment Configuration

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

## Start the Application

From the project root:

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

## Verify Services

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

## API Endpoints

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

## Database and Persistent Storage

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

## Test Data Persistence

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

## Stop the Application

```powershell
docker compose -p infraguard-week2 down
```

This stops and removes the Week 2 containers and network without deleting the persistent database volume.

---

# Week 3: Nginx Gateway and Failure Handling

Week 3 introduces Nginx as a reverse proxy and the single public entry point for the application.

## Week 3 Architecture

```mermaid
flowchart TD
    U[User Browser]
    N[Nginx Gateway :8082]
    W[Web Container :8080]
    A[Quotes API :5000]
    D[(PostgreSQL)]
    V[Week 3 Persistent Volume]

    U --> N
    N -->|/| W
    N -->|/api/| A
    W -->|Internal HTTP| A
    A --> D
    D --> V
```

## Gateway Routing

Nginx routes incoming requests to the appropriate internal service:

| Public route | Destination |
|---|---|
| `/` | Web frontend |
| `/api/quote` | Quotes API `/quote` |
| `/api/health` | Quotes API `/health` |

Only Nginx publishes a host port. The web and Quotes API containers are accessible through the internal Docker network.

The Week 3 local gateway is available at:

`http://localhost:8082`

Port 8082 is used because port 8080 was already occupied by another local Docker service.

## Starting Week 3

Build and start the Week 3 environment:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml up --build -d
```

Check the services:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml ps
```

Open the application:

`http://localhost:8082`

## Health Checks and Restart Policies

The Week 3 configuration includes:

- PostgreSQL health checks using `pg_isready`.
- Web application health checks through `/health`.
- Quotes API health checks through `/health`.
- `restart: unless-stopped` for the application services and database.

## Graceful Failure Handling

The web frontend retrieves quotes through the Nginx `/api/` route.

If the Quotes API becomes unavailable:

- The homepage remains accessible.
- The frontend request uses a four-second timeout.
- The browser displays a friendly fallback message:

  **Quotes are unavailable right now. Please try again shortly.**

- The application does not expose a raw backend exception to the user.
- Restarting the API restores normal quote retrieval.

## API Error Handling

The Quotes API returns structured JSON responses:

| Situation | HTTP status |
|---|---:|
| Successful quote retrieval | 200 |
| Successful quote submission | 201 |
| Empty or invalid quote | 400 |
| Database operation failure | 500 |
| Database health check failure | 503 |

Database operation failures return:

```json
{
  "error": "Database operation failed"
}
```

## Failure and Recovery Tests

Stop only the Week 3 Quotes API:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml stop quotes-api
```

Verify that the homepage remains available:

```powershell
Invoke-WebRequest http://localhost:8082/
```

Test the API gateway while the API is stopped:

```powershell
try {
    Invoke-WebRequest http://localhost:8082/api/quote
} catch {
    Write-Host "Gateway response: $([int]$_.Exception.Response.StatusCode)"
}
```

Restart the API:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml start quotes-api
```

Check recovery:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml ps
Invoke-RestMethod http://localhost:8082/api/quote
```

Test empty quote validation:

```powershell
$body = @{
    quote = ""
    author = "Test User"
} | ConvertTo-Json -Compress

try {
    Invoke-WebRequest `
        -Uri "http://localhost:8082/api/quote" `
        -Method POST `
        -ContentType "application/json" `
        -Body $body
} catch {
    Write-Host "HTTP status: $([int]$_.Exception.Response.StatusCode)"
    $_.ErrorDetails.Message
}
```

## Database Isolation

Week 3 uses its own persistent volume:

`infraguard_week3_postgres_data`

This is separate from the Week 2 volume:

`infraguard_week2_postgres_data`

The two environments can therefore be operated independently.

To stop the Week 3 environment without deleting its persistent data:

```powershell
docker compose -p infraguard-week3 -f docker-compose.week3.yml down
```

---

# Week 4: Terraform Infrastructure as Code

Week 4 introduces Terraform to provision and manage a separate Docker-based InfraGuard environment.

Instead of manually creating the Docker network, containers, images, and persistent storage, Terraform describes these resources as configuration files.

The Terraform Docker Provider manages the Docker resources declared in the infrastructure configuration.

## Week 4 Architecture

```mermaid
flowchart TD
    U[User Browser]
    N[Nginx Gateway :8083]
    W[Web Container]
    A[Quotes API Container]
    D[(PostgreSQL 18)]
    V[Terraform-managed Persistent Volume]
    NET[Terraform-managed Docker Network]

    U -->|HTTP| N
    N -->|Frontend traffic| W
    N -->|/api/ traffic| A
    W -->|HTTP| A
    A -->|SQL| D
    D --> V

    N --- NET
    W --- NET
    A --- NET
    D --- NET
```

## Terraform Infrastructure

The Week 4 Terraform configuration is located in the `infra/` directory.

| File | Responsibility |
|---|---|
| `main.tf` | Terraform and Docker provider configuration, Docker network |
| `variables.tf` | Input variables and defaults |
| `images.tf` | Docker images and PostgreSQL persistent volume |
| `containers.tf` | PostgreSQL, API, web, and Nginx containers |
| `.terraform.lock.hcl` | Locks the selected provider version and checksums |

The configuration uses:

- Terraform version `>= 1.5.0`.
- Docker Provider `kreuzwerker/docker`, version constraint `~> 4.7`.
- Docker Desktop through its Windows named pipe.
- PostgreSQL 18.
- Nginx `1.27-alpine`.
- A dedicated Docker network.
- A dedicated PostgreSQL persistent volume.

## Week 4 Resources

| Resource | Name or configuration |
|---|---|
| Docker network | `infraguard-terraform-week4` |
| PostgreSQL container | `infraguard-week4-postgres` |
| Quotes API container | `infraguard-week4-quotes-api` |
| Web container | `infraguard-week4-web` |
| Nginx container | `infraguard-week4-nginx` |
| PostgreSQL volume | `infraguard_terraform_week4_postgres_data` |
| PostgreSQL image | `postgres:18` |
| Nginx image | `nginx:1.27-alpine` |
| Host application port | `8083` |

The Week 4 environment is separate from the Week 2 and Week 3 Compose environments.

## Prerequisites

Install and configure:

1. Windows 11 or another supported operating system.
2. Docker Desktop.
3. Terraform 1.5.0 or later.
4. Git.

Verify the installations:

```powershell
docker --version
docker compose version
terraform version
git --version
```

Ensure Docker Desktop is running before executing Terraform commands.

## Configure Terraform Variables

The Week 4 configuration uses these input variables:

| Variable | Default | Purpose |
|---|---|---|
| `app_port` | `8083` | Host port for Nginx |
| `api_image` | `infraguard-week4-quotes-api:local` | Quotes API image |
| `web_image` | `infraguard-week4-web:local` | Web image |
| `postgres_image` | `postgres:18` | PostgreSQL image |
| `nginx_image` | `nginx:1.27-alpine` | Nginx image |
| `db_name` | `infraguard` | PostgreSQL database |
| `db_user` | `infraguard` | PostgreSQL user |
| `db_password` | No default | PostgreSQL password; sensitive variable |

Provide the database password locally through the `TF_VAR_db_password` environment variable. Do not put real credentials in source code, Git commits, or shared screenshots.

Example PowerShell session:

```powershell
$securePassword = Read-Host "Enter the Week 4 database password" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($securePassword)

try {
    $env:TF_VAR_db_password = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
}
finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
    Remove-Variable securePassword, ptr
}
```

The environment variable is available to Terraform in the current PowerShell session. It is still a plaintext process environment value, so use this method only on a trusted local machine.

After Terraform operations, clear the variable:

```powershell
Remove-Item Env:TF_VAR_db_password -ErrorAction SilentlyContinue
```

**Important security note:** Terraform's `sensitive = true` setting hides sensitive values in normal CLI output. It does not encrypt Terraform state. Protect local state files and backups, and never commit or share unredacted state.

## Initialize Terraform

Move into the infrastructure directory:

```powershell
Set-Location .\infra
```

Initialize the Terraform working directory:

```powershell
terraform init
```

This downloads the required provider and prepares the local Terraform environment.

## Validate the Configuration

```powershell
terraform validate
```

Terraform should report that the configuration is valid.

## Review the Execution Plan

```powershell
terraform plan
```

Review the plan carefully before approving infrastructure changes.

Pay particular attention to:

- Resources Terraform intends to create.
- Resources Terraform intends to update.
- Resources Terraform intends to destroy.
- Docker container names and port mappings.
- Persistent volume configuration.
- Database credentials and environment variables.

Do not approve an unexpected replacement or destruction of an existing resource.

## Apply Infrastructure Changes

Only after reviewing and approving the plan:

```powershell
terraform apply
```

Terraform will request confirmation before applying the planned changes.

**Important:** A fresh clone does not contain the original local Terraform state. Do not blindly run `terraform apply` against an existing Docker environment from a fresh checkout. First establish the correct state ownership or use a separately named environment. Never overwrite or delete existing state to force an apply.

## Access the Week 4 Application

The Week 4 Nginx gateway is exposed locally at:

`http://localhost:8083`

The gateway routes traffic to the internal application services.

| Endpoint | Purpose |
|---|---|
| `http://localhost:8083` | Web frontend |
| `http://localhost:8083/api/quote` | Quotes API |
| `http://localhost:8083/api/health` | API and database health |

Only Nginx publishes a host port. The web and Quotes API containers communicate over the internal Docker network.

## Verify the Week 4 Containers

Check the running containers:

```powershell
docker ps --filter "name=infraguard-week4"
```

Inspect the Terraform-managed network:

```powershell
docker network inspect infraguard-terraform-week4
```

Inspect the persistent volume:

```powershell
docker volume inspect infraguard_terraform_week4_postgres_data
```

## Verify the Application

Check the frontend:

```powershell
Invoke-WebRequest http://localhost:8083/
```

Check API health:

```powershell
Invoke-RestMethod http://localhost:8083/api/health
```

Expected health response:

```json
{
  "database": "connected",
  "service": "quotes-api",
  "status": "healthy"
}
```

Retrieve a quote:

```powershell
Invoke-RestMethod http://localhost:8083/api/quote
```

## Verify PostgreSQL Persistence

The Week 4 PostgreSQL container uses a dedicated named Docker volume.

The persistence test verifies that database records remain available after the PostgreSQL container is restarted.

Restart the database container:

```powershell
docker restart infraguard-week4-postgres
```

Check the container:

```powershell
docker ps --filter "name=infraguard-week4-postgres"
```

Check API health after recovery:

```powershell
Invoke-RestMethod http://localhost:8083/api/health
```

Previously stored quote records should remain available because the database uses persistent storage.

## Terraform and Data Safety

Terraform manages real Docker resources. Its actions can affect running containers and persistent data.

Follow these precautions:

- Review every Terraform plan before applying.
- Do not run `terraform destroy` as a routine way to stop the application.
- Do not manually delete Terraform-managed containers, networks, or volumes.
- Protect Terraform state files and backups.
- Do not commit `.terraform/`, state files, plan files, or real `.tfvars` files.
- Do not expose database passwords in logs, screenshots, or GitHub.
- Keep the Week 2, Week 3, and Week 4 environments separate.

Deleting a persistent volume can permanently remove its PostgreSQL data.

## Week 4 Outcome

- Introduced Infrastructure as Code using Terraform.
- Configured the Terraform Docker Provider.
- Defined Docker infrastructure using reusable Terraform files.
- Managed a dedicated Docker network.
- Managed application and database containers.
- Configured PostgreSQL persistent storage.
- Exposed the application through an Nginx gateway.
- Verified application and database health.
- Verified PostgreSQL data persistence across a container restart.

---

# Docker Networking

Docker provides internal networking between the InfraGuard services.

The web container communicates with the Quotes API using its service or container network address.

The API connects to PostgreSQL using the database service or container network address.

For example, the Week 2 Compose environment uses:

```text
http://quotes-api:5000
db:5432
```

The Week 3 and Week 4 environments use their respective internal Docker networks.

Docker's internal DNS resolves container and service names, allowing communication without publishing every service port to the host.

# Learning Outcomes

## Week 1

- Built independent Flask microservices.
- Created separate Dockerfiles and images.
- Connected services using HTTP.
- Configured a custom Docker bridge network.
- Verified container-to-container communication.

## Week 2

- Orchestrated multiple services using Docker Compose.
- Integrated PostgreSQL with a Flask REST API.
- Implemented database-backed quote retrieval and submission.
- Added automatic database initialization and seed data.
- Configured persistent named volumes.
- Implemented database health checks and service dependencies.
- Used environment variables for database configuration.
- Verified data persistence across container restarts.

## Week 3

- Configured Nginx as a reverse proxy.
- Established a single public gateway entry point.
- Kept internal application services off published host ports.
- Configured health checks and restart policies.
- Implemented friendly frontend behaviour during API failure.
- Added structured API validation and database error responses.
- Tested service recovery.

## Week 4

- Introduced Terraform and Infrastructure as Code.
- Configured the Terraform Docker Provider.
- Defined Docker resources declaratively.
- Managed Docker networks, images, containers, and volumes.
- Configured PostgreSQL persistent storage.
- Exposed the application through Nginx.
- Verified service health and database persistence.

# Project Status

| Week | Focus | Status |
|---|---|---|
| Week 1 | Standalone Docker microservices | Completed |
| Week 2 | Docker Compose and PostgreSQL persistence | Completed |
| Week 3 | Nginx gateway and graceful failure handling | Completed |
| Week 4 | Terraform-managed Docker infrastructure | Implemented and tested locally |

InfraGuard demonstrates the progression from manually managed containers to orchestrated services and declaratively managed infrastructure.

# Future Improvements

Potential next steps include:

- CI/CD automation using GitHub Actions.
- Automated application and infrastructure tests.
- Centralized logging and monitoring.
- Prometheus and Grafana integration.
- Terraform state management with a secure remote backend.
- Container image vulnerability scanning.
- Deployment to a cloud infrastructure provider.

---

## Security Reminder

Never commit secrets, database passwords, `.env` files, Terraform state, or sensitive Terraform plans to GitHub.

Use environment variables or an appropriate secrets-management solution, protect local infrastructure state, and review infrastructure changes before applying them.