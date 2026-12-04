# React and FastAPI GenAI labs

One React interface provides access to all six lesson solutions. FastAPI runs the existing Microsoft Agent Framework implementations and exposes a local SQLite task manager.

## Deploy with Docker

Install Docker Engine and the Docker Compose plugin on the server. From the project directory, run:

```sh
docker compose up -d --build
```

Open `http://SERVER_IP:8000`. Set `APP_PORT` in a `.env` file to use another host port. The frontend and API share this port. SQLite tasks are stored in the `task_data` Docker volume and persist across container rebuilds and restarts. Avoid `docker compose down -v` unless you intend to delete that data.

Offline demo mode needs no model configuration. For framework mode, copy `.env.example` to `.env`, set the model server URL, model name and API key, and restart with `docker compose up -d`. The model endpoint must be reachable from inside the container; `localhost` refers to the container itself. Keep `.env` private. To inspect logs or stop the app, use `docker compose logs -f` or `docker compose down`.

This teaching app has no authentication and stores all users' tasks in one database. Restrict access to trusted users; use a reverse proxy with HTTPS if exposing it over a network.

## Setup on Windows

Open PowerShell in this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
cd frontend
npm install
cd ..
```

If Python is not on your PATH, replace `python` in the first command with your Python executable.

## Run

In the first terminal, with the virtual environment activated:

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
cd frontend
npm run dev
```

Open the local URL printed by Vite (usually http://localhost:5173). The Vite development server proxies API requests to port 8000. The React development server and FastAPI server must both be running.

## Modes

- **Offline demo:** no model service is required. Responses use deterministic sample logic; the RAG example uses keyword retrieval. The task manager stores its data in `02-student-task-manager/tasks.sqlite3`.
- **Microsoft Agent Framework:** copy `.env.example` to `.env`, configure the URL, model and key of the tool-capable reference `02-explore-agentic-frameworks/SystemIQ_Colab.ipynb` server, and keep it running. Tool calls execute locally. The framework knowledge tool currently uses keyword search. Agent responses can be incorrect and require review.

The helpdesk approval is simulated and never sends a message. Documents are fictional sample data. This is a local teaching prototype, not a production or multi-user deployment.
