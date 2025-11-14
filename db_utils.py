"""
db_utils.py
Simple SQLite-backed UPI profiles store. Provides init, upsert and get operations.
"""
from pathlib import Path
import sqlite3
from typing import Optional, Dict

DB_PATH = Path(__file__).parent / "upi_profiles.sqlite"


def init_db(path: Path | str = DB_PATH):
    path = Path(path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS upi_profiles (
            upi_id TEXT PRIMARY KEY,
            name TEXT,
            age INTEGER,
            location TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
        """
    )
    conn.commit()
    conn.close()


def upsert_profile(upi_id: str, name: str | None = None, age: int | None = None, location: str | None = None, path: Path | str = DB_PATH):
    if not upi_id:
        raise ValueError("upi_id required")
    path = Path(path)
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    # try insert or replace only provided fields
    cur.execute("SELECT upi_id FROM upi_profiles WHERE upi_id = ?", (upi_id,))
    exists = cur.fetchone() is not None
    if exists:
        # update fields that are not None
        if name is not None:
            cur.execute("UPDATE upi_profiles SET name = ? WHERE upi_id = ?", (name, upi_id))
        if age is not None:
            cur.execute("UPDATE upi_profiles SET age = ? WHERE upi_id = ?", (age, upi_id))
        if location is not None:
            cur.execute("UPDATE upi_profiles SET location = ? WHERE upi_id = ?", (location, upi_id))
    else:
        cur.execute("INSERT INTO upi_profiles(upi_id, name, age, location) VALUES (?, ?, ?, ?)", (upi_id, name, age, location))
    conn.commit()
    conn.close()


def get_profile(upi_id: str, path: Path | str = DB_PATH) -> Optional[Dict]:
    if not upi_id:
        return None
    path = Path(path)
    if not path.exists():
        return None
    conn = sqlite3.connect(path)
    cur = conn.cursor()
    cur.execute("SELECT upi_id, name, age, location, created_at FROM upi_profiles WHERE upi_id = ?", (upi_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "upi_id": row[0],
        "name": row[1],
        "age": row[2],
        "location": row[3],
        "created_at": row[4],
    }
