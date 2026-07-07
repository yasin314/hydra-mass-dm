"""Ultra-optimized Discord API wrapper."""

import asyncio
from typing import List

import discord
from discord import Member, Guild

from cache import cache
from logger_config import setup_logger

logger = setup_logger(__name__, "api.log")


class DiscordAPIOptimizer:
    """Optimized Discord API operations."""

    @staticmethod
    async def get_guild_members_cached(
        guild: Guild,
        force_refresh: bool = False,
    ) -> List[Member]:
        """Get guild members with caching."""
        cache_key = f"guild:{guild.id}:members"
        
        if not force_refresh:
            cached = await cache.get(cache_key)
            if cached:
                logger.debug(f"Cache hit: {cache_key}")
                return cached
        
        members = guild.members
        await cache.set(cache_key, members)
        logger.debug(f"Cached: {cache_key}")
        return members

    @staticmethod
    async def bulk_send_dm(
        members: List[Member],
        message: str,
        max_concurrent: int = 50,
    ) -> dict:
        """Send DMs to multiple members optimally."""
        semaphore = asyncio.Semaphore(max_concurrent)
        results = {"success": 0, "failed": 0, "errors": []}

        async def send_with_limit(member: Member) -> bool:
            async with semaphore:
                try:
                    await member.send(message)
                    results["success"] += 1
                    return True
                except discord.Forbidden:
                    results["failed"] += 1
                    return False
                except discord.HTTPException as e:
                    results["failed"] += 1
                    results["errors"].append(str(e))
                    return False

        await asyncio.gather(*[send_with_limit(m) for m in members], return_exceptions=True)
        return results

    @staticmethod
    async def bulk_edit_members(
        members: List[Member],
        **edit_options,
    ) -> dict:
        """Edit multiple members concurrently."""
        semaphore = asyncio.Semaphore(50)
        results = {"success": 0, "failed": 0}

        async def edit_with_limit(member: Member) -> bool:
            async with semaphore:
                try:
                    await member.edit(**edit_options)
                    results["success"] += 1
                    return True
                except (discord.Forbidden, discord.HTTPException):
                    results["failed"] += 1
                    return False

        await asyncio.gather(*[edit_with_limit(m) for m in members], return_exceptions=True)
        return results
