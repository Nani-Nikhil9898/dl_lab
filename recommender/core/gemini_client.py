import json
import logging
import re

import google.generativeai as genai
from langchain_google_genai import ChatGoogleGenerativeAI

from core.config import settings

logger = logging.getLogger(__name__)

genai.configure(api_key=settings.GEMINI_API_KEY)

gemini_llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-flash",
    temperature=0.3,
    convert_system_message_to_human=True,
    google_api_key=settings.GEMINI_API_KEY,
)

gemini_raw_client = genai
gemini_raw_model = genai.GenerativeModel("gemini-1.5-flash")


async def call_gemini_json(prompt: str, schema_hint: str) -> dict:
    full_prompt = (
        f"{prompt}\n\n"
        "Return ONLY valid JSON. No markdown, no prose, no explanation.\n"
        f"JSON schema hint:\n{schema_hint}"
    )
    try:
        response = await gemini_raw_model.generate_content_async(full_prompt)
        text = (getattr(response, "text", "") or "").strip()
        if not text:
            raise ValueError("Empty Gemini response")

        if text.startswith("```"):
            text = re.sub(r"^```[a-z]*\n?", "", text)
            text = re.sub(r"\n?```$", "", text)

        return json.loads(text)
    except Exception as exc:
        logger.warning("Gemini JSON call failed: %s", exc)
        return {"error": str(exc)}
