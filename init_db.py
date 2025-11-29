# init_db.py
import sqlite3

conn = sqlite3.connect('database.db')
cur = conn.cursor()

# Example table
cur.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    role TEXT DEFAULT 'user',
    is_verified BOOLEAN DEFAULT 0
)
''')

conn.commit()
conn.close()

print("Database initialized ✅")
