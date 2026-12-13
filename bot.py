import os, uuid, random, json, hmac, hashlib, time
from urllib.parse import parse_qsl
from aiohttp import web
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from telegram import InputMediaPhoto, WebAppInfo
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.error import BadRequest
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from evolution import evolution_callback
from atlas_game import new_game as atlas_new_game, join_game as atlas_join_game, start_game as atlas_start_game, submit_place as atlas_submit_place, choose_place as atlas_choose_place, lose_life as atlas_lose_life, current_player as atlas_current_player
from atlas_runtime import atlas_callback, atlas_message, atlas_schedule_turn


def td_pools():
    truths = ['What is one thing you wish people understood about your friendship?', 'When did you last have to rethink your opinion about friendship?', 'What is the hardest lesson you have learned about friendship?', 'What quality do you value most when it comes to friendship?', 'What is one mistake that changed how you approach friendship?', 'What would you improve about the way you handle friendship?', 'Have you ever stayed quiet when you should have spoken about friendship?', 'What is one situation that tested your understanding of friendship?', 'What advice would you give someone struggling with friendship?', 'What is one decision you would make differently regarding friendship?', 'What is one thing you wish people understood about your trust?', 'When did you last have to rethink your opinion about trust?', 'What is the hardest lesson you have learned about trust?', 'What quality do you value most when it comes to trust?', 'What is one mistake that changed how you approach trust?', 'What would you improve about the way you handle trust?', 'Have you ever stayed quiet when you should have spoken about trust?', 'What is one situation that tested your understanding of trust?', 'What advice would you give someone struggling with trust?', 'What is one decision you would make differently regarding trust?', 'What is one thing you wish people understood about your honesty?', 'When did you last have to rethink your opinion about honesty?', 'What is the hardest lesson you have learned about honesty?', 'What quality do you value most when it comes to honesty?', 'What is one mistake that changed how you approach honesty?', 'What would you improve about the way you handle honesty?', 'Have you ever stayed quiet when you should have spoken about honesty?', 'What is one situation that tested your understanding of honesty?', 'What advice would you give someone struggling with honesty?', 'What is one decision you would make differently regarding honesty?', 'What is one thing you wish people understood about your confidence?', 'When did you last have to rethink your opinion about confidence?', 'What is the hardest lesson you have learned about confidence?', 'What quality do you value most when it comes to confidence?', 'What is one mistake that changed how you approach confidence?', 'What would you improve about the way you handle confidence?', 'Have you ever stayed quiet when you should have spoken about confidence?', 'What is one situation that tested your understanding of confidence?', 'What advice would you give someone struggling with confidence?', 'What is one decision you would make differently regarding confidence?', 'What is one thing you wish people understood about your regret?', 'When did you last have to rethink your opinion about regret?', 'What is the hardest lesson you have learned about regret?', 'What quality do you value most when it comes to regret?', 'What is one mistake that changed how you approach regret?', 'What would you improve about the way you handle regret?', 'Have you ever stayed quiet when you should have spoken about regret?', 'What is one situation that tested your understanding of regret?', 'What advice would you give someone struggling with regret?', 'What is one decision you would make differently regarding regret?', 'What is one thing you wish people understood about your decisions?', 'When did you last have to rethink your opinion about decisions?', 'What is the hardest lesson you have learned about decisions?', 'What quality do you value most when it comes to decisions?', 'What is one mistake that changed how you approach decisions?', 'What would you improve about the way you handle decisions?', 'Have you ever stayed quiet when you should have spoken about decisions?', 'What is one situation that tested your understanding of decisions?', 'What advice would you give someone struggling with decisions?', 'What is one decision you would make differently regarding decisions?', 'What is one thing you wish people understood about your ambition?', 'When did you last have to rethink your opinion about ambition?', 'What is the hardest lesson you have learned about ambition?', 'What quality do you value most when it comes to ambition?', 'What is one mistake that changed how you approach ambition?', 'What would you improve about the way you handle ambition?', 'Have you ever stayed quiet when you should have spoken about ambition?', 'What is one situation that tested your understanding of ambition?', 'What advice would you give someone struggling with ambition?', 'What is one decision you would make differently regarding ambition?', 'What is one thing you wish people understood about your family?', 'When did you last have to rethink your opinion about family?', 'What is the hardest lesson you have learned about family?', 'What quality do you value most when it comes to family?', 'What is one mistake that changed how you approach family?', 'What would you improve about the way you handle family?', 'Have you ever stayed quiet when you should have spoken about family?', 'What is one situation that tested your understanding of family?', 'What advice would you give someone struggling with family?', 'What is one decision you would make differently regarding family?', 'What is one thing you wish people understood about your respect?', 'When did you last have to rethink your opinion about respect?', 'What is the hardest lesson you have learned about respect?', 'What quality do you value most when it comes to respect?', 'What is one mistake that changed how you approach respect?', 'What would you improve about the way you handle respect?', 'Have you ever stayed quiet when you should have spoken about respect?', 'What is one situation that tested your understanding of respect?', 'What advice would you give someone struggling with respect?', 'What is one decision you would make differently regarding respect?', 'What is one thing you wish people understood about your personal growth?', 'When did you last have to rethink your opinion about personal growth?', 'What is the hardest lesson you have learned about personal growth?', 'What quality do you value most when it comes to personal growth?', 'What is one mistake that changed how you approach personal growth?', 'What would you improve about the way you handle personal growth?', 'Have you ever stayed quiet when you should have spoken about personal growth?', 'What is one situation that tested your understanding of personal growth?', 'What advice would you give someone struggling with personal growth?', 'What is one decision you would make differently regarding personal growth?']
    dares = ['Give a 30-second speech about the importance of gratitude.', 'Share three practical ways to improve gratitude.', 'Explain a real-life situation where gratitude matters.', 'Give the group one useful tip related to gratitude.', 'Describe a challenge that can help someone practise gratitude.', 'Make up a short motivational quote about gratitude.', 'Explain gratitude without using the word itself.', 'Give an example of how a student can practise gratitude.', 'Ask another player one thoughtful question about gratitude.', 'Speak for 30 seconds as if you are teaching someone about gratitude.', 'Give a 30-second speech about the importance of confidence.', 'Share three practical ways to improve confidence.', 'Explain a real-life situation where confidence matters.', 'Give the group one useful tip related to confidence.', 'Describe a challenge that can help someone practise confidence.', 'Make up a short motivational quote about confidence.', 'Explain confidence without using the word itself.', 'Give an example of how a student can practise confidence.', 'Ask another player one thoughtful question about confidence.', 'Speak for 30 seconds as if you are teaching someone about confidence.', 'Give a 30-second speech about the importance of communication.', 'Share three practical ways to improve communication.', 'Explain a real-life situation where communication matters.', 'Give the group one useful tip related to communication.', 'Describe a challenge that can help someone practise communication.', 'Make up a short motivational quote about communication.', 'Explain communication without using the word itself.', 'Give an example of how a student can practise communication.', 'Ask another player one thoughtful question about communication.', 'Speak for 30 seconds as if you are teaching someone about communication.', 'Give a 30-second speech about the importance of creativity.', 'Share three practical ways to improve creativity.', 'Explain a real-life situation where creativity matters.', 'Give the group one useful tip related to creativity.', 'Describe a challenge that can help someone practise creativity.', 'Make up a short motivational quote about creativity.', 'Explain creativity without using the word itself.', 'Give an example of how a student can practise creativity.', 'Ask another player one thoughtful question about creativity.', 'Speak for 30 seconds as if you are teaching someone about creativity.', 'Give a 30-second speech about the importance of teamwork.', 'Share three practical ways to improve teamwork.', 'Explain a real-life situation where teamwork matters.', 'Give the group one useful tip related to teamwork.', 'Describe a challenge that can help someone practise teamwork.', 'Make up a short motivational quote about teamwork.', 'Explain teamwork without using the word itself.', 'Give an example of how a student can practise teamwork.', 'Ask another player one thoughtful question about teamwork.', 'Speak for 30 seconds as if you are teaching someone about teamwork.', 'Give a 30-second speech about the importance of kindness.', 'Share three practical ways to improve kindness.', 'Explain a real-life situation where kindness matters.', 'Give the group one useful tip related to kindness.', 'Describe a challenge that can help someone practise kindness.', 'Make up a short motivational quote about kindness.', 'Explain kindness without using the word itself.', 'Give an example of how a student can practise kindness.', 'Ask another player one thoughtful question about kindness.', 'Speak for 30 seconds as if you are teaching someone about kindness.', 'Give a 30-second speech about the importance of problem-solving.', 'Share three practical ways to improve problem-solving.', 'Explain a real-life situation where problem-solving matters.', 'Give the group one useful tip related to problem-solving.', 'Describe a challenge that can help someone practise problem-solving.', 'Make up a short motivational quote about problem-solving.', 'Explain problem-solving without using the word itself.', 'Give an example of how a student can practise problem-solving.', 'Ask another player one thoughtful question about problem-solving.', 'Speak for 30 seconds as if you are teaching someone about problem-solving.', 'Give a 30-second speech about the importance of self-awareness.', 'Share three practical ways to improve self-awareness.', 'Explain a real-life situation where self-awareness matters.', 'Give the group one useful tip related to self-awareness.', 'Describe a challenge that can help someone practise self-awareness.', 'Make up a short motivational quote about self-awareness.', 'Explain self-awareness without using the word itself.', 'Give an example of how a student can practise self-awareness.', 'Ask another player one thoughtful question about self-awareness.', 'Speak for 30 seconds as if you are teaching someone about self-awareness.', 'Give a 30-second speech about the importance of listening.', 'Share three practical ways to improve listening.', 'Explain a real-life situation where listening matters.', 'Give the group one useful tip related to listening.', 'Describe a challenge that can help someone practise listening.', 'Make up a short motivational quote about listening.', 'Explain listening without using the word itself.', 'Give an example of how a student can practise listening.', 'Ask another player one thoughtful question about listening.', 'Speak for 30 seconds as if you are teaching someone about listening.', 'Give a 30-second speech about the importance of leadership.', 'Share three practical ways to improve leadership.', 'Explain a real-life situation where leadership matters.', 'Give the group one useful tip related to leadership.', 'Describe a challenge that can help someone practise leadership.', 'Make up a short motivational quote about leadership.', 'Explain leadership without using the word itself.', 'Give an example of how a student can practise leadership.', 'Ask another player one thoughtful question about leadership.', 'Speak for 30 seconds as if you are teaching someone about leadership.']
    return truths, dares


games = {}
last_impostor = {}
streaks = {}
arena_rooms = {}



def bsai_place():
    board=set()
    for length in (3,2,2):
        while True:
            horizontal=random.choice((True,False))
            r=random.randrange(6)
            c=random.randrange(6)
            cells={(r+(i if not horizontal else 0),c+(i if horizontal else 0)) for i in range(length)}
            if all(0<=x<6 and 0<=y<6 for x,y in cells) and not cells & board:
                board.update(cells)
                break
    return {r*6+c for r,c in board}

def bsai_start(g,difficulty):
    g.update({
        "type":"bsai","difficulty":difficulty,
        "bsai_player":bsai_place(),"bsai_ai":bsai_place(),
        "bsai_shots":set(),"bsai_hits":set(),
        "bsai_ai_shots":set(),"bsai_ai_hits":set(),
        "bsai_targets":[],"bsai_over":False
    })

def bsai_keyboard(g):
    rows=[]
    for r in range(6):
        row=[]
        for c in range(6):
            i=r*6+c
            label="💥" if i in g["bsai_hits"] else "○" if i in g["bsai_shots"] else "·"
            row.append(InlineKeyboardButton(label,callback_data=f"bsai:shot:{i}"))
        rows.append(row)
    return InlineKeyboardMarkup(rows)

def bsai_ai_turn(g):
    available=set(range(36))-g["bsai_ai_shots"]
    if g["difficulty"]=="easy" or not g["bsai_targets"]:
        shot=random.choice(tuple(available))
    else:
        choices=[x for x in g["bsai_targets"] if x in available]
        shot=choices[0] if choices else random.choice(tuple(available))
    g["bsai_targets"]=[x for x in g["bsai_targets"] if x!=shot]
    g["bsai_ai_shots"].add(shot)
    if shot in g["bsai_player"]:
        g["bsai_ai_hits"].add(shot)
        if g["difficulty"]!="easy":
            r,c=divmod(shot,6)
            g["bsai_targets"] += [rr*6+cc for rr,cc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)) if 0<=rr<6 and 0<=cc<6 and rr*6+cc not in g["bsai_ai_shots"]]
    return shot


def penai_start(g,difficulty):
    g.update({
        "type":"penai","difficulty":difficulty,
        "round":0,"score":0,"ai_score":0,
        "phase":"player_shoot","history":[],"over":False
    })

def penai_shot(g,direction):
    directions=("left","center","right")
    if direction not in directions or g["over"]:
        return "invalid"

    if g["phase"]=="player_shoot":
        keeper=random.choice(directions)
        saved=(keeper==direction)
        if not saved:
            g["score"]+=1
        g["last"]={
            "phase":"player","shot":direction,"dive":keeper,
            "result":"🧤 SAVED!" if saved else "⚽ GOAL!"
        }
        g["phase"]="ai_shoot"
    else:
        shot=random.choice(directions)
        saved=(shot==direction)
        if not saved:
            g["ai_score"]+=1
        g["last"]={
            "phase":"ai","shot":shot,"dive":direction,
            "result":"🧤 YOU SAVED IT!" if saved else "🤖 AI SCORES!"
        }
        g["history"].append(g["last"].copy())
        g["round"]+=1
        g["phase"]="player_shoot"
        if g["round"]>=5 and g["score"]!=g["ai_score"]:
            g["over"]=True

    return g["last"]["result"]

def penai_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ LEFT",callback_data="penai:shot:left")],
        [InlineKeyboardButton("⏺ CENTER",callback_data="penai:shot:center")],
        [InlineKeyboardButton("➡️ RIGHT",callback_data="penai:shot:right")]
    ])

def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 SINGLE PLAYER", callback_data="select:single_menu")],
        [InlineKeyboardButton("👥 MULTIPLAYER", callback_data="select:multi_menu")],
    ])

def category_menu(single):
    items = (
        [("💣 Minesweeper","mine"),("🔢 2048 Puzzle","2048"),("🕵️ Detective Mystery","detective"),("🚢 Battleship vs AI","bsai"),("⚽ Penalty vs AI","penai"),("🧬 Evolution: AI Survival","evolution"),("🎮 XO ARCADE","arcade")]
        if single else
        [("❌⭕ Tic-Tac-Toe","ttt"),("✊ Rock Paper Scissors","rps"),
         ("🔢 Number Guessing Battle","num"),("🔥 Truth or Dare","td"),
         ("🕵️ Impostor","impostor"),("🕵️ WHO AM I?","whoami"),
         ("🚢 Battleship","battleship"),("🌍 Atlas World","atlas")]
    )
    rows=[[InlineKeyboardButton(label,callback_data=f"select:{key}")] for label,key in items]
    rows.append([InlineKeyboardButton("⬅️ BACK",callback_data="select:main_menu")])
    return InlineKeyboardMarkup(rows)

def join_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎮 JOIN GAME", callback_data="join")],
    ])

def rps_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✊ Rock", callback_data="rps:rock"),
         InlineKeyboardButton("✋ Paper", callback_data="rps:paper"),
         InlineKeyboardButton("✌️ Scissors", callback_data="rps:scissors")],
    ])

def board(g):
    rows = []
    for r in range(3):
        rows.append([
            InlineKeyboardButton(
                g["b"][r*3+c] or "⬜",
                callback_data=f"move:{g['id']}:{r*3+c}"
            ) for c in range(3)
        ])
    return InlineKeyboardMarkup(rows)

