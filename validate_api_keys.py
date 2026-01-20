import os
from pathlib import Path
from dotenv import load_dotenv
from logger import create_logger

logger = create_logger("LLM API Key Validator")


class APIKeyError(EnvironmentError):
    """Raised when a required API key is missing."""

    pass


ENV_FILE = Path(".env")

PROVIDER_ENV_KEY = {
    "googlegenai": "GOOGLE_GENAI_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
}

FormattedProivderNames = {
    "googlegenai": "Google GenAI",
    "gemini": "Google Gemini",
    "openai": "OpenAI",
    "anthropic": "Anthropic",
    "deepseek": "Deepseek",
}


def ensure_env_file() -> None:
    """
    Ensure `.env` file exists in project root.
    """
    if not ENV_FILE.exists():
        raise FileNotFoundError(
            ".env file not found. Create one and add your API keys.\n\n"
            "Example:\n"
            "GOOGLE_GENAI_API_KEY=your-api-key\n"
            "OPENAI_API_KEY=your-api-key\n"
        )


def validate_api_keys(provider: str) -> str:
    """
    Ensure `.env` exists, load it, and validate provider API key.
    """
    ensure_env_file()
    load_dotenv(dotenv_path=ENV_FILE)
    logger.debug(".env file loaded successfully.")

    provider = provider.lower()

    if provider not in PROVIDER_ENV_KEY:
        raise ValueError(
            f"Unknown provider '{provider}'. "
            f"Supported providers: {list(PROVIDER_ENV_KEY)}"
        )

    env_key = PROVIDER_ENV_KEY[provider]
    value = os.getenv(env_key)

    if not value:
        raise APIKeyError(
            f"Missing API key for provider '{provider}'. "
            f"Expected environment variable: {env_key}"
        )

    logger.info(
        f"LLM API key for provider '{FormattedProivderNames[provider]}' successfully validated."
    )
    return value
