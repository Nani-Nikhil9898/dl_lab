import logging

import httpx

from .base import BaseDomainAgent

logger = logging.getLogger(__name__)

class PodcastsAgent(BaseDomainAgent):
    domain_name = "podcasts"
    api_url = "https://itunes.apple.com/search"

    async def fetch(self, query: str, mood: str, limit: int = 8) -> list[dict]:
        params = {
            "term": query,
            "media": "podcast",
            "limit": min(limit, 8),
            "entity": "podcast",
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.api_url, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()

                results = []
                for item in data.get("results", []):
                    description = item.get("description") or item.get("primaryGenreName") or ""
                    results.append({
                        "id": str(item.get("collectionId") or ""),
                        "title": str(item.get("collectionName", "")),
                        "description": str(description),
                        "url": str(item.get("collectionViewUrl", "") or ""),
                        "thumbnail": str(item.get("artworkUrl100", "") or ""),
                        "domain": self.domain_name,
                        "metadata": {
                            "collectionName": item.get("collectionName"),
                            "artistName": item.get("artistName"),
                        },
                    })
                return results
            except Exception as e:
                logger.warning("iTunes podcasts fetch failed: %s", e)
                return []
