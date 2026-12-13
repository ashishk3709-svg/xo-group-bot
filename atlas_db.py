import argparse
import gzip
import shutil
import sqlite3
import unicodedata
from pathlib import Path

DB = Path(__file__).with_name("atlas.db")


def restore_database():
    if DB.exists():
        return

    parts = sorted(DB.parent.glob("atlas.db.gz.part*"))
    if not parts:
        return

    compressed = DB.parent / "atlas.db.restore.gz"
    restored = DB.parent / "atlas.db.restore"

    try:
        with compressed.open("wb") as output:
            for part in parts:
                with part.open("rb") as source:
                    shutil.copyfileobj(source, output)

        with gzip.open(compressed, "rb") as source:
            with restored.open("wb") as output:
                shutil.copyfileobj(source, output)

        check = sqlite3.connect(restored)
        result = check.execute("PRAGMA integrity_check").fetchone()[0]
        check.close()

        if result != "ok":
            raise RuntimeError("Restored Atlas database failed integrity check")

        restored.replace(DB)
        print("Atlas database restored successfully.")

    finally:
        compressed.unlink(missing_ok=True)
        restored.unlink(missing_ok=True)


restore_database()

def normalize(value):
    value = unicodedata.normalize("NFKC", value).casefold().strip()
    return " ".join(
        "".join(c if c.isalnum() else " " for c in value).split()
    )

def connect():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    return con

def init():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS places (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            normalized_name TEXT NOT NULL,
            country_code TEXT,
            country_name TEXT,
            admin1 TEXT,
            admin2 TEXT,
            place_type TEXT NOT NULL,
            source TEXT NOT NULL,
            source_id TEXT,
            latitude REAL,
            longitude REAL,
            UNIQUE(source, source_id)
        );

        CREATE TABLE IF NOT EXISTS aliases (
            id INTEGER PRIMARY KEY,
            place_id INTEGER NOT NULL REFERENCES places(id)
                ON DELETE CASCADE,
            alias TEXT NOT NULL,
            normalized_alias TEXT NOT NULL,
            source TEXT NOT NULL,
            UNIQUE(place_id, normalized_alias)
        );

        CREATE TABLE IF NOT EXISTS metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_places_normalized
            ON places(normalized_name);
        CREATE INDEX IF NOT EXISTS idx_places_type
            ON places(place_type);
        CREATE INDEX IF NOT EXISTS idx_aliases_normalized
            ON aliases(normalized_alias);
        """)
        con.execute("""
            INSERT OR REPLACE INTO metadata(key, value)
            VALUES ('database_version', '1')
        """)
    print("Atlas database initialized:", DB.name)

def stats():
    with connect() as con:
        places = con.execute("SELECT COUNT(*) FROM places").fetchone()[0]
        aliases = con.execute("SELECT COUNT(*) FROM aliases").fetchone()[0]
        print("Canonical places:", places)
        print("Aliases:", aliases)
        print("Target:", 420000)
        print("Remaining:", max(0, 420000 - places))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["init", "stats"])
    args = parser.parse_args()
    init() if args.action == "init" else stats()