def check(b):
    lines = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
    for a,c,d in lines:
        if b[a] and b[a] == b[c] == b[d]:
            return b[a]
    return "DRAW" if all(b) else None

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    if chat.type not in ("group", "supergroup"):
        await update.message.reply_text("Add XO to a group to play!")
        return
    if chat.id in games:
        await update.message.reply_text("A match is already active in this group!")
        return

    g = {
        "id": uuid.uuid4().hex[:8],
        "creator": update.effective_user.id,
        "chat": chat.id
    }
    games[chat.id] = g
    msg = await update.message.reply_text(
        "🎮 XO GAME ARENA\n\nWhich game do you want to play?",
        reply_markup=menu()
    )
    g["message"] = msg.message_id


def render_ludo_poster(g):
    W = H = 800
    img = Image.new("RGB", (W, H), "#101827")
    d = ImageDraw.Draw(img)
    font = ImageFont.load_default()

    colors = ["#ef4444", "#22c55e", "#eab308", "#3b82f6"]
    names = ["RED", "GREEN", "YELLOW", "BLUE"]

    d.rounded_rectangle((18, 18, 782, 782), radius=35, fill="#f8fafc")
    d.text((400, 42), "LUDO MINI ARENA", fill="#172554", anchor="mm", font=font)
    d.text((400, 72), "LIVE GAME BOARD", fill="#475569", anchor="mm", font=font)

    # Four player home areas
    homes = [(45, 115, 245, 285), (555, 115, 755, 285),
             (45, 515, 245, 685), (555, 515, 755, 685)]
    home_centres = [(145, 200), (655, 200), (145, 600), (655, 600)]

    for i, (x1, y1, x2, y2) in enumerate(homes):
        d.rounded_rectangle((x1, y1, x2, y2), radius=22,
                            fill=colors[i], outline="#1e293b", width=4)
        d.text(((x1+x2)//2, y1+22), names[i], fill="white",
               anchor="mm", font=font)
        for j in range(4):
            x = x1 + 55 + (j % 2) * 90
            y = y1 + 75 + (j // 2) * 65
            d.ellipse((x-19, y-19, x+19, y+19),
                      fill="#ffffff", outline="#1e293b", width=3)

    # Twenty spaces on a circular race track
    cx, cy, rx, ry = 400, 400, 220, 220
    coords = []
    for i in range(20):
        import math
        a = -math.pi/2 + 2*math.pi*i/20
        coords.append((cx + rx*math.cos(a), cy + ry*math.sin(a)))

    for i, (x, y) in enumerate(coords):
        r = 24
        fill = "#fde68a" if i in {0, 5, 10, 15} else "#e2e8f0"
        d.ellipse((x-r, y-r, x+r, y+r), fill=fill,
                  outline="#334155", width=3)
        d.text((x, y), str(i), fill="#0f172a", anchor="mm", font=font)

    d.ellipse((325, 325, 475, 475), fill="#172554", outline="#0f172a", width=5)
    d.text((400, 375), "FINISH", fill="white", anchor="mm", font=font)
    d.text((400, 420), "🏁", fill="white", anchor="mm", font=font)

    players = g.get("players", [])
    positions = g.get("positions", {})
    for pi, uid in enumerate(players):
        col = colors[pi % 4]
        for ti, pos in enumerate(positions.get(uid, [-1]*4)):
            if pos == -1:
                hx, hy = home_centres[pi % 4]
                x = hx + (-25 if ti % 2 == 0 else 25)
                y = hy + (-20 if ti < 2 else 20)
            elif pos >= 20:
                x = 400 + (ti % 2 * 24 - 12)
                y = 400 + (ti // 2 * 24 - 12)
            else:
                x, y = coords[pos]
                x += (ti % 2 * 13 - 6)
                y += (ti // 2 * 13 - 6)
            d.ellipse((x-13, y-13, x+13, y+13),
                      fill=col, outline="#111827", width=3)
            d.text((x, y), str(ti+1), fill="white",
                   anchor="mm", font=font)

    # Player legend
    for i, uid in enumerate(players):
        y = 720 + (i//2)*22
        x = 75 + (i%2)*350
        d.ellipse((x, y-7, x+14, y+7), fill=colors[i % 4])
        d.text((x+22, y), str(g["names"].get(uid, "Player"))[:24],
               fill="#0f172a", anchor="lm", font=font)

    out = BytesIO()
    img.save(out, format="PNG")
    out.name = "ludo_board.png"
    out.seek(0)
    return out


async def show_ludo(q, g, caption, keyboard=None):
    poster = render_ludo_poster(g)
    if q.message.photo:
        await q.edit_message_media(
            media=InputMediaPhoto(media=poster, caption=caption),
            reply_markup=keyboard
        )
    else:
        await q.message.delete()
        sent = await q.message.get_bot().send_photo(
            chat_id=q.message.chat_id, photo=poster,
            caption=caption, reply_markup=keyboard
        )
        g["message"] = sent.message_id


BS_SIZE = 6
BS_FLEET = (3, 2, 2)

def battleship_private_board(g, uid):
    board=g["bs_boards"][uid]
    rows=[]
    for r in range(6):
        cells=[]
        for c in range(6):
            i=r*6+c
            if i in board["hits"]: mark="💥"
            elif i in board["misses"]: mark="○"
            elif i in board["occupied"]: mark="X"
            else: mark="·"
            cells.append(mark)
        rows.append(" ".join(cells))
    return "🚢 YOUR FLEET\n\n"+"\n".join(rows)+"\n\nX Ship  💥 Hit  ○ Miss  · Water"

def battleship_place_keyboard(g,uid):
    board=g["bs_boards"][uid]
    rows=[]
    for r in range(6):
        row=[]
        for c in range(6):
            i=r*6+c
            row.append(InlineKeyboardButton("X" if i in board["occupied"] else "·",
                callback_data=f"bs:place:{g['bs_chat']}:{g['id']}:{i}"))
        rows.append(row)
    rows.append([InlineKeyboardButton("↻ Rotate H/V",
        callback_data=f"bs:rotate:{g['bs_chat']}:{g['id']}")])
    return InlineKeyboardMarkup(rows)

def battleship_attack_keyboard(g,uid):
    results=g["bs_results"][uid]
    rows=[]
    for r in range(6):
        row=[]
        for c in range(6):
            i=r*6+c
            label="💥" if results.get(i) is True else "○" if results.get(i) is False else "·"
            row.append(InlineKeyboardButton(label,callback_data=f"bs:shot:{g['id']}:{i}"))
        rows.append(row)
    return InlineKeyboardMarkup(rows)

async def battleship_update_private_board(context,g,uid):
    mid=g["bs_private_messages"].get(uid)
    if mid:
        board=g["bs_boards"][uid]
        if board["ready"]:
            text=battleship_private_board(g,uid)+"\n\nFleet ready. Wait for opponent."
            markup=None
        else:
            text=battleship_private_board(g,uid)+f"\n\nPlace ship {board['index']+1}/3 (length {BS_FLEET[board['index']]})"
            markup=battleship_place_keyboard(g,uid)
        await context.bot.edit_message_text(chat_id=uid,message_id=mid,text=text,reply_markup=markup)


def detective_poster():
    im = Image.new("RGB", (960, 540), (10, 17, 32))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((28, 28, 932, 512), radius=28, fill=(20, 32, 52), outline=(190, 151, 76), width=5)
    d.text((75, 72), "XO INVESTIGATION UNIT", fill=(220, 184, 112))
    d.text((75, 145), "CASE FILE", fill=(245, 245, 235))
    d.text((75, 205), "A NEW MYSTERY", fill=(220, 184, 112))
    d.line((75, 260, 885, 260), fill=(190, 151, 76), width=3)
    d.text((75, 300), "THREE SUSPECTS. THREE CLUES.", fill=(235, 240, 248))
    d.text((75, 350), "ONE PERSON IS LYING.", fill=(235, 240, 248))
    d.ellipse((700, 290, 850, 440), outline=(220, 184, 112), width=12)
    d.line((825, 420, 890, 485), fill=(220, 184, 112), width=18)
    d.text((75, 445), "LOOK CLOSER. THINK CAREFULLY.", fill=(150, 180, 205))
    out = BytesIO()
    im.save(out, format="PNG")
    out.seek(0)
    out.name = "detective_case.png"
    return out


DETECTIVE_CASES = [{'title': 'THE MISSING SAPPHIRE',
  'story': 'A priceless sapphire vanished from a locked gallery.',
  'suspects': ['Mira - Curator', 'Arjun - Butler', 'Dev - Guard'],
  'clues': ['The display lock is intact; a spare key is missing.',
            "Blue sealing wax matching the key's seal is on Mira's sleeve.",
            "The guard's log shows Mira entered after claiming she had left."],
  'answer': 0,
  'explanation': 'Mira used the missing key. The wax and false timeline expose her.'},
 {'title': 'THE VANISHING TROPHY',
  'story': 'A school championship trophy disappeared from its cabinet.',
  'suspects': ['Rohan - Captain', 'Nisha - Coach', 'Kabir - Cleaner'],
  'clues': ['The cabinet was opened with an access card.',
            "Rohan's card was used during practice.",
            'A witness saw Rohan near the cabinet.'],
  'answer': 0,
  'explanation': "Rohan's access record and the witness account match."},
 {'title': 'THE MIDNIGHT MANUSCRIPT',
  'story': 'A rare manuscript vanished from the library archive.',
  'suspects': ['Neel - Visitor', 'Isha - Librarian', 'Tara - Researcher'],
  'clues': ['The archive window was locked from inside.',
            'The visitor log shows Neel returned after closing.',
            "A torn entry pass bearing Neel's name was found inside."],
  'answer': 0,
  'explanation': "Neel's late visit and entry pass identify him."},
 {'title': 'THE MUSEUM DIAMOND',
  'story': 'A museum diamond disappeared during a private event.',
  'suspects': ['Aarav - Host', 'Zoya - Guest', 'Vikram - Technician'],
  'clues': ['The display alarm was disabled at the maintenance panel.',
            "The panel log records Vikram's technician code.",
            "A tool pouch matching Vikram's kit was found nearby."],
  'answer': 2,
  'explanation': "Vikram's access code and tool pouch link him to the theft."},
 {'title': 'THE PAINTING SWITCH',
  'story': 'An original painting was replaced with a copy.',
  'suspects': ['Sameer - Dealer', 'Leena - Artist', 'Om - Security Officer'],
  'clues': ['The frame seal was carefully removed.',
            'A receipt for special canvas was found.',
            "Sameer's delivery record matches that canvas."],
  'answer': 0,
  'explanation': "Sameer's canvas purchase and delivery record expose the switch."},
 {'title': 'THE SILENT ALARM',
  'story': 'A necklace vanished during a gallery blackout.',
  'suspects': ['Manav - Electrician', 'Riya - Curator', 'Eshan - Guard'],
  'clues': ["Only one gallery's lights failed.",
            'The control panel was accessed with a technician code.',
            "Manav's work order lists that exact gallery."],
  'answer': 0,
  'explanation': "Manav's work order and panel access point to him."},
 {'title': 'THE LOST BLUEPRINT',
  'story': 'A building blueprint disappeared from an office.',
  'suspects': ['Yash - Intern', 'Kavya - Architect', 'Ritvik - Manager'],
  'clues': ['The office door was opened with a staff card.',
            'A printer log shows a late blueprint copy.',
            "Yash's account sent the print job."],
  'answer': 0,
  'explanation': 'The print record connects Yash to the missing blueprint.'},
 {'title': 'THE BROKEN COMPASS',
  'story': 'An antique compass disappeared from a ship exhibit.',
  'suspects': ['Farah - Guide', 'Rehan - Visitor', 'Adil - Curator'],
  'clues': ['The exhibit case was opened with its spare key.',
            'The key register shows Adil borrowed it.',
            'Adil returned the key later than recorded.'],
  'answer': 2,
  'explanation': 'The key register and late return point to Adil.'},
 {'title': 'THE EMPTY DISPLAY',
  'story': 'A rare coin vanished from a locked display.',
  'suspects': ['Pooja - Cashier', 'Meera - Guard', 'Kunal - Appraiser'],
  'clues': ['The display was opened during an appraisal.',
            "The appraisal sheet has Kunal's signature.",
            "The coin was last logged in Kunal's inspection tray."],
  'answer': 2,
  'explanation': 'Kunal signed for the appraisal and had the coin in his tray.'},
 {'title': 'THE MISSING MEDAL',
  'story': 'A historic medal disappeared before a ceremony.',
  'suspects': ['Devika - Organiser', 'Sahil - Presenter', 'Aman - Photographer'],
  'clues': ['The storage room was entered before the event.',
            'A photograph shows Aman carrying a closed case.',
            "The case number matches the medal's storage box."],
  'answer': 2,
  'explanation': "Aman's photograph and matching case number identify him."},
 {'title': 'THE CLOCKWORK SECRET',
  'story': 'A mechanical model stopped working after a part vanished.',
  'suspects': ['Nikhil - Engineer', 'Sana - Curator', 'Arav - Assistant'],
  'clues': ['The model was opened with a specialist tool.',
            "The tool checkout sheet bears Nikhil's signature.",
            "The missing gear was found in Nikhil's workshop drawer."],
  'answer': 0,
  'explanation': 'Nikhil checked out the tool and had the missing gear.'},
 {'title': 'THE SECRET LETTER',
  'story': 'An important letter disappeared from a hotel suite.',
  'suspects': ['Anaya - Guest', 'Tia - Housekeeper', 'Karan - Receptionist'],
  'clues': ['The suite keycard log shows a staff entry.',
            'The reception desk issued a duplicate card.',
            'Karan signed the duplicate-card register.'],
  'answer': 2,
  'explanation': 'Karan signed out the duplicate card used to enter.'},
 {'title': 'THE GOLDEN STATUE',
  'story': 'A small golden statue vanished from a private collection.',
  'suspects': ['Ibrahim - Collector', 'Jay - Driver', 'Nora - Assistant'],
  'clues': ['The packing room was used that afternoon.',
            "A transport label was printed under Nora's login.",
            "The label destination matches Nora's storage unit."],
  'answer': 2,
  'explanation': "Nora's login printed the label for her own storage unit."},
 {'title': 'THE LIBRARY CODE',
  'story': 'A coded notebook disappeared from a reading room.',
  'suspects': ['Aditi - Student', 'Raghav - Professor', 'Simran - Librarian'],
  'clues': ['The reading room sign-in sheet has three entries.',
            "The notebook was requested under Raghav's account.",
            'A draft message on that account mentions the notebook.'],
  'answer': 1,
  'explanation': 'The request and draft message connect Raghav to the notebook.'},
 {'title': 'THE SILVER FLUTE',
  'story': 'A rare silver flute vanished after a concert.',
  'suspects': ['Maya - Musician', 'Neil - Sound Engineer', 'Rohan - Stage Manager'],
  'clues': ['The instrument case was moved backstage.',
            "The backstage access log records Neil's pass.",
            'A sound-check note shows Neil knew the case location.'],
  'answer': 1,
  'explanation': 'Neil had backstage access and knew exactly where the case was.'},
 {'title': 'THE FROZEN FOOTPRINTS',
  'story': 'A snow-globe vanished from a winter exhibit.',
  'suspects': ['Tenzin - Guide', 'Ira - Researcher', 'Veer - Technician'],
  'clues': ['The room temperature sensor shows a brief change.',
            'The display heater was adjusted manually.',
            "Veer's maintenance note records that adjustment."],
  'answer': 2,
  'explanation': 'Veer made the unusual heater adjustment recorded by the sensor.'},
 {'title': 'THE HIDDEN RECIPE',
  'story': 'A family recipe book disappeared from a restaurant.',
  'suspects': ['Chef Alia', 'Chef Dev', 'Manager Noor'],
  'clues': ['The kitchen cabinet was opened with a staff key.',
            'The key log shows Dev borrowed it.',
            "A copied page was found in Dev's work folder."],
  'answer': 1,
  'explanation': 'Dev borrowed the key and kept a copied page.'},
 {'title': 'THE VANISHED MAP',
  'story': "An explorer's map disappeared from a research centre.",
  'suspects': ['Dr Sen - Researcher', 'Lara - Archivist', 'Mihir - Technician'],
  'clues': ['The map drawer was opened during cataloguing.',
            "The cataloguing record was edited using Lara's login.",
            "A draft inventory lists the map in Lara's personal batch."],
  'answer': 1,
  'explanation': "Lara's login altered the record and listed the map in her batch."},
 {'title': 'THE CRYSTAL PENDANT',
  'story': 'A crystal pendant disappeared during a family gathering.',
  'suspects': ['Ravi - Uncle', 'Tara - Cousin', 'Nina - Aunt'],
  'clues': ['The display box was moved to the study.',
            'Tara asked specifically about its lock.',
            "The spare key was found in Tara's craft bag."],
  'answer': 1,
  'explanation': "Tara's interest in the lock and the spare key point to her."},
 {'title': 'THE FINAL PUZZLE',
  'story': 'A puzzle box containing a rare token was opened and emptied.',
  'suspects': ['Eli - Designer', 'Mira - Solver', 'Ayaan - Host'],
  'clues': ['The puzzle was solved using a sequence written nearby.',
            "The sequence appears in Mira's notebook.",
            'The notebook page is dated before the event.'],
  'answer': 1,
  'explanation': 'Mira had the exact solution written down before the event.'}]

def detective_new_case(g):
    previous = g.get("last_case")
    choices = [c for c in DETECTIVE_CASES if c["title"] != previous]
    case = random.choice(choices or DETECTIVE_CASES)
    g.update({
        "case": case,
        "last_case": case["title"],
        "found": [],
        "solved": False,
        "ended": False
    })


def detective_intro(g):
    c = g["case"]
    suspects = "\
".join(f"• {name}" for name in c["suspects"])
    return (
        f"🕵️ {c['title']}\
\
{c['story']}\
\
"
        f"SUSPECTS\
{suspects}\
\
"
        "Inspect all three evidence locations, then make your accusation."
    )


def detective_keyboard(g):
    if g.get("ended"):
        return None
    rows = []
    if g.get("solved"):
        rows.append([InlineKeyboardButton("🆕 NEW CASE", callback_data="det:again")])
        rows.append([InlineKeyboardButton("⛔ END GAME", callback_data="det:end")])
    else:
        for i, clue in enumerate(g["case"]["clues"]):
            mark = "✅ " if i in g.get("found", []) else "🔍 "
            rows.append([InlineKeyboardButton(mark + f"Evidence {i+1}", callback_data=f"det:clue:{i}")])
        if len(g.get("found", [])) == 3:
            for i, suspect in enumerate(g["case"]["suspects"]):
                rows.append([InlineKeyboardButton("👤 Accuse " + suspect, callback_data=f"det:accuse:{i}")])
        rows.append([InlineKeyboardButton("⛔ END GAME", callback_data="det:end")])
    return InlineKeyboardMarkup(rows)


async def detective_callback(q, g, uid, context):
    if not g or g.get("type") != "detective":
        await q.answer("No active Detective case.", show_alert=True)
        return
    if uid != g.get("owner"):
        await q.answer("This is the creator's solo investigation!", show_alert=True)
        return

    data = q.data.split(":")
    action = data[1] if len(data) > 1 else ""

    if action == "end":
        g["ended"] = True
        await q.answer("Investigation ended.")
        await q.edit_message_text("🕵️ DETECTIVE GAME OVER\
\
Thanks for investigating!")
        return

    if g.get("ended"):
        await q.answer("This game has ended.", show_alert=True)
        return

    if action == "again":
        if not g.get("solved"):
            await q.answer("Solve the current case first!", show_alert=True)
            return
        detective_new_case(g)
        await q.answer("A new mystery awaits!")
        await q.edit_message_text(detective_intro(g), reply_markup=detective_keyboard(g))
        return

    if g.get("solved"):
        await q.answer("This case is already closed.", show_alert=True)
        return

    if action == "clue":
        try:
            idx = int(data[2])
        except (ValueError, IndexError):
            await q.answer("Invalid clue.", show_alert=True)
            return
        if not 0 <= idx < 3:
            await q.answer("Unknown clue.", show_alert=True)
            return
        if idx not in g["found"]:
            g["found"].append(idx)
        evidence = "\
\
".join(
            f"📌 EVIDENCE {i+1}\
{g['case']['clues'][i]}"
            for i in g["found"]
        )
        text = detective_intro(g) + "\
\
" + evidence
        if len(g["found"]) == 3:
            text += "\
\
📋 All evidence collected. Who is responsible?"
        else:
            text += f"\
\
📁 Evidence collected: {len(g['found'])}/3"
        await q.answer("Evidence added!")
        await q.edit_message_text(text, reply_markup=detective_keyboard(g))
        return

    if action == "accuse":
        if len(g.get("found", [])) != 3:
            await q.answer("Collect all three clues first!", show_alert=True)
            return
        try:
            suspect = int(data[2])
        except (ValueError, IndexError):
            await q.answer("Invalid accusation.", show_alert=True)
            return
        if suspect not in (0, 1, 2):
            await q.answer("Invalid suspect.", show_alert=True)
            return
        c = g["case"]
        g["solved"] = True
        if suspect == c["answer"]:
            result = f"🏆 CASE SOLVED!\
\
{c['suspects'][suspect]} was responsible.\
{c['explanation']}"
        else:
            result = (
                f"❌ WRONG ACCUSATION\
\
You accused {c['suspects'][suspect]}. "
                f"The evidence points to {c['suspects'][c['answer']]}.\
{c['explanation']}"
            )
        await q.answer("Case closed!")
        await q.edit_message_text(
            detective_intro(g) + "\
\
" + result,
            reply_markup=detective_keyboard(g)
        )
        return

    await q.answer("Unknown action.", show_alert=True)


async def imp_hint_round(context, chat, g):
    g["imp_phase"] = "skip"
    g["imp_skip_votes"] = {}
    g["imp_round"] = g.get("imp_round", 0) + 1

    await context.bot.send_message(
        chat,
        f"🕵️ IMPOSTOR — HINT ROUND {g['imp_round']}\n\n"
        "Everyone give one hint about the secret word. "
        "Do not reveal the exact word!\n\n"
        "After the hints, vote privately whether to skip to another round."
    )

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Another round", callback_data=f"imp:skip:{chat}:{g['id']}:yes"),
            InlineKeyboardButton("➡️ Final vote", callback_data=f"imp:skip:{chat}:{g['id']}:no")
        ]
    ])

    for player in g["imp_players"]:
        await context.bot.send_message(
            player, "🗳️ HINT ROUND — PRIVATE VOTE",
            reply_markup=keyboard
        )


async def imp_final_vote(context, chat, g):
    g["imp_phase"] = "vote"
    g["imp_votes"] = {}

    await context.bot.send_message(
        chat,
        "🗳️ IMPOSTOR — FINAL VOTE\n\n"
        "Discuss the hints and identify the impostor. "
        "Everyone must vote privately."
    )

    for player in g["imp_players"]:
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(
                g["imp_names"][target],
                callback_data=f"imp:vote:{chat}:{g['id']}:{target}"
            )]
            for target in g["imp_players"] if target != player
        ])

        await context.bot.send_message(
            player, "🗳️ Who is the impostor? Choose privately:",
            reply_markup=keyboard
        )


