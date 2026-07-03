import sqlite3
from pathlib import Path

DB_PATH = Path("data/workouts.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # cur.execute("""
    # CREATE TABLE IF NOT EXISTS exercise (
    #     id INTEGER PRIMARY KEY AUTOINCREMENT,
    #     name TEXT NOT NULL,
    #     muscle TEXT NOT NULL
    # )
    # """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS workout (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date INTEGER,
        duration INTEGER,
        program TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS set_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        workout_id INTEGER,
        exercise_id INTEGER,
        weight REAL,
        reps INTEGER,
        rir INTEGER,
        FOREIGN KEY(workout_id) REFERENCES workout(id),
        FOREIGN KEY(exercise_id) REFERENCES exercise(id)
    )
    """)

    conn.commit()
    conn.close()
