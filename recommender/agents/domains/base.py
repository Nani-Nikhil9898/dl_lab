from abc import ABC, abstractmethod

from agents.state import GraphState


class BaseDomainAgent(ABC):
    domain_name: str

    @abstractmethod
    async def fetch(self, query: str, mood: str, limit: int = 5) -> list[dict]:
        """Return list of items with keys: id, title, description, url, thumbnail, domain, metadata"""
        pass

    async def run(self, state: GraphState) -> GraphState:
        query = state.get("intent", {}).get("query_for_search", "")
        mood = state.get("intent", {}).get("mood", "entertained")
        results = await self.fetch(query=query, mood=mood)
        if "domain_results" not in state or state["domain_results"] is None:
            state["domain_results"] = {}
        state["domain_results"][self.domain_name] = results
        return state
