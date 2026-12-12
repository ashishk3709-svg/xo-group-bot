import json
import os
import random
import sqlite3
import time

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evolution.db")

DIFFICULTIES = {
    "easy": {"food": 1, "water": 1, "hazard": 0.75, "rival": 0.75},
    "medium": {"food": 2, "water": 2, "hazard": 1.0, "rival": 1.0},
    "hard": {"food": 3, "water": 3, "hazard": 1.25, "rival": 1.2},
    "extreme": {"food": 4, "water": 4, "hazard": 1.55, "rival": 1.5},
}

BASES = [
    "Basic Shelter",
    "Survival Camp",
    "Research Outpost",
    "Advanced Colony",
    "Evolution Station",
]

PERSONALITIES = ("Explorer", "Builder", "Scientist", "Balanced", "Aggressive")


def connect():
    db = sqlite3.connect(DB_PATH, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("""
        CREATE TABLE IF NOT EXISTS evolution_saves (
            user_id INTEGER PRIMARY KEY,
            state_json TEXT NOT NULL,
            updated_at INTEGER NOT NULL
        )
    """)
    return db


def save_game(user_id, state):
    state["updated_at"] = int(time.time())
    payload = json.dumps(state, separators=(",", ":"))
    with connect() as db:
        db.execute(
            """INSERT INTO evolution_saves(user_id,state_json,updated_at)
               VALUES(?,?,?)
               ON CONFLICT(user_id) DO UPDATE SET
               state_json=excluded.state_json,
               updated_at=excluded.updated_at""",
            (int(user_id), payload, state["updated_at"]),
        )


def load_game(user_id):
    with connect() as db:
        row = db.execute(
            "SELECT state_json FROM evolution_saves WHERE user_id=?",
            (int(user_id),),
        ).fetchone()
    if not row:
        return None
    try:
        return json.loads(row["state_json"])
    except (TypeError, json.JSONDecodeError):
        return None


def delete_game(user_id):
    with connect() as db:
        db.execute("DELETE FROM evolution_saves WHERE user_id=?", (int(user_id),))


def new_game(user_id, mode, difficulty, personality):
    if mode not in ("campaign", "endless"):
        raise ValueError("Invalid game mode")
    if difficulty not in DIFFICULTIES:
        raise ValueError("Invalid difficulty")
    if personality not in PERSONALITIES:
        raise ValueError("Invalid rival personality")

    state = {
        "user_id": int(user_id),
        "mode": mode,
        "difficulty": difficulty,
        "day": 1,
        "ap": 3,
        "health": 100,
        "food": 12,
        "water": 12,
        "wood": 8,
        "stone": 4,
        "metal": 2,
        "energy": 8,
        "base_level": 1,
        "research": 0,
        "discoveries": 0,
        "score": 0,
        "personality": personality,
        "rival_score": 0,
        "rival_base": 1,
        "rival_research": 0,
        "rival_resources": 10,
        "nexus_memory": {
            "explore": 0,
            "build": 0,
            "research": 0,
            "gather": 0,
            "rest": 0,
        },
        "event": None,
        "event_history": [],
        "achievements": [],
        "status": "active",
        "created_at": int(time.time()),
    }
    save_game(user_id, state)
    return state


def player_pattern(state):
    memory = state["nexus_memory"]
    if not memory or max(memory.values()) == 0:
        return "Your behaviour is not yet known."
    action = max(memory, key=memory.get)
    return f"NEXUS has noticed your {action.upper()} strategy."


def status_text(state):
    mode = state["mode"].upper()
    day = state["day"]
    limit = "10" if state["mode"] == "campaign" else "∞"
    return (
        f"🧬 EVOLUTION: AI SURVIVAL\n"
        f"📅 Day {day}/{limit}  |  {mode}\n"
        f"⚙️ Difficulty: {state['difficulty'].upper()}\n\n"
        f"❤️ Health: {state['health']}/100\n"
        f"🍎 Food: {state['food']}  |  💧 Water: {state['water']}\n"
        f"🪵 Wood: {state['wood']}  |  🪨 Stone: {state['stone']}\n"
        f"🔩 Metal: {state['metal']}  |  ⚡ Energy: {state['energy']}\n\n"
        f"🏕️ Base: {BASES[state['base_level'] - 1]}\n"
        f"🔬 Research: {state['research']}  |  Discoveries: {state['discoveries']}\n"
        f"🏆 Your score: {state['score']}\n"
        f"🤖 VORTEX score: {state['rival_score']}\n\n"
        f"🧠 {player_pattern(state)}\n"
        f"🎯 Action points remaining: {state['ap']}"
    )


def add_resource(state, name, amount):
    state[name] = max(0, state.get(name, 0) + amount)


def nexus_event(state):
    memory = state["nexus_memory"]
    common = max(memory, key=memory.get)
    difficulty = DIFFICULTIES[state["difficulty"]]["hazard"]

    events = [
        {
            "title": "🌩️ UNSTABLE WEATHER",
            "description": "NEXUS detects a powerful weather shift near your base.",
            "choices": {
                "prepare": ("Spend 2 wood to reinforce your shelter.", {"wood": -2, "health": 5}),
                "wait": ("Conserve resources and wait it out.", {"health": -int(8 * difficulty)}),
            },
        },
        {
            "title": "🔬 UNKNOWN SIGNAL",
            "description": "A mysterious signal is coming from beyond the forest.",
            "choices": {
                "investigate": ("Investigate the signal.", {"energy": -2, "research": 2, "discoveries": 1}),
                "ignore": ("Ignore it and conserve energy.", {"energy": 2}),
            },
        },
        {
            "title": "📦 ABANDONED SUPPLY CACHE",
            "description": "You discover an old supply cache.",
            "choices": {
                "collect": ("Collect the supplies.", {"food": 4, "water": 3, "metal": 1}),
                "study": ("Study the technology.", {"research": 2, "energy": -1}),
            },
        },
        {
            "title": "🤖 NEXUS EXPERIMENT",
            "description": "NEXUS has created an unexpected survival challenge.",
            "choices": {
                "accept": ("Accept the challenge.", {"score": 12, "research": 1, "health": -int(5 * difficulty)}),
                "decline": ("Decline and protect your supplies.", {"food": 1}),
            },
        },
    ]

    if common == "explore":
        events.insert(0, {
            "title": "🧭 UNCHARTED TERRITORY",
            "description": "Your frequent expeditions have attracted NEXUS's attention.",
            "choices": {
                "explore": ("Continue exploring.", {"discoveries": 1, "metal": 1, "health": -int(5 * difficulty)}),
                "return": ("Return safely.", {"food": 2, "water": 1}),
            },
        })
    elif common == "build":
        events.insert(0, {
            "title": "🏗️ STRUCTURAL CHALLENGE",
            "description": "NEXUS is testing the stability of your growing base.",
            "choices": {
                "repair": ("Use 2 wood to reinforce your base.", {"wood": -2, "score": 8}),
                "adapt": ("Find a smarter way to protect it.", {"research": 1, "energy": -1}),
            },
        })
    elif common == "research":
        events.insert(0, {
            "title": "🧪 RESEARCH BREAKTHROUGH",
            "description": "Your research pattern has revealed a new possibility.",
            "choices": {
                "continue": ("Continue the experiment.", {"research": 3, "energy": -2}),
                "store": ("Save the discovery for later.", {"score": 5, "energy": 1}),
            },
        })

    return random.choice(events)


def apply_effects(state, effects):
    for key, amount in effects.items():
        if key in ("food", "water", "wood", "stone", "metal", "energy"):
            add_resource(state, key, amount)
        elif key == "health":
            state["health"] = max(0, min(100, state["health"] + amount))
        elif key in ("research", "discoveries", "score"):
            state[key] += amount


def start_event(state):
    state["event"] = nexus_event(state)
    state["event_history"].append(state["event"]["title"])


def rival_turn(state):
    difficulty = DIFFICULTIES[state["difficulty"]]["rival"]
    personality = state["personality"]
    bonus = max(1, int(5 * difficulty))

    if personality == "Explorer":
        state["rival_score"] += bonus + 3
        state["rival_resources"] += 2
    elif personality == "Builder":
        state["rival_base"] = min(5, state["rival_base"] + 1)
        state["rival_score"] += bonus + 2
    elif personality == "Scientist":
        state["rival_research"] += 2
        state["rival_score"] += bonus + 3
    elif personality == "Aggressive":
        state["rival_score"] += bonus + 5
        state["rival_resources"] = max(0, state["rival_resources"] - 1)
    else:
        state["rival_score"] += bonus + 2
        state["rival_resources"] += 1

    return f"🤖 VORTEX ({personality}) advanced. Rival score: {state['rival_score']}."


def check_achievements(state):
    checks = [
        ("first_steps", state["day"] >= 2),
        ("first_discovery", state["discoveries"] >= 1),
        ("researcher", state["research"] >= 5),
        ("builder", state["base_level"] >= 2),
        ("survivor", state["day"] >= 5),
        ("evolution", state["base_level"] >= 5),
    ]
    unlocked = []
    for name, condition in checks:
        if condition and name not in state["achievements"]:
            state["achievements"].append(name)
            unlocked.append(name)
    return unlocked


def finish_day(state):
    config = DIFFICULTIES[state["difficulty"]]
    food_cost = config["food"]
    water_cost = config["water"]

    add_resource(state, "food", -food_cost)
    add_resource(state, "water", -water_cost)

    warnings = []
    if state["food"] == 0:
        state["health"] = max(0, state["health"] - int(10 * config["hazard"]))
        warnings.append("🍎 Food shortage reduced your health.")
    if state["water"] == 0:
        state["health"] = max(0, state["health"] - int(14 * config["hazard"]))
        warnings.append("💧 Water shortage reduced your health.")

    rival_message = rival_turn(state)

    if state["health"] <= 0:
        state["status"] = "lost"
    elif state["mode"] == "campaign" and state["day"] >= 10:
        state["status"] = "won"
    else:
        state["day"] += 1
        state["ap"] = 3
        state["event"] = None

    unlocked = check_achievements(state)
    save_game(state["user_id"], state)

    return {
        "warnings": warnings,
        "rival": rival_message,
        "achievements": unlocked,
        "status": state["status"],
    }


def choose_event(state, choice):
    event = state.get("event")
    if not event or choice not in event["choices"]:
        return False, "That event choice is no longer available."

    _, effects = event["choices"][choice]
    apply_effects(state, effects)
    state["event"] = None

    result = finish_day(state)
    save_game(state["user_id"], state)
    return True, result


def perform_action(state, action):
    if state["status"] != "active":
        return False, "This survival run has ended."
    if state.get("event"):
        return False, "Resolve the current event first."
    if state["ap"] <= 0:
        return False, "No action points left. Finish the day."
    if action not in ("explore", "gather", "build", "research", "rest", "upgrade"):
        return False, "Unknown action."

    message = ""
    memory = state["nexus_memory"]

    if action == "explore":
        if state["energy"] < 2:
            return False, "You need at least 2 energy to explore."
        state["energy"] -= 2
        state["discoveries"] += 1
        state["score"] += 10
        add_resource(state, "food", random.randint(1, 4))
        add_resource(state, "water", random.randint(0, 3))
        add_resource(state, "metal", random.randint(0, 2))
        message = "🧭 Exploration complete! You found useful supplies and knowledge."

    elif action == "gather":
        state["energy"] = max(0, state["energy"] - 1)
        add_resource(state, "food", random.randint(2, 5))
        add_resource(state, "water", random.randint(1, 4))
        add_resource(state, "wood", random.randint(1, 3))
        add_resource(state, "stone", random.randint(0, 2))
        message = "📦 You gathered essential survival resources."

    elif action == "build":
        if state["wood"] < 3 or state["stone"] < 1:
            return False, "Building requires 3 wood and 1 stone."
        state["wood"] -= 3
        state["stone"] -= 1
        state["base_level"] = min(5, state["base_level"] + 1)
        state["score"] += 15
        message = f"🏗️ Base upgraded: {BASES[state['base_level'] - 1]}!"

    elif action == "research":
        if state["energy"] < 2:
            return False, "Research requires 2 energy."
        state["energy"] -= 2
        state["research"] += random.randint(1, 3)
        state["score"] += 8
        message = "🔬 Research complete! Your technology has advanced."

    elif action == "rest":
        state["health"] = min(100, state["health"] + 15)
        state["energy"] = min(20, state["energy"] + 4)
        message = "🛌 You rested and recovered health and energy."

    elif action == "upgrade":
        if state["research"] < 3 or state["metal"] < 2:
            return False, "Technology upgrade requires 3 research and 2 metal."
        state["research"] -= 3
        state["metal"] -= 2
        state["energy"] = min(20, state["energy"] + 5)
        state["score"] += 20
        message = "⚡ Technology upgraded! Your colony is more efficient."

    memory[action] = memory.get(action, 0) + 1
    state["ap"] -= 1

    if state["ap"] == 0:
        start_event(state)
        message += "\n\n⚠️ All actions used. A NEXUS event has appeared!"

    save_game(state["user_id"], state)
    return True, message

def main_keyboard(user_id):
    saved = load_game(user_id)
    rows = [
        [InlineKeyboardButton("📖 NEW CAMPAIGN", callback_data="evo:new:campaign")],
        [InlineKeyboardButton("♾️ ENDLESS SURVIVAL", callback_data="evo:new:endless")],
    ]
    if saved and saved.get("status") == "active":
        rows.append([InlineKeyboardButton("▶️ CONTINUE GAME", callback_data="evo:continue")])
    rows.extend([
        [InlineKeyboardButton("🧠 AI LABORATORY", callback_data="evo:lab")],
        [InlineKeyboardButton("🏆 ACHIEVEMENTS", callback_data="evo:achievements")],
        [InlineKeyboardButton("📚 RULES & GUIDE", callback_data="evo:guide")],
    ])
    return InlineKeyboardMarkup(rows)


def difficulty_keyboard(mode):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🟢 EASY", callback_data=f"evo:difficulty:{mode}:easy")],
        [InlineKeyboardButton("🟡 MEDIUM", callback_data=f"evo:difficulty:{mode}:medium")],
        [InlineKeyboardButton("🔴 HARD", callback_data=f"evo:difficulty:{mode}:hard")],
        [InlineKeyboardButton("💀 EXTREME", callback_data=f"evo:difficulty:{mode}:extreme")],
        [InlineKeyboardButton("⬅️ BACK", callback_data="evo:home")],
    ])


