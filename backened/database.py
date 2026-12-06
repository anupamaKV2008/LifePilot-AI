
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).with_name("lifepilot.db")


# DATABASE CONNECTION
def connect_db():
    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=10
    )
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# CREATE DATABASE TABLES
def create_tables():
    connection = connect_db()

    try:
        cursor = connection.cursor()

        # USER ACCOUNTS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # TASKS WITH AI PRIORITY
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                status TEXT DEFAULT 'Pending',
                priority TEXT DEFAULT 'Low',
                user_id INTEGER REFERENCES users(id)
            )
        """)

        # REMINDERS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                reminder_time TEXT,
                user_id INTEGER REFERENCES users(id)
            )
        """)

        # APPOINTMENTS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                appointment_time TEXT,
                user_id INTEGER REFERENCES users(id)
            )
        """)

        # WORKFLOW STORAGE
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workflows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id INTEGER NOT NULL,
                request_id TEXT,
                message TEXT NOT NULL,
                workflow_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (owner_id)
                    REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # INDIVIDUAL WORKFLOW TASKS
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS workflow_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workflow_id INTEGER NOT NULL,
                task_id TEXT NOT NULL,
                task_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                executed INTEGER NOT NULL DEFAULT 0,
                execution_result TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (workflow_id)
                    REFERENCES workflows(id) ON DELETE CASCADE,

                UNIQUE (workflow_id, task_id)
            )
        """)

        # SAFE MIGRATION FOR EXISTING DATABASES

        # Add missing user_id columns
        for table in ("tasks", "reminders", "appointments"):

            cursor.execute(f"PRAGMA table_info({table})")
            columns = [row[1] for row in cursor.fetchall()]

            if "user_id" not in columns:
                cursor.execute(
                    f"ALTER TABLE {table} ADD COLUMN user_id INTEGER "
                    "REFERENCES users(id)"
                )

        # Add priority column to existing tasks
        cursor.execute("PRAGMA table_info(tasks)")
        task_columns = [row[1] for row in cursor.fetchall()]

        if "priority" not in task_columns:
            cursor.execute("""
                ALTER TABLE tasks
                ADD COLUMN priority TEXT DEFAULT 'Low'
            """)

        # INDEXES
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_workflows_owner
            ON workflows(owner_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_workflow_tasks_workflow
            ON workflow_tasks(workflow_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_user
            ON tasks(user_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_priority
            ON tasks(priority)
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# RUN DATABASE INITIALIZATION
if __name__ == "__main__":
    create_tables()
    print("LifePilot AI database created successfully!")
