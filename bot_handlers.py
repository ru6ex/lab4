from telegram import InlineKeyboardButton as Button
from telegram import InlineKeyboardMarkup as Board

from anime_api import card, search

HELP = (
    "АнимеПоиск · Пришли название, например Наруто или Death Note.\n"
    "/search название — поиск аниме\n/setlimit 1–10 — число результатов\n"
    "/settings — минимальный рейтинг\n/favorites — избранное\n"
    "/help — подсказка"
)


async def handle(update, context):
    uid = update.effective_user.id
    db = context.bot_data["db"]
    reply = update.effective_message.reply_text
    click = update.callback_query
    if click:
        await click.answer()
        action, value = click.data.split(":")
        mid = int(value)
        if action == "score":
            db.save_score(uid, mid)
            await reply(f"Минимальный рейтинг: {mid or 'любой'}")
            return
        if action == "del":
            db.remove(uid, mid)
            await reply("Удалено из избранного. /favorites")
            return
        if action == "add":
            # Название уже есть в первой строке отправленной карточки.
            db.save(uid, mid, click.message.text.splitlines()[0])
            await reply("В избранном ★ /favorites")
            return
        if action == "page":
            await favorites(reply, db.favorites(uid), mid)
            return
        rows, failed = await search(mid=mid)
    else:
        text = (update.message.text or "").strip()
        parts = text.split(maxsplit=1)
        cmd = parts[0].split("@")[0].lower() if parts else ""
        if cmd == "/setlimit":
            if len(parts) != 2 or parts[1] not in {str(n) for n in range(1, 11)}:
                await reply("Использование: /setlimit 1–10")
                return
            db.save_limit(uid, int(parts[1]))
            await reply(f"Количество результатов: {parts[1]}")
            return
        if cmd == "/favorites":
            await favorites(reply, db.favorites(uid), 0)
            return
        if cmd == "/settings":
            buttons = [
                Button(str(n or "Любой"), callback_data=f"score:{n}")
                for n in (0, 7, 8, 9)
            ]
            await reply(
                f"Количество результатов: {db.limit(uid)}\nМинимальный рейтинг: {db.score(uid) or 'любой'}",
                reply_markup=Board([buttons]),
            )
            return
        if cmd.startswith("/") and cmd != "/search":
            await reply(HELP)
            return
        if cmd == "/search":
            text = parts[1] if len(parts) == 2 else ""
        if not 2 <= len(text) <= 100:
            await reply("Введи название от 2 до 100 символов. Например, Naruto.")
            return
        rows, failed = await search(text, db.score(uid), limit=db.limit(uid))

    if failed:
        await reply("Не удалось получить данные Shikimori. Попробуй позже.")
        return
    if not rows:
        await reply("Ничего не найдено. Проверь название или рейтинг в /settings.")
        return
    if len(rows) > 1:
        buttons = [
            [
                Button(
                    f"{r['title'][:45]} · ★ {r['score'] or '—'}",
                    callback_data=f"open:{r['id']}",
                )
            ]
            for r in rows
        ]
        await reply("Выбери аниме", reply_markup=Board(buttons))
        return
    row = rows[0]
    mid = row["id"]
    saved = mid in db.favorites(uid)
    button = Button(
        "Убрать" if saved else "★ В избранное",
        callback_data=f"{'del' if saved else 'add'}:{mid}",
    )
    link = Button("MyAnimeList", url=f"https://myanimelist.net/anime/{mid}")
    await reply(card(row), reply_markup=Board([[button, link]]))


async def favorites(reply, items, page):
    if not items:
        await reply("Здесь пока пусто. Открой карточку и нажми «★ В избранное».")
        return
    page = min(page, (len(items) - 1) // 8)
    buttons = [
        [
            Button(name[:50], callback_data=f"open:{mid}"),
            Button("Убрать", callback_data=f"del:{mid}"),
        ]
        for mid, name in list(items.items())[page * 8 : page * 8 + 8]
    ]
    nav = [
        Button(label, callback_data=f"page:{n}")
        for label, n in (("←", page - 1), ("→", page + 1))
        if 0 <= n * 8 < len(items)
    ]
    if nav:
        buttons.append(nav)
    await reply(f"Избранное · {len(items)}", reply_markup=Board(buttons))


async def on_error(update, context):
    print("Ошибка обработки:", type(context.error).__name__)
    if update and update.effective_message:
        await update.effective_message.reply_text("Ошибка. Попробуй ещё раз позже.")
