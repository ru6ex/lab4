"""Поиск аниме через Shikimori API."""

import httpx

from config import API


def normalize(item):
    mid = int(item["id"])
    return {
        "id": mid,
        "title": item.get("russian") or item["name"],
        "score": float(item.get("score") or 0),
        "kind": (item.get("kind") or "—").upper(),
        "episodes": item.get("episodes") or "—",
        "genre": ", ".join(g["russian"] for g in item.get("genres", [])) or "—",
        "source": "Shikimori",
    }


async def search(query="", minimum=0, mid=None, limit=5):
    # При открытии сохранённой карточки фильтр поиска не применяется.
    path = f"/{mid}" if mid else ""
    params = {} if mid else {"search": query, "limit": 20, "censored": "true"}
    try:
        async with httpx.AsyncClient(
            timeout=6,
            follow_redirects=True,
            headers={"User-Agent": "AnimeSearchLab4/1.0"},
        ) as client:
            response = await client.get(API + path, params=params)
            response.raise_for_status()
            data = response.json()
            rows = [normalize(x) for x in ([data] if mid else data)]
            results = [x for x in rows if x["score"] >= minimum][:limit]
            # В списке результатов нет жанров. Для одной карточки запрашиваем подробности.
            if not mid and len(results) == 1:
                detail = await client.get(f"{API}/{results[0]['id']}")
                if detail.is_success:
                    results = [normalize(detail.json())]
            return results, False
    except (
        httpx.HTTPError,
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
    ):
        return [], True


def card(row):
    score = row["score"] or "нет оценок"
    return (
        f"{row['title']}\n★ {score}   ·   {row['kind']}   ·   Серий: {row['episodes']}\n"
        f"Жанры: {row['genre']}\nИсточник: {row['source']}"
    )