def personality_keyboard(mode, difficulty):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🧭 Explorer", callback_data=f"evo:rival:{mode}:{difficulty}:Explorer")],
        [InlineKeyboardButton("🏗️ Builder", callback_data=f"evo:rival:{mode}:{difficulty}:Builder")],
        [InlineKeyboardButton("🔬 Scientist", callback_data=f"evo:rival:{mode}:{difficulty}:Scientist")],
        [InlineKeyboardButton("⚖️ Balanced", callback_data=f"evo:rival:{mode}:{difficulty}:Balanced")],
        [InlineKeyboardButton("⚡ Aggressive", callback_data=f"evo:rival:{mode}:{difficulty}:Aggressive")],
        [InlineKeyboardButton("🎲 RANDOM", callback_data=f"evo:rival:{mode}:{difficulty}:Random")],
    ])


def action_keyboard(state):
    rows = []

    if state.get("event"):
        event = state["event"]
        for key, (description, _) in event["choices"].items():
            rows.append([
                InlineKeyboardButton(description, callback_data=f"evo:event:{key}")
            ])
    elif state["ap"] > 0 and state["status"] == "active":
        rows = [
            [
                InlineKeyboardButton("🧭 EXPLORE", callback_data="evo:act:explore"),
                InlineKeyboardButton("📦 GATHER", callback_data="evo:act:gather"),
            ],
            [
                InlineKeyboardButton("🏗️ BUILD", callback_data="evo:act:build"),
                InlineKeyboardButton("🔬 RESEARCH", callback_data="evo:act:research"),
            ],
            [
                InlineKeyboardButton("🛌 REST", callback_data="evo:act:rest"),
                InlineKeyboardButton("⚡ UPGRADE", callback_data="evo:act:upgrade"),
            ],
        ]
    elif state["status"] == "active":
        rows.append([
            InlineKeyboardButton("🌅 FINISH DAY", callback_data="evo:finish")
        ])

    rows.extend([
        [
            InlineKeyboardButton("📊 STATUS", callback_data="evo:status"),
            InlineKeyboardButton("🤖 AI REPORT", callback_data="evo:report"),
        ],
        [InlineKeyboardButton("💾 SAVE & EXIT", callback_data="evo:exit")],
    ])
    return InlineKeyboardMarkup(rows)

