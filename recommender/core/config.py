from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    GEMINI_API_KEY: str
    YOUTUBE_API_KEY: str = ""
    TMDB_API_KEY: str = ""
    GNEWS_API_KEY: str = ""
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    DATABASE_URL: str = "sqlite+aiosqlite:///./recommender.db"


settings = Settings()
