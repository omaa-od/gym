from core.database import get_connection

conn = get_connection()
cur = conn.cursor()

for row in cur.execute("SELECT * FROM exercise"):
    print(dict(row))

conn.close()
