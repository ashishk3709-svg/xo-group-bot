import sqlite3
from atlas_db import DB, normalize

PRIORITY_ALIASES = {
    "bombay": "Mumbai",
    "calcutta": "Kolkata",
    "madras": "Chennai",
    "bangalore": "Bengaluru",
    "new york": "New York City",
    "big apple": "New York City",
}

def lookup_priority(value):
    key = normalize(value)
    target = PRIORITY_ALIASES.get(key)

    if not target:
        return None

    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    rows = con.execute("""
        SELECT id,name,country_code,country_name,
               admin1,admin2,place_type
        FROM places
        WHERE normalized_name=?
        ORDER BY CASE place_type
            WHEN 'P/PPLC' THEN 0
            WHEN 'P/PPLA' THEN 1
            WHEN 'P/PPLA2' THEN 2
            WHEN 'P/PPLA3' THEN 3
            WHEN 'P/PPL' THEN 4
            ELSE 9
        END
        LIMIT 5
    """, (normalize(target),)).fetchall()

    con.close()

    return {
        "status": "priority_alias",
        "matches": [dict(row) for row in rows]
    } if rows else None
