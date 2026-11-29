
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from backend/.env
ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
load_dotenv(ENV_FILE, override=False)


# Application configuration
class Settings:

    APP_NAME = "Contract Review and Obligation Management Agent"

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./contract_review.db"
    )

    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "none")

    LLM_API_KEY = os.getenv("LLM_API_KEY", "")

    LLM_MODEL = os.getenv("LLM_MODEL", "")

    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

    CHROMA_DIRECTORY = "../data/chroma_db"

    MAX_FILE_SIZE = 10 * 1024 * 1024


settings = Settings()
