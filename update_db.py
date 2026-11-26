
import sqlite3
import os

db_path = os.path.join("instance", "campus.db")

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

def add_column(table, column, definition):
    columns = [
        row[1]
        for row in cursor.execute(f"PRAGMA table_info({table})")
    ]

    if column not in columns:
        cursor.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )
        print(f"Added {table}.{column}")
    else:
        print(f"{table}.{column} already exists")

add_column("user", "role", "VARCHAR(20) NOT NULL DEFAULT 'student'")
add_column("item", "status", "VARCHAR(20) DEFAULT 'Open'")
add_column("claim", "verified_by", "INTEGER")
add_column("claim", "rejection_reason", "TEXT")
add_column("claim", "verified_at", "DATETIME")
add_column("claim", "handed_over_at", "DATETIME")
add_column("claim", "created_at", "DATETIME")

connection.commit()
connection.close()

print("Database update completed successfully!")
