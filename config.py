"""Настройки API и получение токена при запуске."""

import os
from getpass import getpass

API = "https://shikimori.one/api/animes"


def get_token():
    return (os.getenv("BOT_TOKEN") or getpass("Токен от BotFather: ")).strip()
