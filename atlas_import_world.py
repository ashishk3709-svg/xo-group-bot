import sqlite3
import zipfile
from pathlib import Path
from atlas_db import normalize, DB

ZIP = Path("atlas_data/cities500.zip")
ALLOWED = {
    "PPL", "PPLA", "PPLA2", "PPLA3", "PPLA4", "PPLA5",
    "PPLC", "PPLF", "PPLL", "PPLS", "PPLX", "PPLQ",
    "STLMT"
}

if not ZIP.exists():
    raise SystemExit("Worldwide ZIP missing. No changes made.")

con = sqlite3.connect(DB)
added = aliases_added = skipped = 0

try:
    with zipfile.ZipFile(ZIP) as z:
        filename = next(n for n in z.namelist() if n.endswith(".txt"))
        with z.open(filename) as f, con:
            for line in f:
                r = line.decode("utf-8").rstrip("\n").split("\t")
                if len(r) < 19 or r[7] not in ALLOWED:
                    skipped += 1
                    continue

                name = r[1].strip()
                norm = normalize(name)
                if not norm:
                    skipped += 1
                    continue

                cur = con.execute("""
                    INSERT OR IGNORE INTO places
                    (name, normalized_name, country_code, admin1,
                     admin2, place_type, source, source_id,
                     latitude, longitude)
                    VALUES (?, ?, ?, ?, ?, ?, 'GeoNames', ?, ?, ?)
                """, (
                    name, norm, r[8], r[10], r[11],
                    r[6] + "/" + r[7], r[0],
                    float(r[4]), float(r[5])
                ))

                if cur.rowcount == 0:
                    continue

                added += 1
                place_id = cur.lastrowid
                variants = [r[2]]
                variants.extend(r[3].split(",") if r[3] else [])

                for alias in variants:
                    alias = alias.strip()
                    alias_norm = normalize(alias)
                    if not alias_norm or alias_norm == norm:
                        continue
                    a = con.execute("""
                        INSERT OR IGNORE INTO aliases
                        (place_id, alias, normalized_alias, source)
                        VALUES (?, ?, ?, 'GeoNames')
                    """, (place_id, alias, alias_norm))
                    aliases_added += max(a.rowcount, 0)

    con.execute("""
        INSERT OR REPLACE INTO metadata(key, value)
        VALUES ('geonames_attribution',
        'GeoNames data, CC BY 4.0; https://www.geonames.org/')
    """)
    con.commit()
except Exception:
    con.rollback()
    raise
finally:
    con.close()

print("Worldwide import complete.")
print("New places:", f"{added:,}")
print("New aliases:", f"{aliases_added:,}")
print("Skipped or already present:", f"{skipped:,}")