async def whoami_new_round(context, chat, g):
    if g["whoami_round"] > 5:
        scores = g.get("whoami_scores", {})
        names = g.get("whoami_names", {})
        ranking = sorted(scores, key=scores.get, reverse=True)
        board = "\n".join(
            f"{i+1}. {names.get(uid, 'Player')} — {scores[uid]} points"
            for i, uid in enumerate(ranking)
        )
        g["whoami_started"] = False
        await context.bot.send_message(chat_id=chat, text="🏁 WHO AM I? — GAME OVER\n\n" + board)
        return

    bank = g.get("whoami_bank", [])
    used = g.setdefault("whoami_used", [])
    entry = next((item for item in bank if item[0] not in used), None)
    if not entry:
        g["whoami_round"] = 6
        await whoami_new_round(context, chat, g)
        return

    answer, clues, aliases = entry
    used.append(answer)
    g["whoami_answer"] = answer
    g["whoami_aliases"] = [answer.lower(), *[a.lower() for a in aliases]]
    g["whoami_clues"] = clues[:2]
    g["whoami_hint_index"] = 0
    g["whoami_round_done"] = False

    msg = await context.bot.send_message(
        chat_id=chat,
        text=f"🕵️ WHO AM I? — QUESTION {g['whoami_round']}/5\n\n🔍 {clues[0]}\n\nReply to this message with your answer!",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("💡 INITIAL LETTER HINT", callback_data="whoami:hint")],
            [InlineKeyboardButton("⏭️ SKIP ROUND", callback_data="whoami:skip")]
        ])
    )
    g["whoami_clue_id"] = msg.message_id


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q.data.startswith("atlas:"):
        await atlas_callback(q, games, context)
        return
    chat = q.message.chat_id
    uid = q.from_user.id
    if q.data.startswith(("bs:place:", "bs:rotate:")):
        try:
            chat = int(q.data.split(":")[2])
        except (ValueError, IndexError):
            await q.answer("Invalid panel.", show_alert=True)
            return
    g = games.get(chat)
    name = q.from_user.first_name

    if q.data.startswith("det:"):
        await detective_callback(q, g, uid, context)
        return

    needs_manual_answer = (
        q.data.startswith(("whoami:", "imp:", "td:", "bs:", "bsai:", "penai:", "rpsmode:", "rpspoints:", "rps:", "mine:", "2048:", "numguess:", "select:"))
        or q.data in ("arena:join", "rpsjoin", "numjoin", "join")
        or q.data.startswith("move:")
        or q.data in ("ludojoin", "ludostart", "ludoroll")
        or q.data.startswith("ludomove:")
    )

    if g and q.message.chat.type in ("group", "supergroup"):
        expected_message = g.get("message")
        if q.data.startswith("whoami:"):
            action = q.data.split(":")[1]
            expected_message = g.get("whoami_clue_id") if action in ("skip", "hint") else g.get("message")
        elif q.data.startswith("td:"):
            expected_message = g.get("td_panel_id")
        elif q.data.startswith("bs:"):
            expected_message = g.get("bs_group_message_id")
        elif q.data.startswith("imp:"):
            action = q.data.split(":")[1]
            expected_message = g.get("message") if action in ("join", "start") else None

        if expected_message and q.message.message_id != expected_message:
            await q.answer("This button belongs to an old game panel.", show_alert=True)
            return

    if q.data.startswith(("bsai:", "penai:")):
        if not g or g.get("owner") != uid:
            await q.answer("Start your own game first!", show_alert=True)
            return
        parts=q.data.split(":")
        if parts[0]=="bsai" and len(parts)==2 and parts[1] in ("easy","medium","hard","extreme"):
            bsai_start(g,parts[1])
            await q.message.edit_text(
                f"🚢 BATTLESHIP vs AI | {parts[1].upper()}\nFind all 7 enemy ship cells!",
                reply_markup=bsai_keyboard(g))
            await q.answer()
            return
        if parts[0]=="penai" and len(parts)==2 and parts[1] in ("easy","medium","hard","extreme"):
            penai_start(g,parts[1])
            await q.message.edit_text(
                f"⚽ PENALTY vs AI | {parts[1].upper()}\n5 kicks. Choose direction!",
                reply_markup=penai_keyboard())
            await q.answer()
            return
        if parts[0]=="bsai" and len(parts)==3 and parts[1]=="shot":
            if g.get("type")!="bsai" or g.get("bsai_over"):
                await q.answer("Game is over!",show_alert=True)
                return
            try:
                shot=int(parts[2])
            except ValueError:
                await q.answer("Invalid shot!")
                return
            if shot not in range(36) or shot in g["bsai_shots"]:
                await q.answer("Already fired there!")
                return
            g["bsai_shots"].add(shot)
            hit=shot in g["bsai_ai"]
            if hit:
                g["bsai_hits"].add(shot)
            if len(g["bsai_hits"])>=7:
                g["bsai_over"]=True
                result="🏆 YOU WIN! All enemy ships destroyed!"
            else:
                ai_shot=bsai_ai_turn(g)
                ai_hit=ai_shot in g["bsai_player"]
                if len(g["bsai_ai_hits"])>=7:
                    g["bsai_over"]=True
                    result="🤖 AI WINS! Your fleet was destroyed."
                else:
                    result=(f"🎯 Your attack: {'💥 HIT' if hit else '🌊 MISS'}"
                            f"\n🤖 AI attacked row {ai_shot//6+1}, column {ai_shot%6+1}: "
                            f"{'💥 HIT' if ai_hit else '🌊 MISS'}")
            text=(f"🚢 BATTLESHIP vs AI | {g['difficulty'].upper()}\n"
                  f"Your hits: {len(g['bsai_hits'])}/7\n"
                  f"AI hits: {len(g['bsai_ai_hits'])}/7\n\n{result}")
            await q.message.edit_text(
                text,reply_markup=None if g["bsai_over"] else bsai_keyboard(g))
            await q.answer()
            return
        if parts[0]=="penai" and len(parts)==3 and parts[1]=="shot":
            if g.get("type")!="penai" or g.get("over"):
                await q.answer("Game is over!",show_alert=True)
                return
            result=penai_shot(g,parts[2])
            if result=="invalid":
                await q.answer("Invalid direction!")
                return
            last=g["last"]
            if last["phase"]=="player":
                action=(f"You shot: {last['shot'].upper()} | AI dived: {last['dive'].upper()}\n"
                        f"{last['result']}\n\n🤖 AI's turn to shoot — choose where to DIVE!")
            else:
                action=(f"AI shot: {last['shot'].upper()} | You dived: {last['dive'].upper()}\n"
                        f"{last['result']}\n\nYour turn to SHOOT!")
            text=(f"⚽ PENALTY vs AI | {g['difficulty'].upper()}\n"
                  f"Completed rounds: {g['round']}/5\n"
                  f"🏆 You: {g['score']} goals\n"
                  f"🤖 AI: {g['ai_score']} goals\n\n{action}")
            if g["over"]:
                text+="\n\n🏁 MATCH FINISHED!"
                text+="\n"+("🏆 YOU WIN!" if g["score"]>g["ai_score"] else "🤖 AI WINS!")
            elif g["round"]>=5 and g["score"]==g["ai_score"]:
                text+="\n\n⚡ SUDDEN DEATH!"
            await q.message.edit_text(
                text,reply_markup=None if g["over"] else penai_keyboard())
            await q.answer()
            return
        await q.answer("Invalid game action.",show_alert=True)
        return

    if not needs_manual_answer:
        await q.answer()

    if q.data.startswith("whoami:"):
        action=q.data.split(":")
        if not g:
            await q.answer("Game not found.",show_alert=True)
            return
        if action[1]=="hint":
            if g.get("type")!="whoami" or not g.get("whoami_started") or q.message.message_id != g.get("whoami_clue_id"):
                await q.answer("No active clue.",show_alert=True)
                return
            idx = g.get("whoami_hint_index", 0)
            if idx == 0:
                shown = f"🔤 Initial letter: {g['whoami_answer'][0].upper()}"
                g["whoami_hint_index"] = 1
            elif idx == 1 and len(g.get("whoami_clues", [])) > 1:
                shown = "🔍 " + g["whoami_clues"][1]
                g["whoami_hint_index"] = 2
            else:
                await q.answer("No more hints!")
                return
            await q.answer("Hint revealed!")
            await q.message.reply_text(shown)
            return
        if action[1]=="cat":
            if uid != g["creator"] or g.get("type")!="whoami_setup":
                await q.answer("Only the creator can choose.",show_alert=True)
                return
            category=action[2]
            def entry(name, clue, *aliases):
                return (name, [clue, f"My name has {len(name.split())} word(s).",
                               f"My name starts with {name[0].upper()}."], list(aliases))

            bank = {
                "cricket": [
                    entry("Virat Kohli", "I once scored 183 in an ODI against Pakistan.", "kohli", "virat"),
                    entry("Rohit Sharma", "I hold the record for the highest individual ODI score.", "rohit", "hitman"),
                    entry("MS Dhoni", "I finished the 2011 World Cup final with a famous six.", "dhoni", "msd", "mahi"),
                    entry("Sachin Tendulkar", "I was the first player to score 200 in an ODI.", "sachin", "tendulkar"),
                    entry("Jasprit Bumrah", "My unusual bowling action makes me instantly recognisable.", "bumrah", "jasprit"),
                    entry("Shikhar Dhawan", "My nickname is Gabbar and I often celebrated with a thigh-five.", "dhawan", "gabbar"),
                    entry("Yuvraj Singh", "I hit six sixes in one over at the 2007 T20 World Cup.", "yuvraj", "yuvi"),
                    entry("Rahul Dravid", "Fans called me The Wall because of my batting style.", "dravid", "rahul"),
                    entry("Sourav Ganguly", "I famously waved my shirt from the Lord's balcony.", "ganguly", "dada"),
                    entry("Virender Sehwag", "I scored two triple centuries in Test cricket.", "sehwag", "viru"),
                    entry("Gautam Gambhir", "I was India's top scorer in the 2011 World Cup final.", "gambhir"),
                    entry("Ravindra Jadeja", "My sword celebration is famous among cricket fans.", "jadeja", "jaddu"),
                    entry("Ravichandran Ashwin", "I am known for clever variations and off-spin bowling.", "ashwin"),
                    entry("Mohammed Shami", "I became known for taking wickets with reverse swing.", "shami", "mohammed shami"),
                    entry("Mohammed Siraj", "Fans nicknamed me Miyan Magic.", "siraj", "miyan magic"),
                    entry("Hardik Pandya", "I am an all-rounder known for powerful hitting.", "hardik"),
                    entry("KL Rahul", "I have played international cricket in all three formats and keep wickets too.", "rahul kl", "kl"),
                    entry("Rishabh Pant", "My fearless batting and comeback story made headlines.", "pant", "rishabh"),
                    entry("Suryakumar Yadav", "My 360-degree shots earned me the nickname SKY.", "surya", "sky"),
                    entry("Shubman Gill", "I scored an ODI double century against New Zealand.", "gill", "shubman"),
                    entry("Kapil Dev", "I captained India to its first Cricket World Cup victory.", "kapil"),
                    entry("Sunil Gavaskar", "I was the first batter to reach 10,000 Test runs.", "gavaskar", "sunil"),
                    entry("Zaheer Khan", "I was a key Indian fast bowler in the 2011 World Cup.", "zaheer"),
                    entry("Harbhajan Singh", "I took a Test hat-trick against Australia in 2001.", "bhajji", "harbhajan"),
                    entry("Anil Kumble", "I took all ten wickets in a Test innings against Pakistan.", "kumble", "anil"),
                    entry("Yuzvendra Chahal", "I am a leg-spinner who also represented India in chess at junior level.", "chahal", "yuzi"),
                    entry("Suresh Raina", "I was the first Indian to score a century in all three international formats.", "raina"),
                    entry("Irfan Pathan", "I took a hat-trick in the first over of a Test match.", "irfan"),
                    entry("VVS Laxman", "My 281 at Eden Gardens became a legendary Test innings.", "laxman", "vvs"),
                    entry("Bhuvneshwar Kumar", "I was famous for swinging the ball both ways.", "bhuvi", "bhuvneshwar"),
                    entry("Sanju Samson", "I captained Rajasthan Royals in the IPL.", "sanju", "samson"),
                    entry("Dinesh Karthik", "I became a well-known finisher and commentator after a long career.", "dk", "karthik"),
                    entry("Shreyas Iyer", "I captained Kolkata Knight Riders to an IPL title.", "shreyas"),
                    entry("Ishan Kishan", "I scored a double century in an ODI against Bangladesh.", "ishan"),
                    entry("Ajinkya Rahane", "I captained India to a famous Test series win in Australia.", "rahane")
                ],
                "bollywood": [
                    entry("Shah Rukh Khan", "I played a memorable hockey coach in Chak De! India.", "srk", "shahrukh", "shah rukh"),
                    entry("Salman Khan", "I played the character Chulbul Pandey.", "salman"),
                    entry("Amitabh Bachchan", "I host the Indian version of Who Wants to Be a Millionaire?", "amitabh", "big b"),
                    entry("Deepika Padukone", "My Bollywood debut was opposite Shah Rukh Khan in Om Shanti Om.", "deepika"),
                    entry("Akshay Kumar", "I played Raju in the comedy film Hera Pheri.", "akshay"),
                    entry("Aamir Khan", "I played a teacher in Taare Zameen Par and a student in 3 Idiots.", "aamir"),
                    entry("Hrithik Roshan", "I made my debut as the lead in Kaho Naa... Pyaar Hai.", "hrithik"),
                    entry("Ranbir Kapoor", "I played the title character in Animal and Sanju.", "ranbir"),
                    entry("Ranveer Singh", "I played Bajirao and also appeared in Gully Boy.", "ranveer"),
                    entry("Ajay Devgn", "I am known for my role in the Singham films.", "ajay"),
                    entry("Saif Ali Khan", "I played Sartaj Singh in Sacred Games.", "saif"),
                    entry("Anil Kapoor", "My famous line from Slumdog Millionaire was 'Jai Ho' related.", "anil"),
                    entry("Jackie Shroff", "Fans often call me Jaggu Dada.", "jackie", "jaggu dada"),
                    entry("Govinda", "My comic timing and dance made films like Coolie No. 1 popular.", "govinda"),
                    entry("Varun Dhawan", "I starred in the Student of the Year film series.", "varun"),
                    entry("Kartik Aaryan", "I became widely known after the monologue in Pyaar Ka Punchnama.", "kartik"),
                    entry("Vicky Kaushal", "I played the lead role in the film Uri: The Surgical Strike.", "vicky"),
                    entry("Ayushmann Khurrana", "I made a memorable debut in Vicky Donor.", "ayushmann"),
                    entry("Rajkummar Rao", "I starred in the film Stree.", "rajkummar", "rajkumar"),
                    entry("Nawazuddin Siddiqui", "I played Ganesh Gaitonde in Sacred Games.", "nawazuddin"),
                    entry("Pankaj Tripathi", "I played Kaleen Bhaiya in Mirzapur.", "pankaj"),
                    entry("Irrfan Khan", "I acted in The Lunchbox and Life of Pi.", "irrfan"),
                    entry("R Madhavan", "I played Farhan in 3 Idiots.", "madhavan"),
                    entry("John Abraham", "I played the role of a spy in the film Pathaan.", "john"),
                    entry("Kareena Kapoor", "I played Geet in Jab We Met.", "kareena", "bebo"),
                    entry("Priyanka Chopra", "I played an Olympic boxer in Mary Kom.", "priyanka"),
                    entry("Alia Bhatt", "I played the lead in Gangubai Kathiawadi.", "alia"),
                    entry("Katrina Kaif", "I starred in the Tiger film series.", "katrina"),
                    entry("Kajol", "I played Anjali in Kuch Kuch Hota Hai.", "kajol"),
                    entry("Rani Mukerji", "I played a teacher in Hichki and a cop in Mardaani.", "rani"),
                    entry("Madhuri Dixit", "My dance to the song Dhak Dhak became iconic.", "madhuri"),
                    entry("Aishwarya Rai", "I won Miss World in 1994.", "aishwarya"),
                    entry("Anushka Sharma", "My debut film was Rab Ne Bana Di Jodi.", "anushka"),
                    entry("Kiara Advani", "I played Preeti in Kabir Singh.", "kiara"),
                    entry("Kriti Sanon", "I made my film debut with Heropanti.", "kriti")
                ],
                "football": [
                    entry("Lionel Messi", "I won the 2022 FIFA World Cup with Argentina.", "messi", "leo messi"),
                    entry("Cristiano Ronaldo", "My famous goal celebration includes the word SIUUU.", "ronaldo", "cr7", "cristiano"),
                    entry("Neymar Jr", "I formed a famous attacking trio at Barcelona with Messi and Suarez.", "neymar"),
                    entry("Kylian Mbappe", "I scored a hat-trick in the 2022 World Cup final.", "mbappe", "kylian"),
                    entry("Erling Haaland", "I broke scoring records after joining Manchester City.", "haaland", "erling"),
                    entry("Pele", "I won three FIFA World Cups with Brazil.", "pele"),
                    entry("Diego Maradona", "My famous 1986 goal was called the Hand of God.", "maradona"),
                    entry("Zinedine Zidane", "I scored twice in the 1998 World Cup final.", "zidane"),
                    entry("Ronaldinho", "My joyful style and tricks made me a Barcelona legend.", "ronaldinho"),
                    entry("David Beckham", "I was famous for free kicks and played for Manchester United.", "beckham"),
                    entry("Wayne Rooney", "I became Manchester United's all-time leading scorer.", "rooney"),
                    entry("Andres Iniesta", "I scored Spain's winning goal in the 2010 World Cup final.", "iniesta"),
                    entry("Xavi", "I was the midfield maestro of Barcelona and Spain.", "xavi"),
                    entry("Luis Suarez", "I played alongside Messi and Neymar at Barcelona.", "suarez"),
                    entry("Karim Benzema", "I won the Ballon d'Or in 2022.", "benzema"),
                    entry("Luka Modric", "I led Croatia to the 2018 World Cup final and won the Ballon d'Or.", "modric"),
                    entry("Mohamed Salah", "Liverpool fans call me the Egyptian King.", "salah", "mo salah"),
                    entry("Sadio Mane", "I was part of Liverpool's famous attacking trio with Salah and Firmino.", "mane"),
                    entry("Kevin De Bruyne", "My passing vision made me a Manchester City star.", "de bruyne", "kdb"),
                    entry("Robert Lewandowski", "I scored five goals in nine minutes for Bayern Munich.", "lewandowski"),
                    entry("Harry Kane", "I became England's all-time leading men's goalscorer.", "kane"),
                    entry("Son Heung-min", "I became the first Asian player to win the Premier League Golden Boot.", "son", "heung min"),
                    entry("Vinicius Junior", "I scored in the 2022 Champions League final for Real Madrid.", "vinicius", "vini jr"),
                    entry("Jude Bellingham", "I became a major Real Madrid star after playing for Dortmund.", "bellingham", "jude"),
                    entry("Antoine Griezmann", "I helped France win the 2018 FIFA World Cup.", "griezmann"),
                    entry("Kaka", "I won the Ballon d'Or in 2007.", "kaka"),
                    entry("Ronaldo Nazario", "Fans called me O Fenomeno.", "ronaldo nazario", "r9", "fenomeno"),
                    entry("Thierry Henry", "I became an Arsenal legend and was known for my pace.", "henry", "thierry"),
                    entry("Gianluigi Buffon", "I was Italy's goalkeeper when they won the 2006 World Cup.", "buffon"),
                    entry("Manuel Neuer", "I helped redefine the sweeper-keeper role in football.", "neuer"),
                    entry("Sergio Ramos", "I scored a famous late equaliser in the 2014 Champions League final.", "ramos"),
                    entry("Steven Gerrard", "I captained Liverpool during the famous Istanbul comeback.", "gerrard"),
                    entry("Frank Lampard", "I became Chelsea's all-time leading goalscorer.", "lampard"),
                    entry("Didier Drogba", "I scored the decisive penalty in Chelsea's 2012 Champions League final.", "drogba"),
                    entry("Virgil van Dijk", "I became a key defensive leader at Liverpool.", "van dijk", "vvd")
                ]
            }
            g.update({"type":"whoami","whoami_category":category,"whoami_bank":bank[category],
                      "whoami_players":[],"whoami_names":{},"whoami_scores":{},
                      "whoami_round":1,"whoami_started":False,"whoami_used":[],
                      "whoami_round_done":False})
            await q.answer()
            await q.edit_message_text("🕵️ WHO AM I? — "+category.upper()+"\n\nJoin the game! Five rounds. Reply to the latest clue to guess.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🙋 JOIN",callback_data="whoami:join")],
                    [InlineKeyboardButton("▶️ START",callback_data="whoami:start")]
                ]))
            return
        if g.get("type")!="whoami":
            await q.answer("This game is unavailable.",show_alert=True)
            return
        players=g["whoami_players"]
        if action[1]=="join":
            if g["whoami_started"] or uid in players:
                await q.answer("Already joined or game started.",show_alert=True)
                return
            players.append(uid)
            g["whoami_names"][uid]=name
            g["whoami_scores"][uid]=0
            roster="\n".join(f"{i+1}. {g['whoami_names'][x]}" for i,x in enumerate(players))
            await q.answer()
            await q.edit_message_text("🕵️ WHO AM I? LOBBY\n\n"+roster+"\n\nFive rounds!",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🙋 JOIN",callback_data="whoami:join")],
                    [InlineKeyboardButton("▶️ START",callback_data="whoami:start")]
                ]))
            return
        if action[1]=="start":
            if uid != g.get("creator"):
                await q.answer("Only the game creator can start.", show_alert=True)
                return
            if g.get("whoami_started"):
                await q.answer("The game has already started.", show_alert=True)
                return
            if len(set(players)) < 2:
                await q.answer(f"Need 2 players; currently joined: {len(set(players))}.", show_alert=True)
                return
            g["whoami_started"]=True
            random.shuffle(g["whoami_bank"])
            g["whoami_round"]=1
            g["whoami_used"]=[]
            g["whoami_guessed"]=[]
            await q.answer()
            await whoami_new_round(context,chat,g)
            await q.edit_message_text("🕵️ WHO AM I? STARTED!\n\nRound 1 of 5. The creator can skip a round if needed.")
            return
        if action[1]=="skip":
            if uid != g["creator"] or not g.get("whoami_started") or q.message.message_id != g.get("whoami_clue_id"):
                await q.answer("Only the creator can skip the current round.",show_alert=True)
                return
            await q.answer()
            try:
                await context.bot.edit_message_reply_markup(chat_id=chat, message_id=g["whoami_clue_id"], reply_markup=None)
            except Exception:
                pass
            g["whoami_round"] += 1
            await whoami_new_round(context,chat,g)
            return
        return

    if q.data == "arena:join":
        if not g or g.get("type") != "rps_arena":
            await q.answer("This Arena lobby has ended.", show_alert=True)
            return

        if uid in (g.get("p1"), g.get("p2")):
            await q.answer("You have already joined!", show_alert=True)
            return

        if g.get("p2") is not None:
            await q.answer("Arena is full!", show_alert=True)
            return

        room_id = g["id"]
        g.setdefault("arena_tokens", {})
        player_key = uuid.uuid4().hex

        if g.get("p1") is None:
            g["p1"] = uid
        else:
            g["p2"] = uid

        g["names"][uid] = name
        g["arena_tokens"][uid] = player_key

        try:
            await context.bot.send_message(
                chat_id=uid,
                text="⚡ RPS ARENA\n\nYour private match link is ready. Wait for your opponent to join, then make your move!",
                reply_markup=ReplyKeyboardMarkup([[
                    KeyboardButton(
                        "⚡ OPEN RPS ARENA",
                        web_app=WebAppInfo(
                            url=f"https://ashishk3709-svg.github.io/xo-group-bot/?room={room_id}&key={player_key}"
                        )
                    )
                ]], resize_keyboard=True, one_time_keyboard=True)
            )
        except Exception:
            if g.get("p1") == uid:
                g["p1"] = None
            if g.get("p2") == uid:
                g["p2"] = None
            g["names"].pop(uid, None)
            g["arena_tokens"].pop(uid, None)
            await q.answer("Open the bot privately and press START first!", show_alert=True)
            return

        await q.answer("Joined RPS Arena!")
        if g.get("p2") is None:
            text = f"⚡ RPS ARENA\n\n{name} joined!\nWaiting for Player 2..."
        else:
            arena_rooms[room_id] = g
            text = (
                "⚡ RPS ARENA — MATCH READY!\n\n"
                f"👤 {g['names'][g['p1']]}\n"
                f"👤 {g['names'][g['p2']]}\n\n"
                "Both players: open your private Arena message!"
            )

        await q.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🎮 JOIN RPS ARENA", callback_data="arena:join")
            ]]) if g.get("p2") is None else None
        )
        return


    if q.data.startswith("bs:"):
        parts=q.data.split(":")
        action=parts[1]
        if not g or g.get("type")!="battleship":
            await q.answer("Match ended.",show_alert=True)
            return
        players=g["bs_players"]

        if action in ("place","rotate"):
            if len(parts)<4 or parts[3]!=g["id"] or uid not in players:
                await q.answer("Invalid placement.",show_alert=True); return
            board=g["bs_boards"][uid]
            if board["ready"] or g["bs_started"] or q.message.message_id!=g["bs_private_messages"].get(uid):
                await q.answer("Placement closed.",show_alert=True); return
            if action=="rotate":
                board["horizontal"]=not board["horizontal"]
                await q.answer("Orientation changed.")
            else:
                try: cell=int(parts[4])
                except (ValueError,IndexError):
                    await q.answer("Invalid cell.",show_alert=True); return
                if cell not in range(36):
                    await q.answer("Invalid cell.",show_alert=True); return
                length=BS_FLEET[board["index"]]
                r,c=divmod(cell,6)
                h=board["horizontal"]
                if (h and c+length>6) or (not h and r+length>6):
                    await q.answer("Ship does not fit.",show_alert=True); return
                cells={(r*6+c+j if h else (r+j)*6+c) for j in range(length)}
                if cells & board["occupied"]:
                    await q.answer("Ships cannot overlap.",show_alert=True); return
                board["ships"].append(cells)
                board["occupied"].update(cells)
                board["index"]+=1
                board["horizontal"]=True
                if board["index"]==3:
                    board["ready"]=True
                await q.answer("Fleet ready!" if board["ready"] else "Ship placed.")
            if board["ready"]:
                await context.bot.edit_message_text(chat_id=uid,message_id=q.message.message_id,
                    text=battleship_private_board(g,uid)+"\n\nFleet ready. Waiting for opponent.")
            else:
                await context.bot.edit_message_text(chat_id=uid,message_id=q.message.message_id,
                    text=battleship_private_board(g,uid)+f"\n\nPlace ship {board['index']+1}/3 (length {BS_FLEET[board['index']]})",
                    reply_markup=battleship_place_keyboard(g,uid))
            ready=all(g["bs_boards"][x]["ready"] for x in players)
            if ready:
                g["bs_started"]=True
                g["bs_turn"]=players[0]
                await context.bot.edit_message_text(chat_id=chat,message_id=g["bs_group_message_id"],
                    text=f"🚢 BATTLESHIP STARTED!\n\n{g['bs_names'][g['bs_turn']]}'s turn. Fire!",
                    reply_markup=battleship_attack_keyboard(g,g["bs_turn"]))
            else:
                status="\n".join(f"{g['bs_names'][x]}: {'Ready' if g['bs_boards'][x]['ready'] else 'Placing'}" for x in players)
                await context.bot.edit_message_text(chat_id=chat,message_id=g["bs_group_message_id"],
                    text="🚢 BATTLESHIP\n\nPrivate placement\n\n"+status)
            return

        if q.message.chat.type not in ("group","supergroup") or q.message.message_id!=g.get("bs_group_message_id"):
            await q.answer("Use the group game panel.",show_alert=True); return
        if len(parts)<3 or parts[2]!=g["id"]:
            await q.answer("Old match.",show_alert=True); return

        if action=="join":
            if g["bs_started"] or uid in players or len(players)>=2:
                await q.answer("Lobby full or unavailable.",show_alert=True); return
            try:
                await context.bot.send_message(chat_id=uid,text="🚢 Joined Battleship! Wait for private ship placement.")
            except Exception:
                await q.answer("Open bot DM and press /start first.",show_alert=True); return
            players.append(uid)
            g["bs_names"][uid]=name
            await q.answer("Joined!")
            roster="\n".join(f"{i+1}. {g['bs_names'][x]}" for i,x in enumerate(players))
            await q.edit_message_text("🚢 BATTLESHIP LOBBY\n\n"+roster+"\n\n2 players required. Open bot DM first.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🙋 JOIN",callback_data=f"bs:join:{g['id']}")],
                    [InlineKeyboardButton("▶️ START",callback_data=f"bs:start:{g['id']}")]
                ]))
            return

        if action=="start":
            if uid!=g["creator"] or g["bs_started"] or len(players)!=2:
                await q.answer("Creator only. Exactly 2 players required.",show_alert=True); return
            g["bs_chat"]=chat
            g["bs_boards"]={x:{"ships":[],"hits":set(),"misses":set(),"occupied":set(),
                "index":0,"horizontal":True,"ready":False} for x in players}
            g["bs_results"]={x:{} for x in players}
            g["bs_private_messages"]={}
            try:
                for player in players:
                    dm=await context.bot.send_message(chat_id=player,
                        text="🚢 PLACE SHIPS (lengths 3, 2, 2)\n\n"+battleship_private_board(g,player)+"\n\nPlace ship 1/3 (length 3)",
                        reply_markup=battleship_place_keyboard(g,player))
                    g["bs_private_messages"][player]=dm.message_id
            except Exception as e:
                print("Battleship DM error:",e)
                g.pop("bs_boards",None); g.pop("bs_results",None); g.pop("bs_private_messages",None)
                await q.answer("Both players must open bot DM and press /start.",show_alert=True); return
            await q.answer("Private placement started!")
            await q.edit_message_text("🚢 BATTLESHIP\n\nBoth players place ships privately. Fleet positions are hidden.")
            return

        if action=="shot":
            if not g.get("bs_started") or len(parts)!=4 or uid not in players:
                await q.answer("Match not active.",show_alert=True); return
            if uid!=g["bs_turn"]:
                await q.answer("Wait for your turn.",show_alert=True); return
            if g.get("bs_processing"):
                await q.answer("Shot processing.",show_alert=True); return
            try: cell=int(parts[3])
            except ValueError:
                await q.answer("Invalid cell.",show_alert=True); return
            if cell not in range(36) or cell in g["bs_results"][uid]:
                await q.answer("Invalid or repeated shot.",show_alert=True); return
            opponent=players[1] if uid==players[0] else players[0]
            target=g["bs_boards"][opponent]
            g["bs_processing"]=True
            hit=any(cell in ship for ship in target["ships"])
            g["bs_results"][uid][cell]=hit
            (target["hits"] if hit else target["misses"]).add(cell)
            await battleship_update_private_board(context,g,opponent)
            if len(target["hits"])==sum(BS_FLEET):
                streaks[uid]=streaks.get(uid,0)+1
                streaks[opponent]=0
                games.pop(chat,None)
                await q.answer("💥 HIT!")
                await q.edit_message_text(f"🚢 BATTLESHIP FINISHED!\n\n🏆 {g['bs_names'][uid]} wins!\n🔥 Streak: {streaks[uid]}")
                return
            g["bs_turn"]=opponent
            g["bs_processing"]=False
            outcome="💥 HIT!" if hit else "○ MISS!"
            await q.answer(outcome)
            await q.edit_message_text(f"🚢 BATTLESHIP\n\n{g['bs_names'][uid]}: {outcome}\n\n🎯 {g['bs_names'][opponent]}'s turn.",
                reply_markup=battleship_attack_keyboard(g,opponent))
            return
        await q.answer("Unknown action.",show_alert=True)
        return

    if q.data.startswith("imp:"):
        parts = q.data.split(":")
        action = parts[1]

        if action in ("join", "start"):
            chat = q.message.chat_id
        else:
            chat = int(parts[2])

        g = games.get(chat)
        if not g or g.get("type") != "impostor":
            await q.answer("This Impostor game has ended.", show_alert=True)
            return
        if action in ("skip", "vote") and (len(parts) != 5 or parts[3] != g.get("id")):
            await q.answer("This vote belongs to an old match.", show_alert=True)
            return

        players = g["imp_players"]

        if action == "join":
            if g["imp_started"]:
                await q.answer("Game already started!", show_alert=True)
                return
            if uid in players:
                await q.answer("You already joined!")
                return
            try:
                await context.bot.send_message(
                    uid, "✅ You're ready for Impostor! Your secret role will arrive when the creator starts."
                )
            except Exception:
                await q.answer("Open the bot privately and press START first.", show_alert=True)
                return
            await q.answer("Joined!")
            players.append(uid)
            g["imp_names"][uid] = name
            roster = "\n".join(
                f"{i+1}. {g['imp_names'][x]}" for i, x in enumerate(players)
            )
            await q.edit_message_text(
                f"🕵️ IMPOSTOR LOBBY\n\n{roster}\n\n"
                f"Players: {len(players)}\nAt least 3 players needed.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🙋 JOIN IMPOSTOR", callback_data="imp:join")],
                    [InlineKeyboardButton("▶️ START GAME", callback_data="imp:start")]
                ])
            )
            return

        if action == "start":
            if uid != g["creator"] or g["imp_started"]:
                await q.answer("Only the creator can start this game.", show_alert=True)
                return
            if len(players) < 3:
                await q.answer("At least 3 players must join.", show_alert=True)
                return

            g["imp_started"] = True
            await q.answer("Sending secret roles...")
            g["imp_word"] = random.choice(IMPOSTOR_WORDS)
            previous = last_impostor.get(chat)
            eligible = [p for p in players if p != previous] or players
            g["imp_impostor"] = random.choice(eligible)

            failed = []
            for player in players:
                if player == g["imp_impostor"]:
                    card = "🕵️ YOU ARE THE IMPOSTOR!\n\nYou have no secret word. Blend in using the hints!"
                else:
                    card = f"🤫 YOUR SECRET WORD\n\n{g['imp_word']}\n\nDo not reveal it!"
                try:
                    await context.bot.send_message(player, card)
                except Exception:
                    failed.append(g["imp_names"].get(player, str(player)))

            if failed:
                games.pop(chat, None)
                await q.edit_message_text(
                    "⚠️ IMPOSTOR GAME CANCELLED\n\n"
                    "Telegram could not deliver every private role card.\n"
                    f"Players affected: {', '.join(failed)}\n\n"
                    "Please make sure everyone has opened the bot privately "
                    "and pressed START. Then create a fresh game with /ayoo."
                )
                return

            last_impostor[chat] = g["imp_impostor"]
            await q.edit_message_text(
                f"🕵️ IMPOSTOR GAME STARTED!\n\n"
                f"👥 Players: {len(players)}\n"
                "Secret cards have been sent privately.\n"
                "Give one hint each in the group. Never say the exact word!"
            )
            await imp_hint_round(context, chat, g)
            return

        if action == "skip":
            if g.get("imp_phase") != "skip" or uid not in players:
                await q.answer("This vote is not active.", show_alert=True)
                return
            if uid in g["imp_skip_votes"]:
                await q.answer("Your vote is already recorded.", show_alert=True)
                return
            choice = parts[4]
            g["imp_skip_votes"][uid] = choice
            await q.answer("Private vote recorded!")
            if len(g["imp_skip_votes"]) == len(players):
                yes = sum(v == "yes" for v in g["imp_skip_votes"].values())
                if yes > len(players) / 2:
                    await context.bot.send_message(
                        chat, f"⏭️ SKIP PASSED! ({yes}/{len(players)}). Another hint round!"
                    )
                    await imp_hint_round(context, chat, g)
                else:
                    await context.bot.send_message(
                        chat, f"➡️ SKIP FAILED ({yes}/{len(players)}). Proceeding to final vote!"
                    )
                    await imp_final_vote(context, chat, g)
            return

        if action == "vote":
            if g.get("imp_phase") != "vote" or uid not in players:
                await q.answer("Final voting is not active.", show_alert=True)
                return
            if uid in g["imp_votes"]:
                await q.answer("Your vote is already locked.", show_alert=True)
                return
            target = int(parts[4])
            if target not in players or target == uid:
                await q.answer("Invalid vote.", show_alert=True)
                return
            g["imp_votes"][uid] = target
            await q.answer("Vote locked privately!")
            if len(g["imp_votes"]) == len(players):
                counts = {}
                for chosen in g["imp_votes"].values():
                    counts[chosen] = counts.get(chosen, 0) + 1
                high = max(counts.values())
                leaders = [p for p, count in counts.items() if count == high]
                if len(leaders) != 1:
                    result = (
                        "🤝 VOTE TIED!\n"
                        f"The impostor was {g['imp_names'][g['imp_impostor']]}."
                        "\n🕵️ The impostor escapes!"
                    )
                elif leaders[0] == g["imp_impostor"]:
                    result = (
                        f"🎯 IMPOSTOR CAUGHT!\n"
                        f"{g['imp_names'][leaders[0]]} was the impostor!\n"
                        "🏆 The other players win!"
                    )
                else:
                    result = (
                        f"❌ WRONG PERSON!\n"
                        f"{g['imp_names'][leaders[0]]} was innocent.\n"
                        f"🕵️ The impostor was {g['imp_names'][g['imp_impostor']]}!\n"
                        "🏆 The impostor wins!"
                    )
                games.pop(chat, None)
                await context.bot.send_message(
                    chat,
                    "🕵️ IMPOSTOR — FINAL RESULT\n\n"
                    f"Secret word: {g['imp_word']}\n\n{result}\n\n"
                    "Start another game with /ayoo."
                )
            return
        return

    if q.data.startswith("td:"):
        if not g or g.get("type") != "td":
            await q.answer("No active Truth or Dare game.", show_alert=True)
            return
        action=q.data.split(":")[1]
        players=g["td_players"]

        if action == "join":
            if g["td_started"]:
                await q.answer("Game already started!", show_alert=True)
                return
            if uid in players:
                await q.answer("You already joined!")
                return
            await q.answer("Joined!")
            players.append(uid)
            g["td_names"][uid]=name
            g["td_skips"][uid]=0
            await q.edit_message_text(
                "🔥 TRUTH OR DARE LOBBY 🔥\n\n"+
                "\n".join(f"{i+1}. {g['td_names'][x]}" for i,x in enumerate(players))+
                "\n\nJoin before the creator starts!",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🙋 JOIN",callback_data="td:join")],
                    [InlineKeyboardButton("▶️ START",callback_data="td:start")]
                ])
            )
            return

        if action == "start":
            if uid != g["creator"] or g["td_started"] or len(players)<2:
                await q.answer("Creator only. At least 2 players must join.",show_alert=True)
                return
            await q.answer()
            g["td_started"]=True
            g["td_turn"]=0
            await q.edit_message_text(
                f"🔥 TRUTH OR DARE STARTED!\n\n{g['td_names'][players[0]]}'s turn. Choose Truth or Dare.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("💚 TRUTH",callback_data="td:truth"),
                     InlineKeyboardButton("❤️ DARE",callback_data="td:dare")]
                ])
            )
            return

        if not g["td_started"]:
            await q.answer("The creator must start the game first.",show_alert=True)
            return
        current=players[g["td_turn"]]
        if uid != current:
            await q.answer("Wait for your turn!",show_alert=True)
            return

        if action == "skip":
            if q.message.message_id != g.get("td_prompt_id"):
                await q.answer("This is not the current question.",show_alert=True)
                return
            if g["td_skips"][uid] >= 3:
                await q.answer("No skips left! This question is compulsory.",show_alert=True)
                return
            await q.answer()
            g["td_skips"][uid] += 1
            g["td_prompt_id"] = None
            await q.edit_message_text(
                text=f"⏭️ Question skipped.\n\n🔥 {g['td_names'][uid]}'s turn\nSkips left: {3-g['td_skips'][uid]}",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("💚 TRUTH",callback_data="td:truth"),
                     InlineKeyboardButton("❤️ DARE",callback_data="td:dare")]
                ])
            )
            return

        if action in ("truth","dare"):
            if q.message.message_id != g.get("td_panel_id"):
                await q.answer("This turn panel is outdated.", show_alert=True)
                return
            pool=g["td_"+action]
            if not pool:
                await q.answer("No prompts left in this category!",show_alert=True)
                return
            await q.answer()
            prompt=pool.pop(random.randrange(len(pool)))
            g["td_current_kind"]=action
            remaining=3-g["td_skips"][uid]
            kb=InlineKeyboardMarkup([[InlineKeyboardButton(
                f"⏭️ SKIP ({remaining} left)",callback_data="td:skip"
            )]]) if remaining else None
            await context.bot.edit_message_text(
                chat_id=chat, message_id=g["td_panel_id"],
                text=f"🔥 {action.upper()} — {g['td_names'][uid]}'s turn\n\n{prompt}\n\nReply directly to THIS message with your answer."+
                     ("\n⏭️ You may skip this question." if remaining else "\n🔒 No skips left. Answer is compulsory."),
                reply_markup=kb
            )
            g["td_prompt_id"]=g["td_panel_id"]
            return
        return

    if q.data.startswith("select:"):
        if q.data == "select:single_menu":
            await q.edit_message_text("🎮 SINGLE PLAYER\n\nChoose a game:",reply_markup=category_menu(True))
            return
        if q.data == "select:multi_menu":
            await q.edit_message_text("👥 MULTIPLAYER\n\nChoose a game:",reply_markup=category_menu(False))
            return
        if q.data == "select:main_menu":
            await q.edit_message_text("🎮 XO GAME MENU\n\nChoose a category:",reply_markup=menu())
            return
        if not g or uid != g["creator"] or g.get("type"):
            await q.answer("This game selection is unavailable.", show_alert=True)
            return

        if q.data == "select:ttt":
            g.update({
                "type": "ttt", "b": [""]*9,
                "x": None, "o": None, "turn": None, "names": {}
            })
            text = "❌⭕ TIC-TAC-TOE\n\nA new match is open!\nPress JOIN GAME."
        elif q.data == "select:rps":
            g.update({
                "type": "rps_mode_setup", "mode": None,
                "players": [], "choices": {}, "scores": {}, "names": {}
            })
            text = "✊ ROCK PAPER SCISSORS\n\nChoose match mode:"
        elif q.data == "select:rps_arena":
            g.update({
                "type": "rps_arena", "p1": None, "p2": None,
                "names": {}, "arena_choices": {}, "arena_scores": {}
            })
            text = "⚡ RPS ARENA\n\nA private-choice Rock Paper Scissors match!\nTwo players can join. Both must start the bot privately first."
        elif q.data == "select:ludo":
            g.update({"type": "ludo", "players": [], "positions": {}, "names": {}, "turn": 0, "roll": None})
            text = "🎲 LUDO MINI\n\n2–4 players can join. Four tokens each. Join and wait for the creator to start!"

        elif q.data == "select:td":
            truths,dares=td_pools()
            random.shuffle(truths)
            random.shuffle(dares)
            g.update({"type":"td","td_truth":truths,"td_dare":dares,
                      "td_players":[],"td_names":{},"td_skips":{},
                      "td_started":False,"td_panel_id":q.message.message_id})
            text="🔥 TRUTH OR DARE 🔥\n\nJoin the competition!\nEach player gets 3 skips. Reply to your exact question when it's your turn."
        elif q.data == "select:whoami":
            g.update({"type":"whoami_setup"})
            text="🕵️ WHO AM I?\n\nChoose a category:"
        elif q.data == "select:impostor":
            g.update({
                "type": "impostor", "imp_players": [],
                "imp_names": {}, "imp_started": False,
                "imp_phase": "lobby", "imp_skip_votes": {},
                "imp_votes": {}, "imp_round": 0
            })
            text = "🕵️ IMPOSTOR\n\nJoin the game! At least 3 players are needed.\nEveryone must open the bot privately and press START before joining."
        elif q.data == "select:mine":
            g.update({"type":"minesweeper","owner":uid,
                      "mines":set(random.sample(range(36),6)),
                      "revealed":set(),"flags":set(),"mode":"open","over":False})
            text="💣 MINESWEEPER\n\nReveal safe tiles. Numbers show nearby mines. Switch to FLAG to mark suspected mines!"
        elif q.data == "select:detective":
            g.update({"type":"detective","owner":uid})
            detective_new_case(g)
            text = detective_intro(g)
        elif q.data == "select:bsai":
            g.update({"type":"bsai_setup","owner":uid,"difficulty":None})
            text="🚢 BATTLESHIP vs AI\\n\\nChoose difficulty:"
        elif q.data == "select:penai":
            g.update({"type":"penai_setup","owner":uid,"difficulty":None,"round":0,"score":0,"history":[]})
            text="⚽ FOOTBALL PENALTY vs AI\\n\\n5 kicks. Choose difficulty:"
        elif q.data == "select:atlas":
            g.update(atlas_new_game(uid, name))
            g["atlas_panel_id"] = q.message.message_id
            text = (
                "🌍 ATLAS WORLD\\n\\n"
                "👥 2–10 players\\n"
                "❤️ 2 lives each\\n"
                "⏱️ 20 seconds per turn\\n\\n"
                "Join the lobby. The host starts the match!"
            )
        elif q.data == "select:battleship":
            g.update({
                "type": "battleship", "bs_players": [], "bs_names": {},
                "bs_started": False, "bs_group_message_id": q.message.message_id
            })
            text = "🚢 BATTLESHIP\n\nTwo players. Place ships manually on a 6×6 grid in private bot DMs. Then take turns firing!"
        elif q.data == "select:2048":
            b = [[0]*4 for _ in range(4)]
            for _ in range(2):
                r,c = random.choice([(r,c) for r in range(4) for c in range(4) if not b[r][c]])
                b[r][c] = 2
            g.update({"type":"2048","owner":uid,"board":b,"score":0})
            text = "🔢 2048 SINGLE PLAYER\n\n" + "\n".join(" ".join(str(x or '⬜') for x in row) for row in b) + "\n\nScore: 0"
        elif q.data == "select:num":
            g.update({
                "type": "number", "p1": None, "p2": None,
                "turn": None, "secret": None, "names": {}
            })
            text = "🔢 NUMBER GUESSING BATTLE\n\nJoin the game and guess the secret number from 1 to 10!"
        else:
            await q.answer("Unknown game selection.", show_alert=True)
            return
        if g["type"] in ("bsai_setup","penai_setup"):
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🟢 EASY",callback_data=f"{'bsai' if g['type']=='bsai_setup' else 'penai'}:easy")],
                [InlineKeyboardButton("🟡 MEDIUM",callback_data=f"{'bsai' if g['type']=='bsai_setup' else 'penai'}:medium")],
                [InlineKeyboardButton("🔴 HARD",callback_data=f"{'bsai' if g['type']=='bsai_setup' else 'penai'}:hard")],
                [InlineKeyboardButton("💀 EXTREME",callback_data=f"{'bsai' if g['type']=='bsai_setup' else 'penai'}:extreme")]
            ])
        elif g["type"] == "rps_mode_setup":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("👥 2 PLAYERS", callback_data="rpsmode:2")],
                [InlineKeyboardButton("👥 3 PLAYERS", callback_data="rpsmode:3")]
            ])
        elif g["type"] == "rps_target_setup":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("5 Points", callback_data="rpspoints:5"),
                 InlineKeyboardButton("10 Points", callback_data="rpspoints:10")],
                [InlineKeyboardButton("15 Points", callback_data="rpspoints:15"),
                 InlineKeyboardButton("20 Points", callback_data="rpspoints:20")]
            ])
        elif g["type"] == "whoami_setup":
            keyboard=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏏 Cricket",callback_data="whoami:cat:cricket")],
                [InlineKeyboardButton("🎬 Bollywood",callback_data="whoami:cat:bollywood")],
                [InlineKeyboardButton("⚽ Football",callback_data="whoami:cat:football")]
            ])
        elif g["type"] == "number":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 JOIN GAME", callback_data="numjoin")]
            ])
        elif g["type"] == "ludo":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 JOIN LUDO", callback_data="ludojoin")],
                [InlineKeyboardButton("▶️ START MATCH", callback_data="ludostart")]
            ])

        elif g["type"] == "td":
            keyboard=InlineKeyboardMarkup([
                [InlineKeyboardButton("🙋 JOIN",callback_data="td:join")],
                [InlineKeyboardButton("▶️ START",callback_data="td:start")]
            ])
        elif g["type"] == "rps_arena":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 JOIN RPS ARENA", callback_data="arena:join")]
            ])
        elif g["type"] == "impostor":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🙋 JOIN IMPOSTOR", callback_data="imp:join")],
                [InlineKeyboardButton("▶️ START GAME", callback_data="imp:start")]
            ])
        elif g["type"] == "minesweeper":
            keyboard = InlineKeyboardMarkup(
                [[InlineKeyboardButton("⬛", callback_data=f"mine:open:{r*6+c}")
                  for c in range(6)] for r in range(6)] +
                [[InlineKeyboardButton("🚩 FLAG MODE" if g["mode"]=="flag" else "👆 REVEAL MODE", callback_data="mine:mode"),
                  InlineKeyboardButton("🔄 RESTART", callback_data="mine:restart")]]
            )
        elif g["type"] == "atlas":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🙋 JOIN ATLAS", callback_data=f"atlas:join:{g['id']}")],
                [InlineKeyboardButton("▶️ START ATLAS", callback_data=f"atlas:start:{g['id']}")]
            ])
        elif g["type"] == "battleship":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("🙋 JOIN BATTLESHIP", callback_data=f"bs:join:{g['id']}")],
                [InlineKeyboardButton("▶️ START MATCH", callback_data=f"bs:start:{g['id']}")]
            ])
        elif g["type"] == "detective":
            keyboard = detective_keyboard(g)
        elif g["type"] == "2048":
            keyboard = InlineKeyboardMarkup([
                [InlineKeyboardButton("⬆️", callback_data="2048:up")],
                [InlineKeyboardButton("⬅️", callback_data="2048:left"),
                 InlineKeyboardButton("⬇️", callback_data="2048:down"),
                 InlineKeyboardButton("➡️", callback_data="2048:right")],
                [InlineKeyboardButton("🔄 RESTART", callback_data="2048:restart")]
            ])
        else:
            keyboard = join_menu()
        await q.answer()
        await q.edit_message_text(text, reply_markup=keyboard)
        if g.get("type") == "detective":
            await q.message.reply_photo(photo=detective_poster(), caption="🕵️ NEW DETECTIVE CASE")
        return

    if q.data.startswith("rpsmode:"):
        if not g or g.get("type") != "rps_mode_setup" or uid != g["creator"]:
            await q.answer("Only the host can choose the mode.", show_alert=True)
            return
        g["mode"] = int(q.data.split(":")[1])
        await q.answer()
        g["type"] = "rps_target_setup"
        await q.edit_message_text(
            f"✊ ROCK PAPER SCISSORS\n\n"
            f"Mode: {g['mode']} Players\n"
            "Choose the winning target:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("5 Points", callback_data="rpspoints:5"),
                 InlineKeyboardButton("10 Points", callback_data="rpspoints:10")],
                [InlineKeyboardButton("15 Points", callback_data="rpspoints:15"),
                 InlineKeyboardButton("20 Points", callback_data="rpspoints:20")]
            ])
        )
        return

    if q.data.startswith("rpspoints:"):
        if not g or g.get("type") != "rps_target_setup" or uid != g["creator"]:
            await q.answer("Only the host can choose the target.", show_alert=True)
            return
        g["target"] = int(q.data.split(":")[1])
        await q.answer()
        g["type"] = "rps"
        g["players"] = []
        g["choices"] = {}
        g["scores"] = {}
        await q.edit_message_text(
            f"✊ ROCK PAPER SCISSORS\n\n"
            f"Mode: {g['mode']} Players\n"
            f"Target: {g['target']} points\n\n"
            "Waiting for players...",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 JOIN GAME", callback_data="rpsjoin")]
            ])
        )
        return

    if q.data == "rpsjoin":
        if not g or g.get("type") != "rps":
            await q.answer("No Rock Paper Scissors lobby.", show_alert=True)
            return
        if uid in g["players"]:
            await q.answer("You already joined!", show_alert=True)
            return
        if len(g["players"]) >= g["mode"]:
            await q.answer("Match is full!", show_alert=True)
            return

        await q.answer("Joined!")
        g["players"].append(uid)
        g["names"][uid] = name
        g["scores"][uid] = 0

        if len(g["players"]) < g["mode"]:
            roster = "\n".join(
                f"👤 {g['names'][u]}" for u in g["players"]
            )
            await q.edit_message_text(
                f"✊ ROCK PAPER SCISSORS\n\n"
                f"Mode: {g['mode']} Players | Target: {g['target']}\n\n"
                f"{roster}\n\n"
                f"Waiting for {g['mode'] - len(g['players'])} more player(s)...",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🎮 JOIN GAME", callback_data="rpsjoin")]
                ])
            )
            return

        roster = "\n".join(
            f"👤 {g['names'][u]}" for u in g["players"]
        )
        await q.edit_message_text(
            f"✊ ROCK PAPER SCISSORS MATCH STARTED!\n\n"
            f"Mode: {g['mode']} Players | Target: {g['target']}\n\n"
            f"{roster}\n\nEveryone choose secretly!",
            reply_markup=rps_menu()
        )
        return

    if q.data.startswith("rps:"):
        if not g or g.get("type") != "rps":
            await q.answer("Match ended!", show_alert=True)
            return
        players = g["players"]
        if uid not in players:
            await q.answer("You are not playing in this match!", show_alert=True)
            return
        if uid in g["choices"]:
            await q.answer("Your choice is already locked!", show_alert=True)
            return

        choice = q.data.split(":")[1]
        if choice not in ("rock", "paper", "scissors"):
            await q.answer("Invalid choice!", show_alert=True)
            return
        g["choices"][uid] = choice
        await q.answer("Choice locked!")

        if len(g["choices"]) < len(players):
            return

        labels = {
            "rock": "✊ Rock",
            "paper": "✋ Paper",
            "scissors": "✌️ Scissors"
        }
        beats = {"rock": "scissors", "paper": "rock", "scissors": "paper"}

        round_points = {u: 0 for u in players}
        for i, a in enumerate(players):
            for b in players[i + 1:]:
                ca, cb = g["choices"][a], g["choices"][b]
                if ca == cb:
                    continue
                if beats[ca] == cb:
                    round_points[a] += 1
                else:
                    round_points[b] += 1

        for u in players:
            g["scores"][u] += round_points[u]

        winners = [u for u in players if round_points[u] > 0]
        if not winners:
            result = "🤝 ROUND DRAW! No points awarded."
        else:
            result = "🏆 ROUND POINTS:\n" + "\n".join(
                f"{g['names'][u]}: +{round_points[u]}"
                for u in players
            )

        scoreboard = "\n".join(
            f"{g['names'][u]}: {g['scores'][u]}" for u in players
        )
        reached = [u for u in players if g["scores"][u] >= g["target"]]

        choices_text = "\n".join(
            f"👤 {g['names'][u]}: {labels[g['choices'][u]]}"
            for u in players
        )

        if reached:
            highest = max(g["scores"][u] for u in reached)
            match_winners = [u for u in reached if g["scores"][u] == highest]

            if len(match_winners) == 1:
                winner = match_winners[0]
                streaks[winner] = streaks.get(winner, 0) + 1
                for u in players:
                    if u != winner:
                        streaks[u] = 0
                final = (
                    f"\n\n🏆 MATCH WINNER: {g['names'][winner]}!"
                    f"\n🔥 Winning streak: {streaks[winner]}"
                )
            else:
                for u in players:
                    streaks[u] = 0
                final = "\n\n🤝 MATCH DRAW! Multiple players reached the target with the same score."

            games.pop(chat, None)
            await q.edit_message_text(
                f"✊ ROCK PAPER SCISSORS - FINAL RESULT\n\n"
                f"{choices_text}\n\n{result}\n\n"
                f"📊 FINAL SCORE\n{scoreboard}{final}\n\n"
                "Play again with /ayoo"
            )
            return

        g["choices"] = {}
        await q.edit_message_text(
            f"✊ ROCK PAPER SCISSORS - ROUND RESULT\n\n"
            f"{choices_text}\n\n{result}\n\n"
            f"📊 SCORE\n{scoreboard}\n\nNext round: choose!",
            reply_markup=rps_menu()
        )
        return

    if q.data == "ludojoin":
        if not g or g.get("type") != "ludo":
            await q.answer("No active Ludo game.", show_alert=True)
            return
        if uid in g["players"]:
            await q.answer("Already joined!", show_alert=True)
            return
        if len(g["players"]) >= 4:
            await q.answer("Ludo is full!", show_alert=True)
            return
        await q.answer()
        g["players"].append(uid)
        g["names"][uid] = name
        g["positions"][uid] = [-1, -1, -1, -1]
        roster = "\n".join(f"{i+1}. {g['names'][u]}" for i, u in enumerate(g["players"]))
        await show_ludo(
            q, g,
            "🎲 LUDO MINI — PLAYERS JOINED\n\n" + roster +
            "\n\nNeed at least 2 players. Creator can start.",
            InlineKeyboardMarkup([
                [InlineKeyboardButton("🎮 JOIN LUDO", callback_data="ludojoin")],
                [InlineKeyboardButton("▶️ START MATCH", callback_data="ludostart")]
            ])
        )
        return

    if q.data == "ludostart":
        if not g or g.get("type") != "ludo" or uid != g["creator"]:
            await q.answer("Only creator can start.", show_alert=True)
            return
        if len(g["players"]) < 2:
            await q.answer("Need at least 2 players.", show_alert=True)
            return
        await q.answer()
        g["turn"] = 0
        player = g["players"][0]
        await show_ludo(
            q, g, f"🎲 LUDO MINI STARTED!\n\n{g['names'][player]}'s turn.",
            InlineKeyboardMarkup([
                [InlineKeyboardButton("🎲 ROLL DICE", callback_data="ludoroll")]
            ])
        )
        return

    if q.data == "ludoroll":
        if not g or g.get("type") != "ludo":
            await q.answer("No active Ludo game.", show_alert=True)
            return
        player = g["players"][g["turn"]]
        if uid != player:
            await q.answer("Wait for your turn!", show_alert=True)
            return
        if g["roll"] is not None:
            await q.answer("Choose a token first!", show_alert=True)
            return
        await q.answer()
        roll = random.randint(1, 6)
        g["roll"] = roll
        movable = [i for i, pos in enumerate(g["positions"][player])
                   if pos < 20 and (pos >= 0 or roll == 6)]
        if not movable:
            g["roll"] = None
            g["turn"] = (g["turn"] + 1) % len(g["players"])
            nxt = g["players"][g["turn"]]
            await show_ludo(
                q, g, f"🎲 {g['names'][player]} rolled {roll}. No move!\n\n{g['names'][nxt]}'s turn.",
                InlineKeyboardMarkup([
                    [InlineKeyboardButton("🎲 ROLL DICE", callback_data="ludoroll")]
                ])
            )
            return
        await show_ludo(
            q, g, f"🎲 {g['names'][player]} rolled {roll}. Choose a token:",
            InlineKeyboardMarkup([
                [InlineKeyboardButton(f"Token {i+1}", callback_data=f"ludomove:{i}")]
                for i in movable
            ])
        )
        return

    if q.data.startswith("ludomove:"):
        if not g or g.get("type") != "ludo" or g.get("roll") is None:
            await q.answer("No active Ludo move.", show_alert=True)
            return
        player = g["players"][g["turn"]]
        if uid != player:
            await q.answer("Not your turn!", show_alert=True)
            return
        token = int(q.data.split(":")[1])
        positions = g["positions"][player]
        roll = g["roll"]
        if token not in range(4) or positions[token] >= 20 or (positions[token] == -1 and roll != 6):
            await q.answer("Invalid token.", show_alert=True)
            return
        await q.answer()
        positions[token] = 0 if positions[token] == -1 else min(20, positions[token] + roll)
        landed = positions[token]
        captured = []
        if landed < 20 and landed not in {0, 5, 10, 15}:
            for opponent in g["players"]:
                if opponent != player:
                    for i, pos in enumerate(g["positions"][opponent]):
                        if pos == landed:
                            g["positions"][opponent][i] = -1
                            captured.append(g["names"][opponent])
        g["roll"] = None
        if all(pos == 20 for pos in positions):
            streaks[player] = streaks.get(player, 0) + 1
            for opponent in g["players"]:
                if opponent != player:
                    streaks[opponent] = 0
            games.pop(chat, None)
            await show_ludo(
                q, g,
                f"🏆 LUDO FINISHED!\n\nWinner: {g['names'][player]}!\n🔥 Winning streak: {streaks[player]}",
                None
            )
            return
        if roll != 6:
            g["turn"] = (g["turn"] + 1) % len(g["players"])
        nxt = g["players"][g["turn"]]
        status = "\n".join(
            f"{g['names'][u]}: " + " | ".join(
                "🏁" if x == 20 else "🏠" if x == -1 else str(x)
                for x in g["positions"][u]
            ) for u in g["players"]
        )
        extra = "\n🎯 Captured: " + ", ".join(captured) if captured else ""
        await show_ludo(
            q, g,
            f"🎲 LUDO MINI\n\n{status}{extra}\n\n➡️ {g['names'][nxt]}'s turn!",
            InlineKeyboardMarkup([
                [InlineKeyboardButton("🎲 ROLL DICE", callback_data="ludoroll")]
            ])
        )
        return

    if q.data.startswith("mine:"):
        if not g or g.get("type")!="minesweeper" or uid!=g["owner"]:
            await q.answer("This isn't your game.", show_alert=True)
            return
        action=q.data.split(":")
        if action[1] in ("open", "flag"):
            try:
                tile = int(action[2])
            except (ValueError, IndexError):
                await q.answer("Invalid tile.", show_alert=True)
                return
            if tile not in range(36):
                await q.answer("Invalid tile.", show_alert=True)
                return
        await q.answer()
        if action[1]=="mode":
            g["mode"]="flag" if g["mode"]=="open" else "open"
        elif action[1]=="restart":
            g.update({"mines":set(random.sample(range(36),6)),
                      "revealed":set(),"flags":set(),"mode":"open","over":False})
        elif action[1] in ("open","flag") and not g["over"]:
            i=int(action[2])
            if action[1]=="flag" or g["mode"]=="flag":
                if i not in g["revealed"]:
                    if i in g["flags"]: g["flags"].remove(i)
                    else: g["flags"].add(i)
            elif i not in g["flags"] and i not in g["revealed"]:
                if i in g["mines"]:
                    g["over"]=True
                else:
                    todo=[i]
                    while todo:
                        x=todo.pop()
                        if x in g["revealed"] or x in g["mines"]: continue
                        g["revealed"].add(x)
                        r,c=divmod(x,6)
                        near=[rr*6+cc for rr in range(max(0,r-1),min(6,r+2))
                              for cc in range(max(0,c-1),min(6,c+2)) if (rr,cc)!=(r,c)]
                        count=sum(n in g["mines"] for n in near)
                        if count==0: todo.extend(n for n in near if n not in g["revealed"])
                if len(g["revealed"])==30: g["over"]=True
        rows=[]
        for r in range(6):
            row=[]
            for c in range(6):
                i=r*6+c
                if i in g["revealed"]: label="·"
                elif g["over"] and i in g["mines"]: label="💣"
                elif i in g["flags"]: label="🚩"
                else: label="⬛"
                if i in g["revealed"]:
                    n=sum((rr*6+cc) in g["mines"] for rr in range(max(0,r-1),min(6,r+2))
                          for cc in range(max(0,c-1),min(6,c+2)) if (rr,cc)!=(r,c))
                    label=str(n) if n else "▫️"
                row.append(InlineKeyboardButton(label,callback_data=f"mine:{g['mode']}:{i}"))
            rows.append(row)
        rows.append([InlineKeyboardButton("🚩 FLAG MODE" if g["mode"]=="flag" else "👆 REVEAL MODE",callback_data="mine:mode"),
                     InlineKeyboardButton("🔄 RESTART",callback_data="mine:restart")])
        status="💥 BOOM! Game over." if g["over"] and len(g["revealed"])!=30 else "🏆 YOU WIN!" if len(g["revealed"])==30 else f"🚩 Flags: {len(g['flags'])}/6"
        await q.edit_message_text("💣 MINESWEEPER\n━━━━━━━━━━━━\n"+status,
                                  reply_markup=InlineKeyboardMarkup(rows))
        return

    if q.data.startswith("2048:"):
        if not g or g.get("type") != "2048":
            await q.answer("No active 2048 game.", show_alert=True)
            return
        if uid != g["owner"]:
            await q.answer("This is not your 2048 game.", show_alert=True)
            return
        await q.answer()
        direction = q.data.split(":")[1]
        if direction == "restart":
            b = [[0]*4 for _ in range(4)]
            for _ in range(2):
                r,c = random.choice([(r,c) for r in range(4) for c in range(4) if not b[r][c]])
                b[r][c] = 2
            g.update({"board":b,"score":0})
        else:
            b = g["board"]
            old = [row[:] for row in b]
            def compress(line):
                vals = [x for x in line if x]
                out, gained, i = [], 0, 0
                while i < len(vals):
                    if i+1 < len(vals) and vals[i] == vals[i+1]:
                        v = vals[i]*2
                        out.append(v)
                        gained += v
                        i += 2
                    else:
                        out.append(vals[i])
                        i += 1
                return out + [0]*(4-len(out)), gained
            if direction in ("left","right"):
                for r in range(4):
                    line = b[r][:] if direction == "left" else b[r][::-1]
                    new,gain = compress(line)
                    b[r] = new if direction == "left" else new[::-1]
                    g["score"] += gain
            else:
                for c in range(4):
                    line = [b[r][c] for r in range(4)]
                    if direction == "down":
                        line.reverse()
                    new,gain = compress(line)
                    if direction == "down":
                        new.reverse()
                    for r in range(4):
                        b[r][c] = new[r]
                    g["score"] += gain
            if b != old:
                empty = [(r,c) for r in range(4) for c in range(4) if not b[r][c]]
                if empty:
                    r,c = random.choice(empty)
                    b[r][c] = 4 if random.random() < .1 else 2
        won = any(2048 in row for row in g["board"])
        full = all(all(row) for row in g["board"])
        stuck = full and all(
            g["board"][r][c] != g["board"][r+1][c]
            for r in range(3) for c in range(4)
        ) and all(
            g["board"][r][c] != g["board"][r][c+1]
            for r in range(4) for c in range(3)
        )
        status = "\n🏆 YOU REACHED 2048!" if won else "\n🏁 GAME OVER!" if stuck else ""
        await q.edit_message_text(
            "🎮 2048 — NUMBER PUZZLE\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "⬅️ ➡️ ⬆️ ⬇️  Move the tiles\n\n" +
            "\n".join("  ".join(f"{x or '·':^5}" for x in row) for row in g["board"]) +
            f"\n\n⭐ SCORE: {g['score']}\n"
            "🎯 Combine matching numbers to reach 2048!" + status,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("⬆️", callback_data="2048:up")],
                [InlineKeyboardButton("⬅️", callback_data="2048:left"),
                 InlineKeyboardButton("⬇️", callback_data="2048:down"),
                 InlineKeyboardButton("➡️", callback_data="2048:right")],
                [InlineKeyboardButton("🔄 RESTART", callback_data="2048:restart")]
            ])
        )
        return

    if q.data == "numjoin":
        if not g or g.get("type") != "number":
            await q.answer("No Number Guessing lobby.", show_alert=True)
            return
        if g["p1"] is None:
            await q.answer("Joined!")
            g["p1"] = uid
            g["names"][uid] = name
            await q.edit_message_text(
                f"🔢 NUMBER GUESSING BATTLE\n\n{name} joined!\nWaiting for Player 2...",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🎮 JOIN GAME", callback_data="numjoin")]
                ])
            )
            return
        if g["p1"] == uid:
            await q.answer("Waiting for another player!", show_alert=True)
            return
        if g["p2"] is not None:
            await q.answer("The match is full.", show_alert=True)
            return
        await q.answer("Joined!")
        g["p2"] = uid
        g["names"][uid] = name
        g["secret"] = random.randint(1, 10)
        g["turn"] = g["p1"]
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(str(n), callback_data=f"numguess:{n}") for n in range(1, 6)],
            [InlineKeyboardButton(str(n), callback_data=f"numguess:{n}") for n in range(6, 11)]
        ])
        await q.edit_message_text(
            f"🔢 NUMBER GUESSING BATTLE STARTED!\n\n"
            f"👤 {g['names'][g['p1']]}\n👤 {g['names'][g['p2']]}\n\n"
            f"🎯 {g['names'][g['turn']]}: Guess the number (1–10)!",
            reply_markup=keyboard
        )
        return

    if q.data.startswith("numguess:"):
        if not g or g.get("type") != "number" or g.get("p2") is None:
            await q.answer("No active number match.", show_alert=True)
            return
        if uid != g["turn"]:
            await q.answer("Wait for your turn!", show_alert=True)
            return
        try:
            guess = int(q.data.split(":")[1])
        except (ValueError, IndexError):
            await q.answer("Invalid guess.", show_alert=True)
            return
        if guess not in range(1, 11):
            await q.answer("Invalid guess.", show_alert=True)
            return
        await q.answer()
        if guess == g["secret"]:
            winner = uid
            loser = g["p2"] if uid == g["p1"] else g["p1"]
            streaks[winner] = streaks.get(winner, 0) + 1
            streaks[loser] = 0
            games.pop(chat, None)
            await q.edit_message_text(
                f"🔢 NUMBER GUESSING BATTLE - RESULT\n\n"
                f"🎯 Secret number: {g['secret']}\n"
                f"🏆 Winner: {g['names'][winner]}!\n"
                f"🔥 Winning streak: {streaks[winner]}\n"
                f"💔 {g['names'][loser]} streak: 0\n\n"
                f"Play again with /ayoo"
            )
            return

        hint = "Higher! ⬆️" if guess < g["secret"] else "Lower! ⬇️"
        g["turn"] = g["p2"] if uid == g["p1"] else g["p1"]
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton(str(n), callback_data=f"numguess:{n}") for n in range(1, 6)],
            [InlineKeyboardButton(str(n), callback_data=f"numguess:{n}") for n in range(6, 11)]
        ])
        await q.edit_message_text(
            f"🔢 NUMBER GUESSING BATTLE\n\n"
            f"{g['names'][uid]} guessed {guess}.\n"
            f"{hint}\n\n"
            f"➡️ Next turn: {g['names'][g['turn']]}",
            reply_markup=keyboard
        )
        return

    if q.data == "join":
        if not g or g.get("type") != "ttt":
            await q.answer("No Tic-Tac-Toe lobby.", show_alert=True)
            return
        if not g:
            await q.answer("No open match.", show_alert=True)
            return
        if g["x"] is None:
            await q.answer()
            g["x"] = uid
            g["names"][uid] = name
            await q.edit_message_text(
                f"❌⭕ XO ARENA\n\n❌ {name} joined!\nWaiting for Player 2 ⭕...",
                reply_markup=join_menu()
            )
            return
        if g["x"] == uid:
            await q.answer("Waiting for another player!", show_alert=True)
            return
        print(f"TTT JOIN DEBUG: chat={chat}, uid={uid}, x={g['x']}, o={g['o']}, game={g['id']}")
        if g.get("o") not in (None, uid):
            await q.answer("Match is full!", show_alert=True)
            return
        if g.get("o") == uid:
            await q.answer("You're already Player 2. Restoring match!")
            g["names"][uid] = name
            if g.get("turn") is None:
                g["turn"] = g["x"]
            await q.edit_message_text(
                f"🏆 MATCH STARTED!\n\n❌ {g['names'][g['x']]}\n⭕ {g['names'][g['o']]}\n\n"
                f"{'❌' if g['turn'] == g['x'] else '⭕'} YOUR TURN!",
                reply_markup=board(g)
            )
            return

        await q.answer()
        g["o"] = uid
        g["names"][uid] = name
        g["turn"] = g["x"]
        await q.edit_message_text(
            f"🏆 MATCH STARTED!\n\n❌ {g['names'][g['x']]}\n⭕ {name}\n\n❌ YOUR TURN!",
            reply_markup=board(g)
        )
        return

    if q.data.startswith("move:"):
        if not g or g.get("type") != "ttt":
            await q.answer("Match ended or unavailable!", show_alert=True)
            return

        try:
            _, gid, index = q.data.split(":")
            index = int(index)
        except (ValueError, TypeError):
            await q.answer("Invalid move!", show_alert=True)
            return

        if gid != g.get("id"):
            await q.answer("This is an old game board!", show_alert=True)
            return

        if g.get("x") is None or g.get("o") is None or g.get("turn") is None:
            await q.answer("Both players must join first!", show_alert=True)
            return

        if uid not in (g["x"], g["o"]):
            await q.answer("You are not playing this match!", show_alert=True)
            return

        if uid != g["turn"]:
            await q.answer("Not your turn!", show_alert=True)
            return

        if index not in range(9):
            await q.answer("Invalid square.", show_alert=True)
            return

        if g["b"][index]:
            await q.answer("Square occupied!", show_alert=True)
            return

        await q.answer()
        mark = "❌" if uid == g["x"] else "⭕"
        g["b"][index] = mark
        win = check(g["b"])

        if win:
            if win == "DRAW":
                result = "🤝 IT'S A DRAW!"
            else:
                winner_id = uid
                loser_id = g["o"] if uid == g["x"] else g["x"]
                streaks[winner_id] = streaks.get(winner_id, 0) + 1
                streaks[loser_id] = 0
                result = (
                    f"🏆 {g['names'][winner_id]} WINS!\n"
                    f"🔥 Winning streak: {streaks[winner_id]}\n"
                    f"💔 {g['names'][loser_id]} streak: 0"
                )

            games.pop(chat, None)
            await q.edit_message_text(
                f"🎮 XO MATCH FINISHED\n\n{result}\n\nStart another match with /ayoo"
            )
            return

        g["turn"] = g["o"] if uid == g["x"] else g["x"]
        symbol = "❌" if g["turn"] == g["x"] else "⭕"
        await q.edit_message_text(
            f"🎮 XO ARENA\n\n❌ {g['names'][g['x']]}\n⭕ {g['names'][g['o']]}\n\n{symbol} YOUR TURN!",
            reply_markup=board(g)
        )
        return

