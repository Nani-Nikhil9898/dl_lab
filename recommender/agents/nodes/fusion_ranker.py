import json
import logging

from agents.state import GraphState
from core.gemini_client import call_gemini_json

logger = logging.getLogger(__name__)

async def fusion_ranker_node(state: GraphState) -> GraphState:
    all_candidates: list[dict] = []
    domain_results = state.get("domain_results", {})
    for domain, items in domain_results.items():
        if items:
            all_candidates.extend(items)

    if not all_candidates:
        state["final_recommendations"] = []
        state["set_narrative"] = "No matching items were found right now. Try adjusting your query."
        return state

    try:
        candidates_json = json.dumps(all_candidates, indent=2)
    except TypeError:
        candidates_json = json.dumps(all_candidates, indent=2, default=str)

    intent = state.get("intent", {})
    prompt = f"""
You are an expert cross-domain content recommendation engine.

User profile: {state.get('user_profile_summary', 'Not available.')}
User's request: "{state.get('user_message', 'Not available.')}"
Detected intent: topics={intent.get('topics')}, mood={intent.get('mood')}, time={intent.get('time_available')}

Below are candidate items fetched from multiple platforms:
{candidates_json}

Your job:
1. Select the BEST 8 items that together form a diverse, coherent recommendation set.
2. Prioritize items that connect across domains (same theme/artist/topic across video + podcast + news = great set).
3. Penalize items with empty thumbnails or no description.
4. Rank by relevance to the user's mood and topics.

Return ONLY this JSON (no markdown, no explanation outside JSON):
{{
  "recommendations": [
    {{
      "id": "original item id",
      "domain": "domain name",
      "title": "title",
      "description": "description",
      "url": "url",
      "thumbnail": "thumbnail url",
      "reason": "one sentence: why this is recommended for this user right now",
      "score": 0.95,
      "metadata": {{}}
    }}
  ],
  "set_narrative": "2-3 sentence explanation of how these recommendations work together as a cohesive set"
}}
"""

    schema_hint = """
{
  "recommendations": [{
    "id": "string",
    "domain": "string",
    "title": "string",
    "description": "string",
    "url": "string",
    "thumbnail": "string",
    "reason": "string",
    "score": 0.0,
    "metadata": {}
  }],
  "set_narrative": "string"
}
"""
    try:
        ranked_result = await call_gemini_json(prompt, schema_hint)
        if "error" in ranked_result:
            recommendations = all_candidates[:8]
            for item in recommendations:
                item["reason"] = "Matches your request across domains."
                item["score"] = 0.7
            state["final_recommendations"] = recommendations
            state["set_narrative"] = "These picks are grouped to match your request while balancing domains."
        else:
            recommendations = ranked_result.get("recommendations", [])
            normalized: list[dict] = []
            for rec in recommendations[:8]:
                normalized.append(
                    {
                        "id": str(rec.get("id", "")),
                        "domain": str(rec.get("domain", "")),
                        "title": str(rec.get("title", "")),
                        "description": str(rec.get("description", "")),
                        "url": str(rec.get("url", "")),
                        "thumbnail": str(rec.get("thumbnail", "") or ""),
                        "reason": str(rec.get("reason", "Recommended for your current context.")),
                        "score": float(rec.get("score", 0.8)),
                        "metadata": rec.get("metadata", {}) if isinstance(rec.get("metadata", {}), dict) else {},
                    }
                )
            state["final_recommendations"] = normalized
            state["set_narrative"] = ranked_result.get("set_narrative", "Here are some recommendations I think you'll like.")
    except Exception as e:
        logger.warning("fusion_ranker_node failed: %s", e)
        fallback = all_candidates[:8]
        for item in fallback:
            item["reason"] = "Recommended based on available sources."
            item["score"] = 0.65
        state["final_recommendations"] = fallback
        state["set_narrative"] = "These are good matches from currently available results."

    return state
