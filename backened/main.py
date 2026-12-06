
import re
import sqlite3

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field

from database import connect_db, create_tables

from ai_engine import (
    analyze_task,
    generate_task_steps,
    get_suggestion
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)


# ========================================
# CREATE FASTAPI APPLICATION
# ========================================

app = FastAPI(
    title="LifePilot AI",
    description="AI-powered Personal Productivity Assistant",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

create_tables()


# ========================================
# REQUEST MODELS
# ========================================

class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)


class Task(BaseModel):
    title: str
    description: str = ""
    due_date: str = ""


# ========================================
# HOME
# ========================================

@app.get("/")
def home():
    return {
        "message": "Welcome to LifePilot AI!",
        "status": "Backend running successfully"
    }


# ========================================
# USER REGISTRATION
# ========================================

@app.post("/auth/register")
def register(user: UserRegister):

    name = user.name.strip()
    email = user.email.strip().lower()

    if not name:
        raise HTTPException(
            status_code=400,
            detail="Name is required."
        )

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        email
    ):
        raise HTTPException(
            status_code=400,
            detail="Enter a valid email address."
        )

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO users
            (name, email, password_hash)
            VALUES (?, ?, ?)
            """,
            (
                name,
                email,
                hash_password(user.password)
            )
        )

        connection.commit()

        return {
            "message": "Registration successful!",
            "email": email
        }

    except sqlite3.IntegrityError:

        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )

    finally:
        connection.close()


# ========================================
# USER LOGIN
# ========================================

@app.post("/auth/login")
def login(
    form: OAuth2PasswordRequestForm = Depends()
):

    email = form.username.strip().lower()

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT id, name, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,)
        )

        user = cursor.fetchone()

    finally:
        connection.close()

    if user is None or not verify_password(
        form.password,
        user[3]
    ):

        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password."
        )

    token = create_access_token(user[0])

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user[0],
            "name": user[1],
            "email": user[2]
        }
    }


# ========================================
# CURRENT LOGGED-IN USER
# ========================================

@app.get("/auth/me")
def get_me(
    current_user: dict = Depends(get_current_user)
):

    return current_user


# ========================================
# GET ALL TASKS WITH AI SUGGESTIONS
# ========================================

@app.get("/tasks")
def get_tasks(
    current_user: dict = Depends(get_current_user)
):

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                id,
                title,
                description,
                due_date,
                status,
                priority
            FROM tasks
            WHERE user_id = ?

            ORDER BY
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    WHEN 'Low' THEN 3
                    ELSE 4
                END,
                id DESC
            """,
            (current_user["id"],)
        )

        rows = cursor.fetchall()

        tasks = []

        for row in rows:

            priority = row[5] or "Low"

            tasks.append({
                "id": row[0],
                "title": row[1],
                "description": row[2],
                "due_date": row[3],
                "status": row[4],
                "priority": priority,

                "suggestion": get_suggestion(
                    priority
                ),

                "suggested_steps": generate_task_steps(
                    row[1]
                )
            })

        return tasks

    finally:
        connection.close()


# ========================================
# ADD TASK WITH AI PRIORITIZATION
# ========================================

@app.post("/tasks")
def add_task(
    task: Task,
    current_user: dict = Depends(get_current_user)
):

    title = task.title.strip()

    if not title:
        raise HTTPException(
            status_code=400,
            detail="Task title is required."
        )

    # AI ANALYSIS
    ai_result = analyze_task(
        title,
        task.description,
        task.due_date
    )

    # GET PRIORITY
    priority = ai_result.get(
        "priority",
        "Low"
    )

    if priority not in ["High", "Medium", "Low"]:
        priority = "Low"

    # AI SUGGESTION
    suggestion = get_suggestion(priority)

    # GENERATE TASK STEPS
    steps = generate_task_steps(title)

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO tasks
            (
                title,
                description,
                due_date,
                status,
                priority,
                user_id
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                task.description,
                task.due_date,
                "Pending",
                priority,
                current_user["id"]
            )
        )

        connection.commit()

        task_id = cursor.lastrowid

        return {
            "message": "Task added successfully!",

            "id": task_id,

            "task": {
                "id": task_id,
                "title": title,
                "description": task.description,
                "due_date": task.due_date,
                "status": "Pending",
                "priority": priority
            },

            "ai_analysis": ai_result,

            "suggestion": suggestion,

            "suggested_steps": steps
        }

    finally:
        connection.close()


# ========================================
# MARK TASK AS COMPLETED
# ========================================

@app.put("/tasks/{task_id}/complete")
def complete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user)
):

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            UPDATE tasks
            SET status = 'Completed'
            WHERE id = ? AND user_id = ?
            """,
            (
                task_id,
                current_user["id"]
            )
        )

        if cursor.rowcount == 0:

            raise HTTPException(
                status_code=404,
                detail="Task not found."
            )

        connection.commit()

        return {
            "message": "Task marked as completed!",
            "task_id": task_id,
            "status": "Completed"
        }

    finally:
        connection.close()


# ========================================
# DELETE TASK
# ========================================

@app.delete("/tasks/{task_id}")
def delete_task(
    task_id: int,
    current_user: dict = Depends(get_current_user)
):

    connection = connect_db()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            DELETE FROM tasks
            WHERE id = ? AND user_id = ?
            """,
            (
                task_id,
                current_user["id"]
            )
        )

        deleted = cursor.rowcount

        connection.commit()

        if deleted == 0:

            raise HTTPException(
                status_code=404,
                detail="Task not found."
            )

        return {
            "message": "Task deleted successfully!"
        }

    finally:
        connection.close()
