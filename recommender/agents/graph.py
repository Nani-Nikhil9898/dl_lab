import logging

from langgraph.graph import END, START, Send, StateGraph

from agents.domains.movies_agent import MoviesAgent
from agents.domains.music_agent import MusicAgent
from agents.domains.news_agent import NewsAgent
from agents.domains.podcasts_agent import PodcastsAgent
from agents.domains.youtube_agent import YouTubeAgent
from agents.nodes.domain_router import domain_router_node, route_to_domains
from agents.nodes.fusion_ranker import fusion_ranker_node
from agents.nodes.intent_parser import intent_parser_node
from agents.nodes.memory_writer import memory_writer_node
from agents.nodes.profile_retriever import profile_retriever_node
from agents.state import GraphState

logger = logging.getLogger(__name__)

# Define node names
INTENT_PARSER = "intent_parser"
PROFILE_RETRIEVER = "profile_retriever"
DOMAIN_ROUTER = "domain_router"
YOUTUBE = "youtube"
MOVIES = "movies"
PODCASTS = "podcasts"
MUSIC = "music"
NEWS = "news"
FUSION_RANKER = "fusion_ranker"
MEMORY_WRITER = "memory_writer"

youtube = youtube_agent.YouTubeAgent()
youtube_agent = YouTubeAgent()
movies_agent = MoviesAgent()
podcasts_agent = PodcastsAgent()
music_agent = MusicAgent()
news_agent = NewsAgent()


async def youtube_node(state: GraphState) -> GraphState:
    return await youtube_agent.run(state)


async def movies_node(state: GraphState) -> GraphState:
    return await movies_agent.run(state)


async def podcasts_node(state: GraphState) -> GraphState:
    return await podcasts_agent.run(state)


async def music_node(state: GraphState) -> GraphState:
    return await music_agent.run(state)


async def news_node(state: GraphState) -> GraphState:
    return await news_agent.run(state)

# Build the graph
workflow = StateGraph(GraphState)

# Add nodes
workflow.add_node(INTENT_PARSER, intent_parser_node)
workflow.add_node(PROFILE_RETRIEVER, profile_retriever_node)
workflow.add_node(DOMAIN_ROUTER, domain_router_node)

# Domain agent nodes
workflow.add_node(YOUTUBE, youtube_node)
workflow.add_node(MOVIES, movies_node)
workflow.add_node(PODCASTS, podcasts_node)
workflow.add_node(MUSIC, music_node)
workflow.add_node(NEWS, news_node)

workflow.add_node(FUSION_RANKER, fusion_ranker_node)
workflow.add_node(MEMORY_WRITER, memory_writer_node)

# Define the flow
workflow.add_edge(START, INTENT_PARSER)
workflow.add_edge(INTENT_PARSER, PROFILE_RETRIEVER)
workflow.add_edge(PROFILE_RETRIEVER, DOMAIN_ROUTER)

# Conditional routing to domain agents (fan-out)
workflow.add_conditional_edges(DOMAIN_ROUTER, route_to_domains)

# Edges from domain agents to the fusion ranker (fan-in)
workflow.add_edge(YOUTUBE, FUSION_RANKER)
workflow.add_edge(MOVIES, FUSION_RANKER)
workflow.add_edge(PODCASTS, FUSION_RANKER)
workflow.add_edge(MUSIC, FUSION_RANKER)
workflow.add_edge(NEWS, FUSION_RANKER)

# Final sequence
workflow.add_edge(FUSION_RANKER, MEMORY_WRITER)
workflow.add_edge(MEMORY_WRITER, END)

graph = workflow.compile()

async def run_recommendation_graph(user_id: str, session_id: str, message: str) -> GraphState:
    initial_state: GraphState = {
        "user_id": user_id,
        "session_id": session_id,
        "user_message": message,
        "intent": {},
        "user_profile_summary": "",
        "domain_results": {},
        "final_recommendations": [],
        "set_narrative": "",
        "error": None,
    }
    
    final_state = await graph.ainvoke(initial_state)
    return final_state  # type: ignore[return-value]
