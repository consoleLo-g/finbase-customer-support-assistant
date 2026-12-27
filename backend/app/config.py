
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GEMINI_API_KEY: str

    EMBEDDING_MODEL: str = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    CHROMA_PERSIST_DIRECTORY: str = "./vector_store"

    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200

    TOP_K: int = 4

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
