
# Distributed Job Processing System

A backend system for asynchronous job processing built with **FastAPI, Redis, and PostgreSQL**.

The system allows clients to submit jobs which are stored in a database and processed asynchronously by worker processes through a Redis queue.

---

## Architecture

![Architecture Diagram](architecture_diagram.png)

Flow:

Client → FastAPI API → PostgreSQL (job storage) → Redis Queue → Worker → Job Execution

---

## Features

- Submit asynchronous jobs
- Redis-based job queue
- Worker process for background execution
- Job retry logic
- Job cancellation support
- Job status tracking
- Structured logging
- Docker based deployment
- Automated tests using Pytest

---

## Tech Stack

Backend
- FastAPI
- Python

Infrastructure
- Redis
- PostgreSQL
- Docker / Docker Compose

ORM
- SQLAlchemy

Testing
- Pytest

---

## Running the Project

Start the system:

```
docker compose up --build
```

Open API documentation:

```
http://localhost:8000/docs
```

---

## API Endpoints

| Method | Endpoint | Description |
|------|------|------|
| POST | /jobs | Create job |
| GET | /jobs | List jobs |
| GET | /jobs/{id} | Get job |
| POST | /jobs/{id}/retry | Retry failed job |
| POST | /jobs/{id}/cancel | Cancel queued job |

---

## Example Request

```
POST /jobs
```

```json
{
  "job_type": "generate_report",
  "payload": "{\"report_id\":123}"
}
```

---

## Running Tests

```
pytest
```

---

## Project Structure

```
app/
 ├── api/
 ├── core/
 ├── db/
 ├── models/
 ├── schemas/
 ├── services/
 └── workers/

tests/
docker-compose.yml
Dockerfile
```

---

## Future Improvements

Possible extensions:

- Worker autoscaling
- Job progress tracking
- WebSocket status updates
- Monitoring with Prometheus / Grafana
