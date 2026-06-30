from core.database import get_connection


def get_exercises():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM exercise")
    exercises = cur.fetchall()

    conn.close()
    return exercises
