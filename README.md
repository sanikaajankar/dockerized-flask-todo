# Dockerized Flask To-Do List Application

A containerized Python Flask and SQLite to-do list application configured with a multi-layer `Dockerfile` and `.dockerignore`, running on port `5000`.

## Project Structure
- `Dockerfile` — Lightweight `python:3.11-slim` image with layer caching, non-root user execution, and `EXPOSE 5000`.
- `.dockerignore` — Excludes `.git`, `__pycache__`, virtual environments, and local `.db` files from the Docker build context.
- `app.py` — Flask to-do REST API bound to `0.0.0.0:5000`.
- `requirements.txt` — Python dependencies (`Flask`, `Flask-SQLAlchemy`).

## Build and Run with Docker
1. **Build the Docker image:**
   ```bash
   docker build -t flask-todo-app .
   ```
2. **Run the container exposing port 5000:**
   ```bash
   docker run -d -p 5000:5000 --name todo-container flask-todo-app
   ```
3. **Verify the running application:**
   - Health check: `http://localhost:5000/`
   - Tasks API: `http://localhost:5000/api/tasks`
