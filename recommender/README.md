# Cross-Domain AI Recommendation Platform

A hackathon-ready recommendation system that takes one natural-language request and returns a cohesive set of recommendations across YouTube, Movies, Music, Podcasts, and News by combining LangGraph orchestration, Gemini 1.5 Flash reasoning, live free APIs, ChromaDB memory, and SQLite interaction history.

## Features

- Cross-domain recommendations from a single user prompt
- Gemini-powered intent parsing and fusion ranking
- Parallel domain fan-out using LangGraph Send
- Free API integrations: YouTube, TMDB, iTunes Search, GNews
- Persistent user memory with ChromaDB embeddings
- Session and feedback tracking in SQLite (SQLAlchemy async)
- Modern single-page UI with filtering, feedback, loading states, and retry flow

## Setup

```bash
git clone <your-repo-url>
cd recommender
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your keys
uvicorn main:app --reload --port 8000
# Open http://localhost:8000
```

Windows PowerShell activation:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

## API Keys Guide

- Gemini API key (required): https://ai.google.dev/
- YouTube Data API v3 key (recommended): https://console.cloud.google.com/apis/library/youtube.googleapis.com
- TMDB API key (recommended): https://www.themoviedb.org/settings/api
- GNews API key (optional, live news): https://gnews.io/
- iTunes Search API: no key required

If `GNEWS_API_KEY` is missing, the app returns 3 fallback news cards with instructions.

## Architecture Overview

The backend is a FastAPI app that runs a LangGraph state workflow: intent parsing -> profile retrieval -> domain routing -> parallel domain fetchers -> fusion ranking -> memory writeback. Gemini 1.5 Flash is used for structured intent and final set composition, while ChromaDB stores preference embeddings and SQLite stores interactions and feedback.

## Tech Stack

| Layer | Technology |
|---|---|
| API Server | FastAPI, Uvicorn |
| Agent Orchestration | LangGraph, LangChain |
| LLM | Gemini 1.5 Flash (`google-generativeai`, `langchain-google-genai`) |
| Vector Memory | ChromaDB |
| Relational Storage | SQLite + SQLAlchemy Async |
| External APIs | YouTube Data API v3, TMDB, iTunes Search API, GNews |
| Frontend | HTML, CSS, Vanilla JavaScript |