async def td_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not chat or not user:
        return
    if await atlas_message(update, context, games):
        return
    if not message.reply_to_message:
        return

    g = games.get(chat.id)

    if g and g.get("type") == "whoami" and g.get("whoami_started"):
        if message.reply_to_message and message.reply_to_message.message_id == g.get("whoami_clue_id"):
            if user.id not in g.get("whoami_players", []) or g.get("whoami_round_done"):
                return
            answer = " ".join(message.text.lower().strip().replace("!", "").replace(".", "").split()) if message.text else ""
            accepted = [" ".join(x.lower().split()) for x in g.get("whoami_aliases", [])]
            if answer in accepted:
                g["whoami_round_done"] = True
                g.setdefault("whoami_scores", {})[user.id] = g["whoami_scores"].get(user.id, 0) + 1
                await message.reply_text(
                    f"✅ Correct, {g['whoami_names'].get(user.id, 'Player')}! The answer was {g['whoami_answer']}."
                )
                try:
                    await context.bot.edit_message_reply_markup(
                        chat_id=chat.id, message_id=g["whoami_clue_id"], reply_markup=None
                    )
                except Exception:
                    pass
                g["whoami_round"] += 1
                await whoami_new_round(context, chat.id, g)
            return

    if not g or g.get("type") != "td" or not g.get("td_started"):
        return

    if message.reply_to_message.message_id != g.get("td_prompt_id"):
        return

    players = g.get("td_players", [])
    if not players:
        return

    turn = g.get("td_turn", 0)
    if turn >= len(players) or players[turn] != user.id:
        return

    g["td_prompt_id"] = None
    g["td_turn"] = (turn + 1) % len(players)
    next_player = players[g["td_turn"]]

    await context.bot.edit_message_text(
        chat_id=chat.id,
        message_id=g["td_panel_id"],
        text=(
            f"✅ Answer received from {g['td_names'].get(user.id, 'Player')}!\n\n"
            f"🔥 {g['td_names'].get(next_player, 'Next player')}'s turn. "
            "Choose Truth or Dare."
        ),
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton("💚 TRUTH", callback_data="td:truth"),
                InlineKeyboardButton("❤️ DARE", callback_data="td:dare")
            ]
        ])
    )


