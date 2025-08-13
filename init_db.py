import sqlite3

# 1) connect to the same file your Flask app uses
conn = sqlite3.connect('database.db')

# 2) read & run all the SQL in database.sql
with open('database.sql', 'r') as f:
    conn.executescript(f.read())

conn.close()

print("✅ database.db initialized and 'books' table created.")
