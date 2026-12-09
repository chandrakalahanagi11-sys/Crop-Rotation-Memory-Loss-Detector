import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "crop_rotation.db"


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db():
    with connect_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS fields (
                field_id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_name TEXT NOT NULL,
                field_name TEXT NOT NULL,
                UNIQUE(farmer_name COLLATE NOCASE, field_name COLLATE NOCASE)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS crop_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                year INTEGER NOT NULL,
                season TEXT NOT NULL,
                crop_name TEXT NOT NULL,
                FOREIGN KEY(field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
                UNIQUE(field_id, year, season)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS farmer_confirmations (
                confirmation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                field_id INTEGER NOT NULL,
                missing_year INTEGER NOT NULL,
                reason TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(field_id) REFERENCES fields(field_id) ON DELETE CASCADE,
                UNIQUE(field_id, missing_year)
            )
        """)
        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(farmer_confirmations)"
            ).fetchall()
        }

        if "created_at" not in columns:
            connection.execute(
                "ALTER TABLE farmer_confirmations ADD COLUMN created_at TEXT"
            )

        connection.execute("""
            UPDATE farmer_confirmations
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)
        connection.commit()


def _dicts(rows):
    return [dict(row) for row in rows]


def add_field(farmer_name, field_name):
    with connect_db() as connection:
        existing = connection.execute(
            """SELECT field_id FROM fields
               WHERE farmer_name = ? COLLATE NOCASE
               AND field_name = ? COLLATE NOCASE""",
            (farmer_name.strip(), field_name.strip()),
        ).fetchone()
        if existing:
            raise ValueError("This farmer and field are already registered.")
        connection.execute(
            "INSERT INTO fields (farmer_name, field_name) VALUES (?, ?)",
            (farmer_name.strip(), field_name.strip()),
        )
        connection.commit()


def get_fields():
    with connect_db() as connection:
        rows = connection.execute(
            "SELECT field_id, farmer_name, field_name FROM fields ORDER BY field_id"
        ).fetchall()
    return _dicts(rows)


def add_crop_record(field_id, year, season, crop_name):
    with connect_db() as connection:
        existing = connection.execute(
            """SELECT record_id FROM crop_records
               WHERE field_id = ? AND year = ? AND season = ?""",
            (field_id, year, season),
        ).fetchone()
        if existing:
            raise ValueError("A crop record already exists for this field, year and season.")
        connection.execute(
            """INSERT INTO crop_records (field_id, year, season, crop_name)
               VALUES (?, ?, ?, ?)""",
            (field_id, year, season, crop_name.strip()),
        )
        connection.commit()


def get_crop_records():
    with connect_db() as connection:
        rows = connection.execute("""
            SELECT cr.record_id, cr.field_id, f.farmer_name, f.field_name,
                   cr.year, cr.season, cr.crop_name
            FROM crop_records cr
            JOIN fields f ON f.field_id = cr.field_id
            ORDER BY f.field_id, cr.year, cr.season
        """).fetchall()
    return _dicts(rows)


def get_confirmations():
    with connect_db() as connection:
        rows = connection.execute("""
            SELECT confirmation_id, field_id, missing_year, reason, created_at
            FROM farmer_confirmations
        """).fetchall()
    return _dicts(rows)


def save_farmer_confirmation(field_id, missing_year, reason):
    with connect_db() as connection:
        connection.execute("""
            INSERT INTO farmer_confirmations
            (field_id, missing_year, reason, created_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(field_id, missing_year)
            DO UPDATE SET
                reason = excluded.reason,
                created_at = CURRENT_TIMESTAMP
        """, (field_id, missing_year, reason))
        connection.commit()


def dashboard_stats(fields=None, records=None, gaps=None):
    fields = get_fields() if fields is None else fields
    records = get_crop_records() if records is None else records
    gaps = [] if gaps is None else gaps
    return {
        "total_fields": len(fields),
        "crop_records": len(records),
        "missing_records": sum(1 for gap in gaps if not gap.get("reason")),
    }
