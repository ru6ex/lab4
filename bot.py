"""Telegram-бот «АнимеПоиск». Запуск: python bot.py."""

import sqlite3

from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot_handlers import handle, on_error
from config import get_token
from user_data import Library


async def ready(app):
    print(
        f"Бот запущен! Открой https://t.me/{app.bot.username} и нажми START. Не закрывай окно."
    )
    await app.bot.set_my_commands(
        [
            ("start", "Начать"),
            ("help", "Справка"),
            ("settings", "Настройки"),
            ("setlimit", "Число результатов"),
            ("favorites", "Избранное"),
            ("search", "Поиск аниме"),
        ]
    )


def main():
    token = get_token()
    if not token:
        raise SystemExit("Токен не указан.")
    app = Application.builder().token(token).post_init(ready).build()
    app.bot_data["db"] = Library()
    app.add_handler(
        CommandHandler(
            ["start", "help", "search", "settings", "setlimit", "favorites"], handle
        )
    )
    app.add_handler(
        CallbackQueryHandler(handle, pattern=r"^(open|add|del|page|score):[0-9]+$")
    )
    app.add_handler(MessageHandler(filters.ALL, handle))
    app.add_error_handler(on_error)
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    try:
        main()
    except (TelegramError, sqlite3.Error, OSError, ValueError) as error:
        print(
            "Ошибка запуска:",
            type(error).__name__,
            "Проверь токен и соединение с Telegram.",
        )

