"""
Application configuration loaded from environment variables.
Uses pydantic-settings for validation and type coercion.
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for the AlphaVest Capital Research Assistant."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- LLM ---
    openai_api_key: str = ""
    groq_api_key: str = ""
    llm_model_name: str = "llama-3.1-8b-instant"
    llm_temperature: float = 0.1
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # --- Search ---
    tavily_api_key: str = ""

    # --- Gmail ---
    google_credentials_path: str = "./credentials.json"
    google_token_path: str = "./token.json"

    # --- Storage ---
    chroma_persist_dir: str = "./data/chroma_db"
    sqlite_dir: str = "./data/sqlite"
    upload_dir: str = "./data/uploads"

    # --- RAG ---
    chunk_size: int = 1000
    chunk_overlap: int = 200
    retriever_k: int = 5

    # --- Derived helpers ---
    @property
    def conversations_db_path(self) -> str:
        return str(Path(self.sqlite_dir) / "conversations.db")

    @property
    def profiles_db_path(self) -> str:
        return str(Path(self.sqlite_dir) / "investor_profiles.db")

    def ensure_directories(self) -> None:
        """Create data directories if they don't exist."""
        for dir_path in [self.chroma_persist_dir, self.sqlite_dir, self.upload_dir]:
            Path(dir_path).mkdir(parents=True, exist_ok=True)

    def get_llm(self, temperature: float = None):
        """Get the configured Chat LLM (Groq if key is present, else OpenAI)."""
        import os
        temp = temperature if temperature is not None else self.llm_temperature
        if self.groq_api_key:
            os.environ["GROQ_API_KEY"] = self.groq_api_key
            from langchain_groq import ChatGroq
            # Map common OpenAI model names to Groq models if they didn't change it in env
            model = self.llm_model_name
            if "gpt-" in model or "llama3-8b-8192" in model:
                model = "llama-3.1-8b-instant"
            return ChatGroq(
                model=model,
                temperature=temp,
                groq_api_key=self.groq_api_key,
            )
        else:
            os.environ["OPENAI_API_KEY"] = self.openai_api_key
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model=self.llm_model_name,
                temperature=temp,
                openai_api_key=self.openai_api_key,
            )


def get_settings() -> Settings:
    """Factory that returns a cached Settings instance."""
    return Settings()
