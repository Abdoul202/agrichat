"""Central configuration from environment variables."""

from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()

ROOT_DIR = Path(__file__).parent.parent


class LLMSettings(BaseSettings):
    provider: str = Field(default="groq", alias="LLM_PROVIDER")
    groq_api_key: str = Field(default="", alias="GROQ_API_KEY")
    ollama_base_url: str = Field(default="http://localhost:11434", alias="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="mistral", alias="OLLAMA_MODEL")


class SpeechSettings(BaseSettings):
    provider: str = Field(default="api", alias="SPEECH_PROVIDER")
    whisper_model: str = Field(default="base", alias="WHISPER_MODEL")


class Settings(BaseSettings):
    llm: LLMSettings = LLMSettings()
    speech: SpeechSettings = SpeechSettings()
    chroma_persist_dir: str = Field(
        default=str(ROOT_DIR / "data" / "embeddings"), alias="CHROMA_PERSIST_DIR"
    )
    documents_dir: str = Field(
        default=str(ROOT_DIR / "data" / "documents"), alias="DOCUMENTS_DIR"
    )
    default_language: str = Field(default="fr", alias="DEFAULT_LANGUAGE")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")


settings = Settings()
