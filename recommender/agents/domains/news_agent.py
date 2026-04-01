import httpx
import logging

from core.config import settings

from .base import BaseDomainAgent

logger = logging.getLogger(__name__)

class NewsAgent(BaseDomainAgent):
    domain_name = "news"

    async def fetch(self, query: str, mood: str, limit: int = 8) -> list[dict]:
        key = settings.GNEWS_API_KEY.strip()
        if not key:
            return [
                {
                    "id": "gnews-placeholder-1",
                    "title": "AI and startups dominate headlines",
                    "description": "Add GNEWS_API_KEY to .env for live news.",
                    "url": "#",
                    "thumbnail": "",
                    "domain": self.domain_name,
                    "metadata": {"source": "offline", "publishedAt": ""},
                },
                {
                    "id": "gnews-placeholder-2",
                    "title": "Space exploration updates",
                    "description": "Add GNEWS_API_KEY to .env for live news.",
                    "url": "#",
                    "thumbnail": "",
                    "domain": self.domain_name,
                    "metadata": {"source": "offline", "publishedAt": ""},
                },
                {
                    "id": "gnews-placeholder-3",
                    "title": "Global market and tech brief",
                    "description": "Add GNEWS_API_KEY to .env for live news.",
                    "url": "#",
                    "thumbnail": "",
                    "domain": self.domain_name,
                    "metadata": {"source": "offline", "publishedAt": ""},
                },
            ]

        search_url = "https://gnews.io/api/v4/search"
        top_headlines_url = "https://gnews.io/api/v4/top-headlines"

        params = {
            "token": key,
            "lang": "en",
            "max": min(limit, 8),
        }

        articles: list[dict] = []
        async with httpx.AsyncClient() as client:
            try:
                search_params = params.copy()
                search_params["q"] = query
                response = await client.get(search_url, params=search_params, timeout=15)
                if response.status_code == 200:
                    articles.extend(response.json().get("articles", []))

                if not articles:
                    top_params = params.copy()
                    top_params["topic"] = "general"
                    fallback_resp = await client.get(top_headlines_url, params=top_params, timeout=15)
                    if fallback_resp.status_code == 200:
                        articles.extend(fallback_resp.json().get("articles", []))
            except Exception as e:
                logger.warning("GNews fetch failed: %s", e)
                return []

        results = []
        for item in articles:
            results.append({
                "id": str(item.get("url", "")),
                "title": str(item.get("title", "")),
                "description": str(item.get("description", "")),
                "url": str(item.get("url", "")),
                "thumbnail": str(item.get("image", "") or ""),
                "domain": self.domain_name,
                "metadata": {
                    "source": item.get("source", {}).get("name", ""),
                    "publishedAt": item.get("publishedAt", ""),
                },
            })
        return results
