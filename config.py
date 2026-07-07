"""Configuration management with environment variables and validation."""

import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


class Config:
    """Centralized configuration from .env and environment."""

    def __init__(self) -> None:
        env_file = Path(__file__).parent / ".env"
        load_dotenv(env_file)

        self.bot_token: str = self._get_required("DISCORD_BOT_TOKEN")
        self.command_prefix: str = os.getenv("COMMAND_PREFIX", "!")
        self.guild_id: Optional[int] = self._get_int_optional("GUILD_ID")
        self.log_level: str = os.getenv("LOG_LEVEL", "INFO")
        self.max_spam_messages: int = self._get_int_or_default(
            "MAX_SPAM_MESSAGES", 50
        )
        self.rate_limit_cooldown: float = float(
            os.getenv("RATE_LIMIT_COOLDOWN", "2")
        )
        self.db_path: str = os.getenv("DB_PATH", "bot_data/whitelist.db")

    @staticmethod
    def _get_required(key: str) -> str:
        """Get required environment variable."""
        value = os.getenv(key)
        if not value:
            raise ValueError(f"Missing required environment variable: {key}")
        return value

    @staticmethod
    def _get_int_optional(key: str) -> Optional[int]:
        """Get optional integer environment variable."""
        value = os.getenv(key)
        return int(value) if value else None

    @staticmethod
    def _get_int_or_default(key: str, default: int) -> int:
        """Get integer environment variable with default."""
        value = os.getenv(key)
        return int(value) if value else default


config = Config()
