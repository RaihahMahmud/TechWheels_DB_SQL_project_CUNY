"""
TechWheels – Database Setup
Creates and populates the SQLite database from SQL files.
"""
import sqlite3
import os

DB_PATH = "techwheels.db"
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    """Drop and recreate all tables, then load sample data."""
    conn = get_connection()
    cur = conn.cursor()
    schema_path = os.path.join(BASE, "db", "schema.sql")
    data_path   = os.path.join(BASE, "db", "sample_data.sql")

    with open(schema_path) as f:
        cur.executescript(f.read())
    with open(data_path) as f:
        cur.executescript(f.read())

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully.")

if __name__ == "__main__":
    init_db()