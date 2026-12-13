import sqlite3
from difflib import SequenceMatcher
from atlas_db import DB, normalize


def lookup(value, required_letter=None, used_ids=None, limit=5):
    key = normalize(value)
    if not key:
        return {"status": "not_found", "matches": []}

    from atlas_priority import lookup_priority
    priority = lookup_priority(value)
    if priority:
        priority["matches"] = [
            m for m in priority["matches"]
            if m["id"] not in set(used_ids or [])
            and (
                not required_letter
                or next((c for c in value.casefold() if c.isalpha()), "")
                == required_letter.casefold()
            )
        ]
        if priority["matches"]:
            return priority

    used_ids = set(used_ids or [])
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    def valid(rows):
        result = []
        for r in rows:
            if r["id"] in used_ids:
                continue
            if required_letter:
                first = next(
                    (c for c in r["name"].casefold() if c.isalpha()), ""
                )
                if first != required_letter.casefold():
                    continue
            result.append(dict(r))
        return result


    # Indian states and Union Territories from GeoNames admin_regions.
    regions = con.execute("""
        SELECT code, name, ascii_name
        FROM admin_regions
        WHERE code LIKE 'IN.%' AND level=1
    """).fetchall()

    region_matches = [
        r for r in regions
        if normalize(r["name"]) == key
        or normalize(r["ascii_name"] or "") == key
    ]
    if region_matches:
        initial = next((c for c in value.casefold() if c.isalpha()), "")
        if required_letter and initial != required_letter.casefold():
            con.close()
            return {"status": "wrong_letter", "matches": []}

        matches = []
        for r in region_matches:
            place_id = "admin:" + r["code"]
            if place_id not in used_ids:
                matches.append({
                    "id": place_id,
                    "name": r["name"],
                    "country_code": "IN",
                    "country_name": "India",
                    "admin1": r["name"],
                    "admin2": None,
                    "place_type": "A/ADM1",
                })
        con.close()
        if matches:
            return {"status": "exact", "matches": matches[:limit]}
        return {"status": "used", "matches": []}

    # Country aliases must resolve to canonical COUNTRY entities.
    rows = con.execute("""
        SELECT DISTINCT p.id, p.name, p.country_code, p.country_name,
               p.admin1, p.admin2, p.place_type
        FROM country_aliases ca
        JOIN places p
          ON p.country_code = ca.country_code
         AND p.place_type = 'COUNTRY'
        WHERE ca.normalized_alias = ?
        LIMIT 100
    """, (key,)).fetchall()

    if rows:
        initial = next((c for c in value.casefold() if c.isalpha()), "")
        if required_letter and initial != required_letter.casefold():
            con.close()
            return {"status": "wrong_letter", "matches": []}

        matches = [dict(r) for r in rows if r['id'] not in used_ids]
        con.close()
        if matches:
            return {
                "status": "ambiguous" if len(matches) > 1 else "country",
                "matches": matches[:limit]
            }
        return {"status": "used", "matches": []}

    # Exact canonical name
    rows = con.execute("""
        SELECT id, name, country_code, country_name,
               admin1, admin2, place_type
        FROM places WHERE normalized_name=?
        ORDER BY CASE place_type
            WHEN 'P/PPLC' THEN 0
            WHEN 'P/PPLA' THEN 1
            WHEN 'P/PPLA2' THEN 2
            WHEN 'P/PPLA3' THEN 3
            WHEN 'P/PPLA4' THEN 4
            WHEN 'P/PPLA5' THEN 5
            WHEN 'P/PPL' THEN 6
            WHEN 'P/PPLX' THEN 7
            WHEN 'P/PPLL' THEN 8
            ELSE 9
        END
        LIMIT 100
    """, (key,)).fetchall()

    matches = valid(rows)
    if matches:
        con.close()
        return {"status": "ambiguous" if len(matches) > 1 else "exact", "matches": matches[:limit]}

    # Exact place alias
    rows = con.execute("""
        SELECT DISTINCT p.id, p.name, p.country_code, p.country_name,
               p.admin1, p.admin2, p.place_type
        FROM aliases a JOIN places p ON p.id=a.place_id
        WHERE a.normalized_alias=?
        ORDER BY CASE p.place_type
            WHEN 'P/PPLC' THEN 0
            WHEN 'P/PPLA' THEN 1
            WHEN 'P/PPLA2' THEN 2
            WHEN 'P/PPLA3' THEN 3
            WHEN 'P/PPLA4' THEN 4
            WHEN 'P/PPLA5' THEN 5
            WHEN 'P/PPL' THEN 6
            ELSE 9
        END
        LIMIT 100
    """, (key,)).fetchall()

    matches = valid(rows)
    if matches:
        con.close()
        return {"status": "ambiguous" if len(matches) > 1 else "alias", "matches": matches[:limit]}

    # Exact country alias
    rows = con.execute("""
        SELECT alias, country_code
        FROM country_aliases
        WHERE normalized_alias=?
        LIMIT 20
    """, (key,)).fetchall()

    if rows:
        con.close()
        return {
            "status": "country",
            "matches": [
                {"name": r["alias"], "country_code": r["country_code"]}
                for r in rows
            ]
        }

    # Conservative spelling suggestions.
    # Search a limited candidate set; never auto-accept corrections.
    if len(key) < 4:
        con.close()
        return {"status": "not_found", "matches": []}

    first = key[0]
    min_len = max(1, len(key) - 2)
    max_len = len(key) + 2

    candidates = {}

    rows = con.execute("""
        SELECT id, name, country_code, country_name,
               admin1, admin2, place_type, normalized_name AS candidate
        FROM places
        WHERE substr(normalized_name,1,1)=?
          AND length(normalized_name) BETWEEN ? AND ?
        LIMIT 4000
    """, (first, min_len, max_len)).fetchall()

    for r in rows:
        candidates[r["id"]] = (r["candidate"], dict(r))

    rows = con.execute("""
        SELECT p.id, p.name, p.country_code, p.country_name,
               p.admin1, p.admin2, p.place_type,
               a.normalized_alias AS candidate
        FROM aliases a JOIN places p ON p.id=a.place_id
        WHERE substr(a.normalized_alias,1,1)=?
          AND length(a.normalized_alias) BETWEEN ? AND ?
        LIMIT 4000
    """, (first, min_len, max_len)).fetchall()

    for r in rows:
        candidates.setdefault(r["id"], (r["candidate"], dict(r)))

    con.close()

    suggestions = []
    for place_id, (candidate, place) in candidates.items():
        if place_id in used_ids:
            continue
        if required_letter:
            initial = next(
                (c for c in place["name"].casefold() if c.isalpha()), ""
            )
            if initial != required_letter.casefold():
                continue

        score = SequenceMatcher(None, key, candidate).ratio()
        if score >= 0.78:
            place["similarity"] = round(score, 3)
            suggestions.append(place)

    suggestions.sort(key=lambda x: x["similarity"], reverse=True)

    return {
        "status": "suggestions" if suggestions else "not_found",
        "matches": suggestions[:limit]
    }


if __name__ == "__main__":
    import sys

    for word in sys.argv[1:]:
        result = lookup(word)
        print(f"\n{word} -> {result['status']}")
        for place in result["matches"]:
            print(" ", place)
