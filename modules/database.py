import sqlite3
from pathlib import Path
import pandas as pd

DB_FILE = Path(__file__).resolve().parents[1] / "database" / "campus.db"
CSV_FILE = Path(__file__).resolve().parents[1] / "data" / "campus_data.csv"

def initialize_database():
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_FILE)
    with sqlite3.connect(DB_FILE) as conn:
        df.to_sql("campus_areas", conn, if_exists="replace", index=False)

if __name__ == "__main__":
    initialize_database()
    print(f"Database created: {DB_FILE}")


def create_history_table():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS occupancy_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                area_id TEXT,
                area_name TEXT,
                current_occupancy INTEGER,
                capacity INTEGER,
                occupancy_pct REAL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()


def save_occupancy_history():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO occupancy_history (
                area_id,
                area_name,
                current_occupancy,
                capacity,
                occupancy_pct
            )
            SELECT
                area_id,
                area_name,
                current_occupancy,
                capacity,
                (current_occupancy * 100.0 / capacity)
            FROM campus_areas
        """)

        conn.commit()