async def end_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    user = update.effective_user

    if chat.type not in ("group", "supergroup"):
        await update.message.reply_text("Use /end in the game group.")
        return

    g = games.get(chat.id)
    if not g:
        await update.message.reply_text("No active match to end.")
        return

    allowed_ids = {
        g.get("creator"), g.get("x"), g.get("o"),
        g.get("p1"), g.get("p2"), g.get("owner")
    }
    for key in ("players", "td_players", "whoami_players", "imp_players", "bs_players", "atlas_players"):
        allowed_ids.update(g.get(key, []))
    allowed = user.id in allowed_ids

    if not allowed:
        try:
            member = await context.bot.get_chat_member(chat.id, user.id)
            allowed = member.status in ("administrator", "creator")
        except Exception:
            allowed = False

    if not allowed:
        await update.message.reply_text("Only the match creator, players, or group admins can end this match.")
        return

    games.pop(chat.id, None)
    if g.get("id"):
        arena_rooms.pop(g["id"], None)
    await update.message.reply_text("🛑 MATCH ENDED!\n\nA new match can be started with /ayoo.")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎮 XO GAME ARENA\n\nAdd me to a group and use /ayoo to choose a game!"
    )



def verify_telegram_init_data(init_data, bot_token):
    if not init_data or not bot_token:
        return None
    try:
        pairs = parse_qsl(init_data, keep_blank_values=True)
        if len({key for key, _ in pairs}) != len(pairs):
            return None
        fields = dict(pairs)
        received_hash = fields.pop("hash", None)
        if not received_hash:
            return None
        data_check_string = "\n".join(
            f"{key}={value}" for key, value in sorted(fields.items())
        )
        secret_key = hmac.new(
            b"WebAppData", bot_token.encode(), hashlib.sha256
        ).digest()
        calculated_hash = hmac.new(
            secret_key, data_check_string.encode(), hashlib.sha256
        ).hexdigest()
        if not hmac.compare_digest(calculated_hash, received_hash):
            return None
        auth_date = int(fields.get("auth_date", "0"))
        now = int(time.time())
        if auth_date <= 0 or auth_date > now + 60 or now - auth_date > 86400:
            return None
        user = json.loads(fields.get("user", "{}"))
        return user if isinstance(user, dict) and user.get("id") else None
    except (ValueError, TypeError, json.JSONDecodeError):
        return None

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Authorization, Content-Type",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
}

