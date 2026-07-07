"""Blazing fast HTTP connection pool."""

import asyncio
from typing import Optional


class ConnectionPool:
    """HTTP connection pooling for Discord API."""

    def __init__(self, pool_size: int = 100) -> None:
        self.pool_size = pool_size
        self.semaphore = asyncio.Semaphore(pool_size)
        self.active_connections = 0

    async def acquire(self) -> None:
        """Acquire connection from pool."""
        await self.semaphore.acquire()
        self.active_connections += 1

    def release(self) -> None:
        """Release connection back to pool."""
        self.semaphore.release()
        self.active_connections -= 1

    async def execute(self, coro):
        """Execute task with pool management."""
        await self.acquire()
        try:
            return await coro
        finally:
            self.release()


connection_pool = ConnectionPool(pool_size=100)
