import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from atlas_game import (
    join_game, start_game, submit_place, choose_place,
    lose_life, current_player, TURN_SECONDS, WARNING_SECONDS
)


async def atlas_schedule_turn(context, chat_id, games):
    g = games.get(chat_id)
    if not g or g.get("type") != "atlas" or g.get("atlas_over"):
        return

    token = g.get("atlas_turn_token", 0) + 1
    g["atlas_turn_token"] = token
    game_id = g["id"]
    player_id = current_player(g)
    g["atlas_turn_player"] = player_id

    letter = g.get("atlas_letter")
    prompt = (
        f"🌍 ATLAS TURN\n{g['atlas_names'][player_id]}\n"
        f"Starting letter: {letter.upper()}\n⏱️ 35 seconds"
        if letter else
        f"🌍 ATLAS TURN\n{g['atlas_names'][player_id]}\n"
        "Name any eligible place.\n⏱️ 35 seconds"
    )
    await context.bot.send_message(chat_id, prompt)

    async def timeout():
        await asyncio.sleep(TURN_SECONDS - WARNING_SECONDS)
        current = games.get(chat_id)
        if (not current or current.get('id') != game_id
                or current.get('atlas_turn_token') != token
                or current.get('atlas_over')):
            return
        await context.bot.send_message(chat_id, '⏳ 15 seconds remaining!')
        await asyncio.sleep(WARNING_SECONDS)
        current = games.get(chat_id)
        if (
            not current or current.get("id") != game_id
            or current.get("atlas_turn_token") != token
            or current.get("atlas_over")
        ):
            return

        result = lose_life(current, player_id, "timeout")
        if result["status"] == "game_over":
            winner = result.get("winner")
            await context.bot.send_message(
                chat_id,
                "🏆 ATLAS WORLD OVER!\n" +
                (f"Winner: {current['atlas_names'].get(winner, 'Player')}"
                 if winner else "No winner.")
            )
            return

        await context.bot.send_message(
            chat_id,
            f"⏰ Time's up! {current['atlas_names'].get(player_id, 'Player')} "
            f"lost a life. Lives left: {max(0, result.get('lives', 0))}."
        )
        await atlas_schedule_turn(context, chat_id, games)

    asyncio.create_task(timeout())


async def atlas_callback(q, games, context):
    chat_id = q.message.chat_id
    g = games.get(chat_id)
    parts = q.data.split(":")

    if (
        not g or g.get("type") != "atlas"
        or g.get("id") != parts[-1]
        or q.message.message_id != g.get("atlas_panel_id")
        and parts[1] in ("join", "start")
    ):
        await q.answer("This Atlas game is no longer active.", show_alert=True)
        return

    uid = q.from_user.id
    action = parts[1]

    if action == "join":
        ok, result = join_game(g, uid, q.from_user.first_name)
        await q.answer(result, show_alert=not ok)
        if ok:
            await q.message.reply_text(
                f"🌍 {result}\nPlayers: {len(g['atlas_players'])}/10"
            )
        return

    if action == "start":
        ok, result = start_game(g, uid)
        if not ok:
            await q.answer(result, show_alert=True)
            return
        await q.answer("Atlas started!")
        await atlas_schedule_turn(context, chat_id, games)
        return

    if action == "pick":
        if len(parts) != 4 or q.message.message_id != g.get("atlas_pending_panel_id"):
            await q.answer("This choice panel is outdated.", show_alert=True)
            return
        try:
            index = int(parts[2])
        except ValueError:
            await q.answer("Invalid choice.", show_alert=True)
            return

        result = choose_place(g, uid, index)
        if result["status"] != "accepted":
            await q.answer("That choice is unavailable.", show_alert=True)
            return

        g["atlas_turn_token"] = g.get("atlas_turn_token", 0) + 1
        await q.answer("Place accepted!")
        await q.message.reply_text(
            f"✅ {result['name']} accepted!\n"
            f"Next letter: {result['next_letter'].upper()}\n"
            f"Next: {g['atlas_names'].get(result['next_player'], 'Player')}"
        )
        await atlas_schedule_turn(context, chat_id, games)
        return

    await q.answer("Unknown Atlas action.", show_alert=True)


async def atlas_message(update, context, games):
    message = update.effective_message
    chat = update.effective_chat
    user = update.effective_user

    if not message or not chat or not user or not message.text:
        return False

    g = games.get(chat.id)
    if (
        not g or g.get("type") != "atlas"
        or not g.get("atlas_started") or g.get("atlas_over")
    ):
        return False

    if user.id != current_player(g):
        return False

    result = submit_place(g, user.id, message.text.strip())

    if result["status"] == "pending_choice":
        await message.reply_text("Choose one of the matching places first.")
        return True

    if result["status"] == "ambiguous":
        rows = []
        for i, place in enumerate(result["matches"]):
            label = (
                f"{place['name']} — "
                f"{place.get('country_name') or place.get('country_code') or 'Location'}"
            )
            rows.append([
                InlineKeyboardButton(
                    label[:60],
                    callback_data=f"atlas:pick:{i}:{g['id']}"
                )
            ])
        panel = await message.reply_text(
            "Several places match. Choose the correct one:",
            reply_markup=InlineKeyboardMarkup(rows)
        )
        g["atlas_pending_panel_id"] = panel.message_id
        return True

    if result["status"] == "accepted":
        g["atlas_turn_token"] = g.get("atlas_turn_token", 0) + 1
        await message.reply_text(
            f"✅ {result['name']} accepted!\n"
            f"Next letter: {result['next_letter'].upper()}\n"
            f"Next: {g['atlas_names'].get(result['next_player'], 'Player')}"
        )
        await atlas_schedule_turn(context, chat.id, games)
        return True

    penalty = lose_life(g, user.id, "invalid")
    if penalty["status"] == "game_over":
        winner = penalty.get("winner")
        await message.reply_text(
            "🏆 ATLAS WORLD OVER!\n" +
            (f"Winner: {g['atlas_names'].get(winner, 'Player')}"
             if winner else "No winner.")
        )
        return True

    g["atlas_turn_token"] = g.get("atlas_turn_token", 0) + 1
    await message.reply_text(
        f"❌ Invalid place. You lost a life. "
        f"Lives remaining: {penalty.get('lives', 0)}."
    )
    await atlas_schedule_turn(context, chat.id, games)
    return True
