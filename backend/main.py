from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from backend.database import ENGINE_NAME, SessionLocal
from backend.init_db import init_db
from backend.models import Task

FRONTEND = Path(__file__).resolve().parent.parent / "frontend"


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    owner: str = Field(default="Team", min_length=1, max_length=80)


class TaskUpdate(BaseModel):
    status: str = Field(pattern="^(open|done)$")


def task_out(task: Task) -> dict:
    created = task.created_at.isoformat() if task.created_at else None
    return {
        "id": task.id,
        "title": task.title,
        "owner": task.owner,
        "status": task.status,
        "created_at": created,
    }


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Tasks", lifespan=lifespan)


@app.get("/api/health")
def health():
    with SessionLocal() as session:
        total = session.scalar(select(func.count()).select_from(Task)) or 0
    return {"status": "ok", "database": ENGINE_NAME, "tasks": total}


@app.get("/api/stats")
def stats():
    with SessionLocal() as session:
        total = session.scalar(select(func.count()).select_from(Task)) or 0
        open_count = session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "open")
        ) or 0
        done_count = session.scalar(
            select(func.count()).select_from(Task).where(Task.status == "done")
        ) or 0
    return {
        "database": ENGINE_NAME,
        "total": total,
        "open": open_count,
        "done": done_count,
    }


@app.get("/api/tasks")
def list_tasks():
    with SessionLocal() as session:
        rows = session.scalars(select(Task).order_by(Task.id.desc())).all()
        return [task_out(row) for row in rows]


@app.post("/api/tasks", status_code=201)
def create_task(body: TaskIn):
    with SessionLocal() as session:
        task = Task(title=body.title.strip(), owner=body.owner.strip(), status="open")
        session.add(task)
        session.commit()
        session.refresh(task)
        return task_out(task)


@app.patch("/api/tasks/{task_id}")
def update_task(task_id: int, body: TaskUpdate):
    with SessionLocal() as session:
        task = session.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        task.status = body.status
        session.commit()
        session.refresh(task)
        return task_out(task)


@app.delete("/api/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    with SessionLocal() as session:
        task = session.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        session.delete(task)
        session.commit()


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


app.mount("/static", StaticFiles(directory=FRONTEND), name="static")
