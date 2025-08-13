import sqlite3

# Connect to your SQLite database file
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

# Try adding the 'quantity' column
try:
    cursor.execute("ALTER TABLE books ADD COLUMN quantity INTEGER NOT NULL DEFAULT 0")
    print("✅ 'quantity' column added successfully.")
except sqlite3.OperationalError as e:
    print("⚠ Error:", e)

conn.commit()
conn.close()