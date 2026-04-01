import logging

from langgraph.graph import Send

from agents.state import GraphState

logger = logging.getLogger(__name__)

VALID_DOMAINS = ["youtube", "movies", "podcasts", "music", "news"]

def domain_router_node(state: GraphState) -> GraphState:
    domains = state.get("intent", {}).get("domains_needed", [])
    normalized = [str(d).lower() for d in domains if str(d).lower() in VALID_DOMAINS]
    if not normalized:
        normalized = VALID_DOMAINS[:]
    state["intent"]["domains_needed"] = normalized
    return state

def route_to_domains(state: GraphState) -> list[Send]:
    domains = state.get("intent", {}).get("domains_needed", [])
    sends: list[Send] = []
    for domain in domains:
        if domain in VALID_DOMAINS:
            sends.append(Send(domain, state))
    if not sends:
        for domain in VALID_DOMAINS:
            sends.append(Send(domain, state))
    return sends
