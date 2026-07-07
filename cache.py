"""Ultra-fast in-memory cache with LRU eviction."""

import asyncio
from collections import OrderedDict
from datetime import datetime, timedelta
from typing import Any, Optional


class FastCache:
    """Lock-free in-memory cache with TTL and LRU."""

    def __init__(self, max_size: int = 10000, ttl_seconds: int = 300) -> None:
        self.max_size = max_size
        self.ttl = timedelta(seconds=ttl_seconds)
        self.cache: OrderedDict[str, tuple[Any, datetime]] = OrderedDict()

    async def get(self, key: str) -> Optional[Any]:
        """O(1) cache get with TTL check."""
        if key not in self.cache:
            return None
        
        value, expiry = self.cache[key]
        if datetime.now() > expiry:
            del self.cache[key]
            return None
        
        self.cache.move_to_end(key)
        return value

    async def set(self, key: str, value: Any) -> None:
        """O(1) cache set with LRU eviction."""
        if key in self.cache:
            del self.cache[key]
        elif len(self.cache) >= self.max_size:
            self.cache.popitem(last=False)
        
        self.cache[key] = (value, datetime.now() + self.ttl)

    async def clear(self) -> None:
        """Clear all cache."""
        self.cache.clear()


cache = FastCache(max_size=50000, ttl_seconds=300)
