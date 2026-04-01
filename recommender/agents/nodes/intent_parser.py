import logging

from agents.state import GraphState
from core.gemini_client import call_gemini_json

logger = logging.getLogger(__name__)

async def intent_parser_node(state: GraphState) -> GraphState:
    message = state["user_message"]

    prompt = f"""
Analyze this user message and extract intent for a cross-domain recommendation engine.

User message: "{message}"

Return ONLY a JSON object with these exact fields:
{{
  "topics": ["list of topics/genres/themes the user is interested in"],
  "mood": "one of: energetic, relaxed, focused, entertained, informed, inspired",
  "domains_needed": ["list of relevant domains from: youtube, movies, music, podcasts, news"],
  "time_available": "short (under 15min) | medium (15-60min) | long (over 60min) | any",
  "query_for_search": "a clean 2-5 word search query capturing the core interest",
  "language_preference": "english or the language detected in the message"
}}

If domains_needed is not clear, include all domains (youtube, movies, music, podcasts, news).
If time_available is not mentioned, use "any".
"""

    schema_hint = """
{
  "topics": ["string"],
  "mood": "string",
  "domains_needed": ["string"],
  "time_available": "string",
  "query_for_search": "string",
  "language_preference": "string"
}
"""

    try:
        intent_json = await call_gemini_json(prompt, schema_hint)

        if "error" in intent_json:
            state["intent"] = {
                "topics": ["general"],
                "mood": "entertained",
                "domains_needed": ["youtube", "movies", "music", "podcasts", "news"],
                "time_available": "any",
                "query_for_search": "general recommendations",
                "language_preference": "english",
            }
        else:
            if not intent_json.get("domains_needed"):
                intent_json["domains_needed"] = ["youtube", "movies", "music", "podcasts", "news"]
            if not intent_json.get("query_for_search"):
                intent_json["query_for_search"] = "general recommendations"
            if not intent_json.get("time_available"):
                intent_json["time_available"] = "any"
            state["intent"] = intent_json
    except Exception as e:
        logger.warning("intent_parser_node failed: %s", e)
        state["intent"] = {
            "topics": ["general"],
            "mood": "entertained",
            "domains_needed": ["youtube", "movies", "music", "podcasts", "news"],
            "time_available": "any",
            "query_for_search": "general recommendations",
            "language_preference": "english",
        }

    return state
