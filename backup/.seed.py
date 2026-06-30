from core.database import get_connection


def seed_exercises():
    exercises = [
        ("Dumbbell Bench Press", "Chest"),
        ("Lat Pulldown", "Back"),
        ("Chest Supported Row", "Back"),
        ("Lateral Raise", "Shoulders"),
    ]

    conn = get_connection()
    cur = conn.cursor()

    cur.executemany(
        "INSERT INTO exercise (name, muscle) VALUES (?, ?)",
        exercises
    )

    conn.commit()
    conn.close()