def game_text(state, notice=""):
    text = status_text(state)
    if state.get("event"):
        event = state["event"]
        text += f"\n\n{event['title']}\n{event['description']}\n\nChoose your response:"
    if notice:
        text += f"\n\n{notice}"
    if state["status"] == "won":
        text += "\n\n🏆 CAMPAIGN COMPLETE! You survived all 10 days!"
    elif state["status"] == "lost":
        text += "\n\n🌌 SURVIVAL ENDED. Your colony could not continue."
    return text


def guide_text():
    return (
        "📚 EVOLUTION: AI SURVIVAL — GUIDE\n\n"
        "🎯 Goal: Build a thriving colony and outscore VORTEX.\n\n"
        "• You get 3 action points each day.\n"
        "• Explore to discover supplies and new locations.\n"
        "• Gather food, water, wood and stone.\n"
        "• Build to improve your base.\n"
        "• Research to unlock technology upgrades.\n"
        "• Rest to recover health and energy.\n"
        "• Resolve NEXUS events before ending the day.\n"
        "• VORTEX develops its rival colony every day.\n\n"
        "📖 Campaign lasts 10 days.\n"
        "♾️ Endless mode continues until your health reaches zero.\n"
        "💾 Progress saves automatically after actions."
    )


def lab_text(state):
    return (
        "🧠 AI LABORATORY\n\n"
        "NEXUS — Adaptive World Intelligence\n"
        f"Observed pattern: {player_pattern(state)}\n"
        "NEXUS changes event selection based on your actions.\n\n"
        "VORTEX — Competitive Rival Intelligence\n"
        f"Personality: {state['personality']}\n"
        f"Rival base level: {state['rival_base']}\n"
        f"Rival research: {state['rival_research']}\n"
        f"Rival score: {state['rival_score']}\n\n"
        "Both systems progress as your survival days advance."
    )


