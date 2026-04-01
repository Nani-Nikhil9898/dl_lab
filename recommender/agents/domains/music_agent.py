import logging

import httpx

from .base import BaseDomainAgent

logger = logging.getLogger(__name__)

class MusicAgent(BaseDomainAgent):
    domain_name = "music"
    api_url = "https://itunes.apple.com/search"

    async def fetch(self, query: str, mood: str, limit: int = 8) -> list[dict]:
        params = {
            "term": query,
            "media": "music",
            "limit": min(limit, 8),
            "entity": "song",
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(self.api_url, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()

                results = []
                for item in data.get("results", []):
                    release_date = str(item.get("releaseDate", "") or "")
                    year = release_date[:4] if len(release_date) >= 4 else ""
                    description = (
                        f"{item.get('artistName', '')} "
                        f"• {item.get('primaryGenreName', '')} "
                        f"• {year}"
                    )

                    results.append({
                        "id": str(item.get("trackId") or ""),
                        "title": str(item.get("trackName", "")),
                        "description": str(description),
                        "url": str(item.get("trackViewUrl", "") or ""),
                        "thumbnail": str(item.get("artworkUrl100", "") or ""),
                        "domain": self.domain_name,
                        "metadata": {
                            "artistName": item.get("artistName"),
                            "collectionName": item.get("collectionName"),
                            "trackTimeMillis": item.get("trackTimeMillis"),
                            "primaryGenreName": item.get("primaryGenreName"),
                        },
                    })
                return results
            except Exception as e:
                logger.warning("iTunes music fetch failed: %s", e)
                return []
