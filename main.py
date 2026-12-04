import os
import sqlite3
from contextlib import asynccontextmanager, closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

DB = os.getenv("DB_PATH", "tasks.db")
SCHEMA = Path(__file__).with_name("schema.sql").read_text()


def run(sql: str, *args) -> list[dict]:
    # ponytail: connection per call, fine for SQLite at this scale; pool/ORM if it grows
    with closing(sqlite3.connect(DB)) as con, con:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(sql, args)]


@asynccontextmanager
async def lifespan(_: FastAPI):
    with closing(sqlite3.connect(DB)) as con:
        con.executescript(SCHEMA)
    yield


app = FastAPI(title="Tasks API", version="1.0.0", lifespan=lifespan)


class TaskIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class TaskPatch(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    done: bool | None = None


class Task(TaskIn):
    id: int
    created_at: str


def one(rows: list[dict]) -> dict:
    if not rows:
        raise HTTPException(404, "Task not found")
    return rows[0]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(t: TaskIn):
    return one(run("INSERT INTO tasks (title, done) VALUES (?, ?) RETURNING *", t.title, t.done))


@app.get("/tasks", response_model=list[Task])
def list_tasks():
    return run("SELECT * FROM tasks ORDER BY id")


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int):
    return one(run("SELECT * FROM tasks WHERE id = ?", task_id))


@app.patch("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, t: TaskPatch):
    return one(
        run(
            "UPDATE tasks SET title = COALESCE(?, title), done = COALESCE(?, done) "
            "WHERE id = ? RETURNING *",
            t.title,
            t.done,
            task_id,
        )
    )


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int):
    one(run("DELETE FROM tasks WHERE id = ? RETURNING id", task_id))
    return Response(status_code=204)