def achievements_text(state):
    names = {
        "first_steps": "🚶 First Steps — Reach Day 2",
        "first_discovery": "🧭 Discover something new",
        "researcher": "🔬 Research level 5",
        "builder": "🏗️ Upgrade your base",
        "survivor": "🏕️ Reach Day 5",
        "evolution": "🧬 Build the Evolution Station",
    }
    unlocked = state["achievements"]
    lines = [f"{'✅' if key in unlocked else '🔒'} {value}" for key, value in names.items()]
    return "🏆 ACHIEVEMENTS\n\n" + "\n".join(lines)


def home_text():
    return (
        "🧬 EVOLUTION: AI SURVIVAL\n\n"
        "A new world. Two intelligent rivals. One survival challenge.\n\n"
        "NEXUS controls the adaptive world.\n"
        "VORTEX competes with your colony.\n\n"
        "Choose your survival mode:"
    )


from telegram import InlineKeyboardButton, InlineKeyboardMarkup


async def evolution_callback(update, context):
    q = update.callback_query
    uid = q.from_user.id
    data = q.data

    try:
        if data == "select:evolution" or data == "evo:home":
            await q.answer()
            await q.edit_message_text(home_text(), reply_markup=main_keyboard(uid))
            return

        parts = data.split(":")

        if parts[:2] == ["evo", "new"] and len(parts) == 3:
            mode = parts[2]
            if mode not in ("campaign", "endless"):
                raise ValueError("Invalid mode")
            await q.answer()
            await q.edit_message_text(
                f"🧬 {mode.upper()} SURVIVAL\n\nChoose your difficulty:",
                reply_markup=difficulty_keyboard(mode),
            )
            return

        if parts[:2] == ["evo", "difficulty"] and len(parts) == 4:
            mode, difficulty = parts[2], parts[3]
            if mode not in ("campaign", "endless") or difficulty not in DIFFICULTIES:
                raise ValueError("Invalid difficulty")
            await q.answer()
            await q.edit_message_text(
                "🤖 Choose your VORTEX rival personality:",
                reply_markup=personality_keyboard(mode, difficulty),
            )
            return

        if parts[:2] == ["evo", "rival"] and len(parts) == 5:
            mode, difficulty, personality = parts[2], parts[3], parts[4]
            if personality == "Random":
                personality = random.choice(PERSONALITIES)
            state = new_game(uid, mode, difficulty, personality)
            await q.answer("Survival started!")
            await q.edit_message_text(
                game_text(state, "🌍 Your survival journey begins!"),
                reply_markup=action_keyboard(state),
            )
            return

        if data == "evo:continue":
            state = load_game(uid)
            if not state or state.get("status") != "active":
                await q.answer("No active saved game found.", show_alert=True)
                return
            await q.answer("Game resumed!")
            await q.edit_message_text(game_text(state), reply_markup=action_keyboard(state))
            return

        if data == "evo:guide":
            await q.answer()
            await q.edit_message_text(
                guide_text(),
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ BACK", callback_data="evo:home")]
                ]),
            )
            return

        if data in ("evo:lab", "evo:achievements"):
            state = load_game(uid)
            if not state:
                await q.answer("Start a survival game first.", show_alert=True)
                return
            content = lab_text(state) if data == "evo:lab" else achievements_text(state)
            await q.answer()
            await q.edit_message_text(
                content,
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("⬅️ BACK TO GAME", callback_data="evo:continue")],
                    [InlineKeyboardButton("🏠 HOME", callback_data="evo:home")],
                ]),
            )
            return

        if data == "evo:exit":
            await q.answer("Progress saved automatically.")
            await q.edit_message_text(
                "💾 Your Evolution progress is saved.\nYou can continue whenever you're ready.",
                reply_markup=main_keyboard(uid),
            )
            return

        if data.startswith("evo:"):
            state = load_game(uid)
            if not state:
                await q.answer("Start a game first.", show_alert=True)
                return

            if data == "evo:status":
                await q.answer()
                await q.edit_message_text(game_text(state), reply_markup=action_keyboard(state))
                return

            if data == "evo:report":
                await q.answer()
                await q.edit_message_text(
                    lab_text(state),
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("⬅️ BACK TO GAME", callback_data="evo:status")]
                    ]),
                )
                return

            if parts[:2] == ["evo", "act"] and len(parts) == 3:
                ok, result = perform_action(state, parts[2])
                if not ok:
                    await q.answer(result, show_alert=True)
                    return
                await q.answer()
                await q.edit_message_text(
                    game_text(state, result),
                    reply_markup=action_keyboard(state),
                )
                return

            if parts[:2] == ["evo", "event"] and len(parts) == 3:
                ok, result = choose_event(state, parts[2])
                if not ok:
                    await q.answer(result, show_alert=True)
                    return
                notice = (
                    "\n".join(result["warnings"])
                    + ("\n" if result["warnings"] else "")
                    + result["rival"]
                )
                if result["achievements"]:
                    notice += "\n🏆 Unlocked: " + ", ".join(result["achievements"])
                await q.answer("Event resolved!")
                await q.edit_message_text(
                    game_text(state, notice),
                    reply_markup=action_keyboard(state),
                )
                return

            if data == "evo:finish":
                if state.get("event"):
                    await q.answer("Resolve the NEXUS event first.", show_alert=True)
                    return
                if state["ap"] != 0:
                    await q.answer("Use all 3 action points first.", show_alert=True)
                    return
                start_event(state)
                save_game(uid, state)
                await q.answer("NEXUS event generated!")
                await q.edit_message_text(
                    game_text(state),
                    reply_markup=action_keyboard(state),
                )
                return

        await q.answer("Unknown Evolution action.", show_alert=True)

    except Exception as exc:
        print(f"Evolution callback error: {type(exc).__name__}: {exc}")
        try:
            await q.answer("Something went wrong. Your saved progress is protected.", show_alert=True)
        except Exception:
            pass
