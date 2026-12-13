from atlas_match import lookup

MAX_PLAYERS = 10
MIN_PLAYERS = 2
STARTING_LIVES = 2
TURN_SECONDS = 20


def new_game(host_id, host_name):
    return {
        "type": "atlas",
        "creator": host_id,
        "atlas_players": [host_id],
        "atlas_names": {host_id: host_name},
        "atlas_lives": {host_id: STARTING_LIVES},
        "atlas_used": set(),
        "atlas_started": False,
        "atlas_turn": 0,
        "atlas_letter": None,
        "atlas_pending": None,
        "atlas_over": False,
        "atlas_winner": None,
    }


def join_game(g, uid, name):
    if g.get("type") != "atlas" or g["atlas_started"]:
        return False, "The Atlas lobby is closed."
    if uid in g["atlas_players"]:
        return False, "You have already joined."
    if len(g["atlas_players"]) >= MAX_PLAYERS:
        return False, "The lobby is full (10 players)."

    g["atlas_players"].append(uid)
    g["atlas_names"][uid] = name
    g["atlas_lives"][uid] = STARTING_LIVES
    return True, f"{name} joined Atlas!"


def start_game(g, uid):
    if uid != g["creator"]:
        return False, "Only the host can start."
    if len(g["atlas_players"]) < MIN_PLAYERS:
        return False, "At least 2 players are required."
    if g["atlas_started"]:
        return False, "The game has already started."

    g["atlas_started"] = True
    g["atlas_turn"] = 0
    return True, current_player(g)


def current_player(g):
    players = g["atlas_players"]
    if not players:
        return None
    return players[g["atlas_turn"] % len(players)]


def submit_place(g, uid, value):
    if not g.get("atlas_started") or g.get("atlas_over"):
        return {"status": "inactive"}
    if uid != current_player(g):
        return {"status": "not_your_turn"}
    if g.get("atlas_pending"):
        return {"status": "pending_choice"}

    result = lookup(
        value,
        required_letter=g["atlas_letter"],
        used_ids=g["atlas_used"],
        limit=5,
    )
    matches = result.get("matches", [])

    if result["status"] in ("exact", "alias", "priority_alias", "country") and len(matches) == 1:
        return accept_place(g, matches[0], value)

    if result["status"] == "ambiguous" or (
        result["status"] in ("exact", "alias", "priority_alias", "country")
        and len(matches) > 1
    ):
        if not matches:
            return {"status": "not_found", "matches": []}
        g["atlas_pending"] = {
            "uid": uid,
            "value": value,
            "matches": matches,
        }
        return {"status": "ambiguous", "matches": matches}

    return {"status": result["status"], "matches": matches}


def choose_place(g, uid, index):
    pending = g.get("atlas_pending")
    if not pending or pending["uid"] != uid:
        return {"status": "invalid_choice"}
    matches = pending["matches"]
    if index < 0 or index >= len(matches):
        return {"status": "invalid_choice"}

    place = matches[index]
    g["atlas_pending"] = None
    return accept_place(g, place, pending["value"])


def accept_place(g, place, typed_name):
    place_id = place.get("id")
    if place_id is None or place_id in g["atlas_used"]:
        return {"status": "invalid_place"}

    g["atlas_used"].add(place_id)
    name = place["name"]
    last_letter = next(
        (c for c in reversed(name.casefold()) if c.isalpha()), None
    )
    g["atlas_letter"] = last_letter
    advance_turn(g)

    return {
        "status": "accepted",
        "name": name,
        "typed_name": typed_name,
        "next_letter": last_letter,
        "next_player": current_player(g),
    }


def lose_life(g, uid, reason="invalid"):
    if uid not in g["atlas_lives"] or g.get("atlas_over"):
        return {"status": "inactive"}
    if uid != current_player(g):
        return {"status": "not_your_turn"}

    g["atlas_lives"][uid] -= 1
    lives = g["atlas_lives"][uid]

    if lives <= 0:
        current_index = g["atlas_players"].index(uid)
        g["atlas_players"].remove(uid)
        g["atlas_turn"] = (
            current_index % len(g["atlas_players"])
            if g["atlas_players"] else 0
        )
    else:
        advance_turn(g)

    if len(g["atlas_players"]) <= 1:
        g["atlas_over"] = True
        g["atlas_winner"] = (
            g["atlas_players"][0] if g["atlas_players"] else None
        )
        return {
            "status": "game_over",
            "lives": lives,
            "winner": g["atlas_winner"],
            "reason": reason,
        }

    return {
        "status": "life_lost",
        "lives": lives,
        "eliminated": lives <= 0,
        "next_player": current_player(g),
        "reason": reason,
    }


def advance_turn(g):
    if g["atlas_players"]:
        g["atlas_turn"] = (
            g["atlas_turn"] + 1
        ) % len(g["atlas_players"])
