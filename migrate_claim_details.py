
import sqlite3
import os

db_path = os.path.join("instance", "campus.db")

if not os.path.exists(db_path):
    raise SystemExit("Database not found: " + db_path)

connection = sqlite3.connect(db_path)
cursor = connection.cursor()

new_columns = {
    "claimant_name": "VARCHAR(120)",
    "roll_number": "VARCHAR(40)",
    "department": "VARCHAR(100)",
    "phone": "VARCHAR(25)",
    "college_email": "VARCHAR(120)"
}

existing_columns = {
    row[1]
    for row in cursor.execute("PRAGMA table_info(claim)")
}

for column, definition in new_columns.items():

    if column not in existing_columns:

        cursor.execute(
            f"ALTER TABLE claim ADD COLUMN {column} {definition}"
        )

        print("Added claim." + column)

    else:
        print("claim." + column + " already exists")

connection.commit()
connection.close()

print("Database migration completed successfully!")
