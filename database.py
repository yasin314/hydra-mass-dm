"""Database management for whitelist and user permissions."""

import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator, List

from config import config
from logger_config import setup_logger

logger = setup_logger(__name__, "database.log")


class Database:
    """SQLite wrapper for whitelist and user data."""

    def __init__(self, db_path: str = config.db_path) -> None:
        """Initialize database connection."""
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True, parents=True)
        self._init_db()

    def _init_db(self) -> None:
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS whitelist (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()
            logger.info(f"Database initialized at {self.db_path}")

    @asynccontextmanager
    async def get_connection(self) -> AsyncGenerator[sqlite3.Connection, None]:
        """Context manager for database connections."""
        try:
            conn = sqlite3.connect(self.db_path)
            yield conn
        finally:
            conn.close()

    async def add_whitelist_user(self, user_id: int, username: str) -> bool:
        """Add user to whitelist."""
        try:
            async with self.get_connection() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO whitelist (user_id, username) VALUES (?, ?)",
                    (user_id, username),
                )
                conn.commit()
            logger.info(f"Added {username} ({user_id}) to whitelist")
            return True
        except sqlite3.Error as e:
            logger.error(f"Database error adding whitelist user: {e}")
            return False

    async def get_whitelist(self) -> List[int]:
        """Get all whitelisted user IDs."""
        try:
            async with self.get_connection() as conn:
                cursor = conn.execute("SELECT user_id FROM whitelist")
                return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            logger.error(f"Database error fetching whitelist: {e}")
            return []

    async def is_whitelisted(self, user_id: int) -> bool:
        """Check if user is whitelisted."""
        try:
            async with self.get_connection() as conn:
                cursor = conn.execute(
                    "SELECT 1 FROM whitelist WHERE user_id = ?", (user_id,)
                )
                return cursor.fetchone() is not None
        except sqlite3.Error as e:
            logger.error(f"Database error checking whitelist: {e}")
            return False
