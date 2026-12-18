import sqlite3
from pathlib import Path
import pandas as pd

DB_FILE = Path(__file__).resolve().parents[1] / "database" / "campus.db"

def load_campus_data():
    with sqlite3.connect(DB_FILE) as conn:
        df = pd.read_sql_query(
            "SELECT * FROM campus_areas", conn
        )

    df["occupancy_pct"] = (
        df["current_occupancy"] / df["capacity"] * 100
    ).round(1)

    return df

def occupancy_status(percent):
    if percent >= 100:
        return "Full"
    elif percent >= 80:
        return "Near capacity"
    elif percent >= 60:
        return "Busy"
    return "Normal"

def load_energy_data():
    with sqlite3.connect(DB_FILE) as conn:
        df = pd.read_sql_query(
            "SELECT area_name, category, electricity_kwh FROM campus_areas",
            conn
        )
    return df  
