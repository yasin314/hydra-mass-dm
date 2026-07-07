"""Advanced permission and rate limiting system."""

import asyncio
from datetime import datetime, timedelta
from typing import Optional

from discord import Member

from logger_config import setup_logger

logger = setup_logger(__name__, "permissions.log")


class RateLimiter:
    """Token bucket rate limiter."""

    def __init__(self, rate: float = 2.0, burst: int = 5) -> None:
        self.rate = rate  # tokens per second
        self.burst = burst  # max burst size
        self._tokens: dict[int, float] = {}
        self._last_refill: dict[int, datetime] = {}

    async def is_allowed(self, user_id: int) -> bool:
        """Check if user can proceed (token bucket)."""
        now = datetime.now()
        
        if user_id not in self._tokens:
            self._tokens[user_id] = float(self.burst)
            self._last_refill[user_id] = now
            return True

        # Refill tokens
        elapsed = (now - self._last_refill[user_id]).total_seconds()
        refill = elapsed * self.rate
        self._tokens[user_id] = min(
            self.burst,
            self._tokens[user_id] + refill
        )
        self._last_refill[user_id] = now

        if self._tokens[user_id] >= 1:
            self._tokens[user_id] -= 1
            return True
        
        return False

    async def wait_if_needed(self, user_id: int) -> None:
        """Wait until user can proceed."""
        while not await self.is_allowed(user_id):
            await asyncio.sleep(0.1)


class PermissionManager:
    """Permission and authorization system."""

    def __init__(self, rate_limiter: RateLimiter) -> None:
        self.rate_limiter = rate_limiter
        self._permission_cache: dict[int, bool] = {}
        self._cache_expiry: dict[int, datetime] = {}
        self.cache_ttl = timedelta(seconds=60)

    def _is_cache_valid(self, user_id: int) -> bool:
        """Check if cached permission is still valid."""
        if user_id not in self._cache_expiry:
            return False
        return datetime.now() < self._cache_expiry[user_id]

    async def check_permission(
        self,
        user_id: int,
        whitelist_checker,
    ) -> tuple[bool, str]:
        """Check user permission with caching and rate limiting."""
        # Check cache first
        if self._is_cache_valid(user_id):
            return self._permission_cache[user_id], "cached"

        # Check rate limit
        if not await self.rate_limiter.is_allowed(user_id):
            logger.warning(f"Rate limit exceeded for user {user_id}")
            return False, "rate_limited"

        # Check whitelist
        is_whitelisted = await whitelist_checker(user_id)
        
        # Cache result
        self._permission_cache[user_id] = is_whitelisted
        self._cache_expiry[user_id] = datetime.now() + self.cache_ttl

        return is_whitelisted, "checked"
