import random
import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parents[1] / "database" / "campus.db"


def update_occupancy(area_id, new_occupancy):
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT capacity FROM campus_areas WHERE area_id = ?",
            (area_id,)
        )
        result = cursor.fetchone()

        if result is None:
            return False, "Campus area not found."

        capacity = result[0]

        if new_occupancy < 0 or new_occupancy > capacity:
            return False, f"Enter a value between 0 and {capacity}."

        cursor.execute(
            """
            UPDATE campus_areas
            SET current_occupancy = ?
            WHERE area_id = ?
            """,
            (new_occupancy, area_id)
        )

        conn.commit()

    return True, "Occupancy updated successfully."


def simulate_live_occupancy():
    with sqlite3.connect(DB_FILE) as conn:
        cursor = conn.cursor()

        cursor.execute(
            "SELECT area_id, current_occupancy, capacity FROM campus_areas"
        )

        areas = cursor.fetchall()

        for area_id, current, capacity in areas:
            change = random.randint(-10, 10)

            new_count = max(0, min(capacity, current + change))

            cursor.execute(
                """
                UPDATE campus_areas
                SET current_occupancy = ?
                WHERE area_id = ?
                """,
                (new_count, area_id)
            )

        conn.commit()