def arena_authorize(request, room_id):
    init_data = request.headers.get("Authorization", "")
    if init_data.startswith("tma "):
        init_data = init_data[4:]

    user = verify_telegram_init_data(init_data, os.getenv("XO_TOKEN"))
    room = arena_rooms.get(room_id)

    if not user or not room:
        return None, None, web.json_response(
            {"error": "Invalid session or room."}, status=401,
            headers=CORS_HEADERS
        )

    uid = user.get("id")
    key = request.query.get("key") or ""

    if uid not in (room.get("p1"), room.get("p2")):
        return None, None, web.json_response(
            {"error": "You are not a player in this room."}, status=403,
            headers=CORS_HEADERS
        )

    saved_key = room.get("arena_tokens", {}).get(uid, "")
    if not saved_key or not hmac.compare_digest(key, saved_key):
        return None, None, web.json_response(
            {"error": "Invalid player key."}, status=403,
            headers=CORS_HEADERS
        )

    return room, uid, None


async def arena_options(request):
    return web.Response(headers=CORS_HEADERS)


async def arena_state(request):
    room_id = request.query.get("room", "")
    room, uid, error = arena_authorize(request, room_id)
    if error:
        return error

    opponent = room["p2"] if uid == room["p1"] else room["p1"]
    scores = room.setdefault("arena_scores", {})
    scores.setdefault(room["p1"], 0)
    scores.setdefault(room["p2"], 0)

    history = []
    for item in room.setdefault("arena_history", []):
        history.append({
            "round": item["round"],
            "my_choice": item["choices"].get(uid),
            "opponent_choice": item["choices"].get(opponent),
            "winner": item["winner"],
            "winner_name": item["winner_name"],
        })

    current = room.setdefault("arena_rounds", {}).setdefault(
        str(room.setdefault("arena_round", 1)), {"choices": {}}
    )

    finished = max(scores.values(), default=0) >= 2

    return web.json_response({
        "ok": True,
        "round": room["arena_round"],
        "my_score": scores[uid],
        "opponent_score": scores[opponent],
        "my_choice_submitted": uid in current["choices"],
        "waiting": uid in current["choices"] and len(current["choices"]) < 2,
        "history": history,
        "finished": finished,
        "match_winner": (
            room["p1"] if scores[room["p1"]] >= 2
            else room["p2"] if scores[room["p2"]] >= 2
            else None
        ),
    }, headers=CORS_HEADERS)


