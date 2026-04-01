import logging

import httpx

from core.config import settings

from .base import BaseDomainAgent

logger = logging.getLogger(__name__)


class MoviesAgent(BaseDomainAgent):
    domain_name = "movies"
    base_url = "https://api.themoviedb.org/3"

    async def fetch(self, query: str, mood: str, limit: int = 8) -> list[dict]:
        if not settings.TMDB_API_KEY.strip():
            logger.warning("TMDB_API_KEY is not set. Skipping movie search.")
            return []

        search_url = f"{self.base_url}/search/movie"
        popular_url = f"{self.base_url}/movie/popular"
        params = {
            "api_key": settings.TMDB_API_KEY,
            "include_adult": "false",
            "language": "en-US",
        }

        items: list[dict] = []
        async with httpx.AsyncClient() as client:
            try:
                search_params = dict(params)
                search_params["query"] = query
                search_resp = await client.get(search_url, params=search_params, timeout=15)
                search_resp.raise_for_status()
                items.extend(search_resp.json().get("results", []))

                if len(items) < 3:
                    pop_resp = await client.get(popular_url, params=params, timeout=15)
                    pop_resp.raise_for_status()
                    items.extend(pop_resp.json().get("results", []))
            except Exception as exc:
                logger.warning("TMDB fetch failed: %s", exc)
                return []

        sort_key = "popularity" if mood == "energetic" else "vote_average"
        sorted_items = sorted(items, key=lambda x: x.get(sort_key, 0) or 0, reverse=True)

        payload: list[dict] = []
        for item in sorted_items[: min(limit, 8)]:
            movie_id = item.get("id")
            poster_path = item.get("poster_path")
            thumbnail = f"https://image.tmdb.org/t/p/w300{poster_path}" if poster_path else ""
            payload.append(
                {
                    "id": str(movie_id or ""),
                    "title": str(item.get("title", "")),
                    "description": str(item.get("overview", "")),
                    "url": f"https://www.themoviedb.org/movie/{movie_id}" if movie_id else "",
                    "thumbnail": str(thumbnail or ""),
                    "domain": self.domain_name,
                    "metadata": {
                        "vote_average": item.get("vote_average"),
                        "release_date": item.get("release_date"),
                    },
                }
            )
        return payload
