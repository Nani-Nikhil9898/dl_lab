import logging

from agents.state import GraphState
from memory import chroma_store, profile_store

logger = logging.getLogger(__name__)

async def memory_writer_node(state: GraphState) -> GraphState:
    user_id = state["user_id"]
    session_id = state["session_id"]
    recommendations = state.get("final_recommendations", [])

    if not recommendations:
        logger.info(f"No recommendations to write to memory for user {user_id}.")
        return state

    topics = state.get("intent", {}).get("topics", [])
    liked_domains = sorted({str(rec.get("domain", "")) for rec in recommendations if rec.get("domain")})
    top_titles = [str(rec.get("title", "")) for rec in recommendations[:3] if rec.get("title")]

    preference_text = (
        f"topics={', '.join(topics) if topics else 'general'}; "
        f"domains={', '.join(liked_domains) if liked_domains else 'none'}; "
        f"highlights={', '.join(top_titles) if top_titles else 'none'}"
    )

    try:
        await chroma_store.update_user_embedding(user_id, preference_text)
        await profile_store.upsert_interaction(user_id, session_id, recommendations)
    except Exception as e:
        logger.warning("memory_writer_node failed for %s: %s", user_id, e)

    return state
