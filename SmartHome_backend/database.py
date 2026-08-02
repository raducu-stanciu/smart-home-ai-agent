import sqlite3
from datetime import datetime

DB_NAME = "telemetry.db"

def initialize_database():
    """Initialize the SQLite database and create the telemetry table if it doesn't exist."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            temperature REAL,
            light_level INTEGER,
            motion INTEGER,
            sound INTEGER
            ) 
        """)
        conn.commit()

def insert_data(payload: dict):
    """Insert sensor data into the telemetry table."""
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            """INSERT INTO telemetry (timestamp, temperature, light_level, motion, sound)
            VALUES (?, ?, ? ,? ,?)""" ,(
               now, payload.get("Temperature", None),
               payload.get("LightLevel", None),
               1 if payload.get("Motion") else 0,
                1 if payload.get("Sound") else 0

            ))
        conn.commit()

def execute_read_sql(query: str):
    """Execute a read-only SQL query and return the results."""
    clean_query = query.strip()
    if not clean_query.upper().startswith("SELECT"):
        return "Error: Only SELECT queries are allowed."
    try:
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute(clean_query)

            columns = [description[0] for description in cursor.description]
            rows = cursor.fetchall()
            return [dict(zip(columns, row)) for row in rows]
    except Exception as e:
        return f"Error executing query: {e}"


            

        