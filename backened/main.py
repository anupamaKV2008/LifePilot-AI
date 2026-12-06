from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import connect_db, create_tables
from ai_engine import analyze_task, generate_task_steps

app = FastAPI(title="LifePilot AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_tables()


class Task(BaseModel):
    title: str
    description: str = ""
    due_date: str = ""


@app.get("/")
def home():
    return {"message": "LifePilot AI Backend is running!"}


@app.get("/tasks")
def get_tasks():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tasks")
    rows = cursor.fetchall()

    connection.close()

    return [
        {
            "id": row[0],
            "title": row[1],
            "description": row[2],
            "due_date": row[3],
            "status": row[4]
        }
        for row in rows
    ]


@app.post("/tasks")
def add_task(task: Task):
    connection = connect_db()
    cursor = connection.cursor()
    cursor.execute(
    "SELECT id FROM tasks WHERE due_date = ?",
    (task.due_date,)
)
    existing_task = cursor.fetchone()
    if existing_task:
        connection.close()
        return{"messege": "A task alressdy exists for this date. Choose another date."}


    cursor.execute(
        """INSERT INTO tasks (title, description, due_date)
           VALUES (?, ?, ?)""",
        (task.title, task.description, task.due_date)
    )

    connection.commit()
    task_id = cursor.lastrowid
    ai_result = analyze_task(task.title,task.description, task.due_date)
    steps = generate_task_steps(task.title)
    connection.close()

    return {"message": "Task added successfully", "id": task_id,"ai_analysis": ai_result,"suggested_steps":steps}


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    deleted = cursor.rowcount

    connection.commit()
    connection.close()

    if deleted == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {"message": "Task deleted successfully"}
