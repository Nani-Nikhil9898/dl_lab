import logging

from agents.state import GraphState
from memory import chroma_store, profile_store

logger = logging.getLogger(__name__)

async def profile_retriever_node(state: GraphState) -> GraphState:
    user_id = state["user_id"]

    try:
        profile_data = await profile_store.get_profile(user_id)
        past_preferences_summary = await chroma_store.get_user_context(user_id)
        recent_interactions = await profile_store.get_recent_interactions(user_id, limit=10)

        if not profile_data and not past_preferences_summary and not recent_interactions:
            state["user_profile_summary"] = "new user - no preferences yet"
            return state

        prefs = (profile_data or {}).get("preferences_json", {}) if profile_data else {}
        liked_items = prefs.get("liked", []) if isinstance(prefs.get("liked", []), list) else []
        disliked_items = prefs.get("disliked", []) if isinstance(prefs.get("disliked", []), list) else []
        domain_counts = prefs.get("domain_counts", {}) if isinstance(prefs.get("domain_counts", {}), dict) else {}

        top_domains = sorted(domain_counts.items(), key=lambda x: x[1], reverse=True)
        top_domains_str = ", ".join([d for d, _ in top_domains[:3]]) if top_domains else "unknown"

        recent_titles: list[str] = []
        for interaction in recent_interactions:
            for rec in interaction.get("recommendations_json", [])[:2]:
                title = str(rec.get("title", "")).strip()
                if title:
                    recent_titles.append(title)
            if len(recent_titles) >= 5:
                break

        past_liked_genres = past_preferences_summary if past_preferences_summary else "general"
        summary = (
            f"User preferences: {past_liked_genres}. "
            f"Domains they engage with most: {top_domains_str}. "
            f"Recently liked: {', '.join(liked_items[-5:] or recent_titles[:5]) or 'none'}. "
            f"Avoid: {', '.join(disliked_items[-5:]) or 'none'}."
        )
        state["user_profile_summary"] = summary

    except Exception as e:
        logger.warning("profile_retriever_node failed for %s: %s", user_id, e)
        state["user_profile_summary"] = "new user - no preferences yet"

    return state
