import httpx
import logging

from core.config import settings

from .base import BaseDomainAgent

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class YouTubeAgent(BaseDomainAgent):
    domain_name = "youtube"

    async def fetch(self, query: str, mood: str, limit: int = 8) -> list[dict]:
        if not settings.YOUTUBE_API_KEY.strip():
            logger.warning("YOUTUBE_API_KEY is not set. Skipping YouTube search.")
            return []

        api_url = "https://www.googleapis.com/youtube/v3/search"

        order = "relevance"
        if mood == "energetic":
            order = "viewCount"
        elif mood == "relaxed":
            order = "relevance"

        params = {
            "part": "snippet",
            "q": query,
            "type": "video",
            "maxResults": min(limit, 8),
            "key": settings.YOUTUBE_API_KEY,
            "relevanceLanguage": "en",
            "videoDuration": "any",
            "order": order,
        }

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(api_url, params=params, timeout=15)
                response.raise_for_status()
                data = response.json()

                results = []
                for item in data.get("items", []):
                    snippet = item.get("snippet", {})
                    video_id = item.get("id", {}).get("videoId")
                    if not video_id:
                        continue

                    results.append({
                        "id": str(video_id),
                        "title": str(snippet.get("title", "")),
                        "description": str(snippet.get("description", "")),
                        "url": f"https://youtube.com/watch?v={video_id}",
                        "thumbnail": str(snippet.get("thumbnails", {}).get("medium", {}).get("url", "") or ""),
                        "domain": self.domain_name,
                        "metadata": {
                            "channelTitle": str(snippet.get("channelTitle", "")),
                            "publishedAt": str(snippet.get("publishedAt", "")),
                        },
                    })
                return results
            except httpx.HTTPStatusError as e:
                logger.error(f"YouTube API request failed with status {e.response.status_code}: {e.response.text}")
                return []
            except Exception as e:
                logger.error(f"An unexpected error occurred during YouTube fetch: {e}")
                return []