async def arena_choice(request):
    try:
        data = await request.json()
    except Exception:
        return web.json_response(
            {"error": "Invalid JSON."}, status=400, headers=CORS_HEADERS
        )

    if not isinstance(data, dict):
        return web.json_response(
            {"error": "JSON body must be an object."}, status=400,
            headers=CORS_HEADERS
        )

    room_id = str(data.get("room", ""))
    request_copy = request.clone(
        headers={**request.headers, "Authorization": request.headers.get("Authorization", "")}
    )
    room, uid, error = arena_authorize(request_copy, room_id)
    if error:
        return error

    choice = data.get("choice")
    if choice not in ("rock", "paper", "scissors"):
        return web.json_response(
            {"error": "Invalid choice."}, status=400, headers=CORS_HEADERS
        )

    scores = room.setdefault("arena_scores", {})
    scores.setdefault(room["p1"], 0)
    scores.setdefault(room["p2"], 0)

    if max(scores.values(), default=0) >= 2:
        return web.json_response(
            {"error": "The match has finished."}, status=409,
            headers=CORS_HEADERS
        )

    round_number = room.setdefault("arena_round", 1)
    rounds = room.setdefault("arena_rounds", {})
    current = rounds.setdefault(str(round_number), {"choices": {}})

    if uid in current["choices"]:
        return web.json_response(
            {"error": "Your choice is already locked."}, status=409,
            headers=CORS_HEADERS
        )

    current["choices"][uid] = choice

    if len(current["choices"]) == 2:
        choices = current["choices"]
        a, b = choices[room["p1"]], choices[room["p2"]]

        if a == b:
            winner = None
        elif (a, b) in (
            ("rock", "scissors"), ("paper", "rock"), ("scissors", "paper")
        ):
            winner = room["p1"]
        else:
            winner = room["p2"]

        if winner is not None:
            scores[winner] += 1

        room.setdefault("arena_history", []).append({
            "round": round_number,
            "choices": dict(choices),
            "winner": winner,
            "winner_name": room["names"].get(winner) if winner else "Draw",
        })
        room["arena_round"] = round_number + 1

    return web.json_response({
        "ok": True,
        "submitted": True,
        "round": round_number,
        "waiting": len(current["choices"]) < 2,
    }, headers=CORS_HEADERS)


