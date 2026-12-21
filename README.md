# Dockerized Flask & PostgreSQL To-Do Application

A full-stack containerized to-do list API built with Python, Flask, SQLAlchemy, and PostgreSQL (`psycopg2`), orchestrated via Docker Compose with environment-based database configuration.

## Architecture & Files
- `docker-compose.yml` — Orchestrates the `web` (Flask) and `db` (`postgres:15-alpine`) services with a healthcheck and named volume (`postgres_data`).
- `Dockerfile` — Lightweight `python:3.11-slim` container exposing port `5000`.
- `app.py` — Reads `DATABASE_URL` from environment variables and provides `/api/tasks` endpoints.
- `requirements.txt` — Includes `Flask`, `Flask-SQLAlchemy`, and `psycopg2-binary`.
- `.env.example` — Template for PostgreSQL and `DATABASE_URL` environment variables.

## Run Full Stack with Docker Compose
1. Copy environment variables:
   ```bash
   cp .env.example .env
   ```
2. Build and start both containers:
   ```bash
   docker-compose up --build -d
   ```
3. Verify the running stack:
   - Health check: `http://localhost:5000/`
   - Tasks API: `http://localhost:5000/api/tasks`
