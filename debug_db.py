from src.data.database import connection
from src.app.bootstrap import bootstrap


result = bootstrap()


def show_tables(conn):
    print("\n=== TABLES ===")

    rows = conn.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        ORDER BY name
    """).fetchall()

    for row in rows:
        print("-", row["name"])


def show_schema(conn, table):
    print(f"\n=== {table.upper()} ===")

    columns = conn.execute(f"PRAGMA table_info({table})").fetchall()

    for col in columns:
        print(
            f"{col['name']:<20}"
            f"{col['type']:<12}"
            f"PK={col['pk']} "
            f"NOT NULL={col['notnull']} "
            f"DEFAULT={col['dflt_value']}"
        )


def show_content(conn, table):
    print(f"\n--- Contenu : {table} ---")

    rows = conn.execute(f"SELECT * FROM {table}").fetchall()

    if not rows:
        print("(vide)")
        return

    for row in rows:
        print(dict(row))


def main():
    with connection() as conn:

        show_tables(conn)

        tables = [
            row["name"]
            for row in conn.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                ORDER BY name
            """)
        ]

        for table in tables:
            show_schema(conn, table)
            show_content(conn, table)


if __name__ == "__main__":
    main()



def query(sql, *params):
    with connection() as conn:
        rows = conn.execute(sql, params).fetchall()

    for row in rows:
        print(dict(row))



# query("SELECT * FROM exercise")

# query("SELECT * FROM workout")

# query("""
# SELECT *
# FROM set_log
# WHERE workout_id = ?
# """, 3)