async def health(request):
    return web.json_response({"status": "ok", "service": "XO Arena"})


async def start_webserver(app):
    site_app = web.Application()
    site_app.router.add_get("/health", health)
    site_app.router.add_get("/api/state", arena_state)
    site_app.router.add_post("/api/choice", arena_choice)
    site_app.router.add_route("OPTIONS", "/api/state", arena_options)
    site_app.router.add_route("OPTIONS", "/api/choice", arena_options)
    runner = web.AppRunner(site_app)
    await runner.setup()
    port = int(os.getenv("PORT", "8080"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()
    app.bot_data["web_runner"] = runner
    print(f"WEB SERVER RUNNING ON PORT {port}")


async def stop_webserver(app):
    runner = app.bot_data.get("web_runner")
    if runner:
        await runner.cleanup()


async def open_arcade(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if not q.message:
        return
    await q.message.reply_text(
        "🎮 XO ARCADE\n\n"
        "Choose your game: Dino Run, Tetris or Flappy Bird.\n"
        "Tap the button below to open the arcade!",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton(
                "🚀 OPEN XO ARCADE",
                url="https://ashishk3709-svg.github.io/xo-group-bot/arcade.html"
            )
        ]])
    )


async def telegram_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    error = context.error
    if isinstance(error, BadRequest) and "Message is not modified" in str(error):
        return

    import traceback
    print("Unhandled bot error:")
    traceback.print_exception(type(error), error, error.__traceback__)


def main():
    token = os.getenv("XO_TOKEN")
    if not token:
        raise RuntimeError("XO_TOKEN is missing!")
    app = Application.builder().token(token).post_init(start_webserver).post_shutdown(stop_webserver).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ayoo", play))
    app.add_handler(CommandHandler("end", end_game))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, td_reply))
    app.add_handler(CallbackQueryHandler(open_arcade, pattern="^select:arcade$"))
    app.add_handler(CallbackQueryHandler(evolution_callback, pattern=r"^(select:evolution$|evo:)"))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_error_handler(telegram_error_handler)
    print("XO GROUP BOT IS RUNNING!")
    app.run_polling()

if __name__ == "__main__":
    main()
