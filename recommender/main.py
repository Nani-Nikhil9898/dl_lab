from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes import router
from memory import chroma_store, profile_store


@asynccontextmanager
async def lifespan(_: FastAPI):
    await profile_store.create_tables()
    chroma_store.initialize_chroma()
    yield


app = FastAPI(title="Cross-Domain AI Recommender", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(router)
