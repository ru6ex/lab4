"""Локальное хранилище. Все запросы ограничены владельцем записи."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("anime.sqlite")


class Library:
    def __init__(self, path=DB_PATH):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS limits (uid INTEGER PRIMARY KEY, amount INTEGER);
            CREATE TABLE IF NOT EXISTS settings (
                uid INTEGER PRIMARY KEY, score INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS favorites (
                uid INTEGER, mid INTEGER, title TEXT NOT NULL,
                PRIMARY KEY(uid, mid)
            );
        """)

    def score(self, uid):
        row = self.db.execute(
            "SELECT score FROM settings WHERE uid=?", (uid,)
        ).fetchone()
        return row[0] if row else 0

    def save_score(self, uid, score):
        if score not in (0, 7, 8, 9):
            raise ValueError("Недопустимый рейтинг")
        with self.db:
            self.db.execute(
                "INSERT OR REPLACE INTO settings VALUES (?, ?)", (uid, score)
            )

    def save(self, uid, mid, title):
        with self.db:
            self.db.execute(
                "INSERT OR IGNORE INTO favorites VALUES (?, ?, ?)",
                (uid, mid, title),
            )

    def remove(self, uid, mid):
        with self.db:
            self.db.execute("DELETE FROM favorites WHERE uid=? AND mid=?", (uid, mid))

    def favorites(self, uid):
        rows = self.db.execute(
            "SELECT mid, title FROM favorites WHERE uid=? ORDER BY rowid DESC",
            (uid,),
        )
        return dict(rows)

    def limit(self, uid):
        row = self.db.execute(
            "SELECT amount FROM limits WHERE uid=?", (uid,)
        ).fetchone()
        return row[0] if row else 3

    def save_limit(self, uid, n):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO limits VALUES (?,?)", (uid, n))
