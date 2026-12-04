"""FastAPI interface for the six GenAI lessons."""
from pathlib import Path
import os
import sqlite3
import sys
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import common
import model_helpers
import framework_lessons

app = FastAPI(title="GenAI Engineering Labs")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])

class Request(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    mode: Literal["demo", "framework"] = "demo"

class Task(BaseModel):
    title: str = Field(min_length=1, max_length=300)

def db():
    conn = sqlite3.connect(os.getenv("TASKS_DB_PATH", str(ROOT / "02-student-task-manager" / "tasks.sqlite3")))
    conn.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
    return conn

@app.get("/api/health")
def health(): return {"status":"ok"}

@app.post("/api/labs/{lab}")
async def run(lab: Literal["resume","tasks","helpdesk","rag","agents","capstone"], request: Request):
    prompt = request.prompt.strip()
    if not prompt: raise HTTPException(status_code=422, detail="Please enter a prompt.")
    if request.mode == "framework":
        try:
            return {"mode":"framework","result":await framework_lessons.main_async(lab, prompt)}
        except ValueError as exc:
            raise HTTPException(status_code=503, detail=str(exc))
        except Exception as exc:
            raise HTTPException(status_code=502, detail="Model request failed. Check the model server and configuration.") from exc
    if lab == "resume": result=common.resume(prompt)
    elif lab == "tasks": result={"message":"Manage tasks below, then use framework mode to ask the agent to prioritize them."}
    elif lab == "helpdesk": result=common.helpdesk(prompt)
    elif lab == "rag": result=model_helpers.answer(prompt)
    elif lab == "agents": result=model_helpers.team(prompt)
    else: result={"knowledge":model_helpers.answer(prompt),"helpdesk":common.helpdesk(prompt),"team":model_helpers.team(prompt)}
    return {"mode":"demo","result":result}

@app.get("/api/tasks")
def list_tasks():
    with db() as conn:
        return [{"id":i,"title":title,"done":bool(done)} for i,title,done in conn.execute("SELECT id,title,done FROM tasks ORDER BY id")]

@app.post("/api/tasks", status_code=201)
def add_task(task: Task):
    title=task.title.strip()
    if not title: raise HTTPException(status_code=422,detail="Task title cannot be empty.")
    with db() as conn:
        ident=conn.execute("INSERT INTO tasks(title) VALUES (?)",(title,)).lastrowid
    return {"id":ident,"title":title,"done":False}

@app.patch("/api/tasks/{task_id}")
def complete_task(task_id: int):
    with db() as conn:
        updated=conn.execute("UPDATE tasks SET done=1 WHERE id=?",(task_id,)).rowcount
    if not updated: raise HTTPException(status_code=404,detail="Task not found.")
    return {"id":task_id,"done":True}

@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int):
    with db() as conn:
        deleted=conn.execute("DELETE FROM tasks WHERE id=?",(task_id,)).rowcount
    if not deleted: raise HTTPException(status_code=404,detail="Task not found.")
    return {"deleted":True}

# Serve the built frontend from the same origin as the API when available.
frontend_dist = ROOT / "frontend" / "dist"
if frontend_dist.is_dir():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
