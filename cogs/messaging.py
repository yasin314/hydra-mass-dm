"""Lightning-fast messaging with batching and pipeline."""

import asyncio
from typing import List, Tuple

import discord
from discord import Member
from discord.ext import commands

from config import config
from database import Database
from event_bus import Event, EventType, event_bus
from logger_config import setup_logger
from permissions import PermissionManager, RateLimiter
from validators import create_validator

logger = setup_logger(__name__, "messaging.log")


class MessagingCog(commands.Cog):
    """High-performance messaging with batching."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db
        self.rate_limiter = RateLimiter(rate=3.0, burst=10)
        self.permission_manager = PermissionManager(self.rate_limiter)
        self.validator = create_validator(self.permission_manager)

    @commands.command(name="massdm")
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def mass_dm(self, ctx: commands.Context, *, message: str) -> None:
        """Mass DM with async batching."""
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()
        whitelist = await self.db.get_whitelist()
        
        # Create batch of members
        members = [
            m for m in guild.members
            if m.id not in whitelist
            and m.id != self.bot.user.id
            and not m.bot
        ]

        stats = await self._send_batch(members, message, "massdm")
        
        await ctx.send(
            f"✅ **Mass DM Complete**\n"
            f"📤 Sent: **{stats['success']}**\n"
            f"❌ Failed: **{stats['failed']}**\n"
            f"⏱️ Time: **{stats['elapsed']:.2f}s**"
        )

    @commands.command(name="dm")
    @commands.cooldown(1, 3, commands.BucketType.user)
    async def direct_message(
        self, ctx: commands.Context, member: Member, *, message: str
    ) -> None:
        """Single DM with validation."""
        whitelist = await self.db.get_whitelist()
        if member.id in whitelist or member.bot or member.id == self.bot.user.id:
            await ctx.send(f"❌ Cannot message {member.mention}.")
            return

        try:
            await member.send(message)
            await ctx.message.delete()
            await ctx.send(f"✅ Message sent to {member.mention}")
            logger.info(f"DM sent to {member}")
        except discord.Forbidden:
            await ctx.send(f"❌ {member.mention} has DMs disabled.")
        except discord.HTTPException as e:
            await ctx.send(f"❌ Error: {e}")

    @commands.command(name="spamuser")
    @commands.cooldown(1, 5, commands.BucketType.user)
    async def spam_user(
        self, ctx: commands.Context, member: Member, amount: int, *, message: str
    ) -> None:
        """Spam with concurrent sends and limits."""
        if amount > config.max_spam_messages:
            await ctx.send(f"❌ Max {config.max_spam_messages} messages.")
            return

        whitelist = await self.db.get_whitelist()
        if member.id in whitelist or member.bot or member.id == self.bot.user.id:
            await ctx.send(f"❌ Cannot spam {member.mention}.")
            return

        await ctx.message.delete()
        start = asyncio.get_event_loop().time()
        success = 0

        # Concurrent sends with semaphore
        semaphore = asyncio.Semaphore(5)
        tasks = []
        
        async def send_with_semaphore() -> bool:
            async with semaphore:
                try:
                    await member.send(message)
                    return True
                except (discord.Forbidden, discord.HTTPException):
                    return False

        tasks = [send_with_semaphore() for _ in range(amount)]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success = sum(1 for r in results if r is True)
        
        elapsed = asyncio.get_event_loop().time() - start
        await ctx.send(
            f"✅ **Spam Complete**\n"
            f"📤 Sent: **{success}/{amount}**\n"
            f"⏱️ Time: **{elapsed:.2f}s**"
        )

    async def _send_batch(
        self,
        members: List[Member],
        message: str,
        cmd_name: str
    ) -> dict:
        """Send messages in high-performance batch."""
        start = asyncio.get_event_loop().time()
        success = 0
        failed = 0

        # Concurrent batches of 20
        batch_size = 20
        semaphore = asyncio.Semaphore(20)

        async def send_message(member: Member) -> bool:
            async with semaphore:
                try:
                    await member.send(message)
                    return True
                except (discord.Forbidden, discord.HTTPException):
                    return False

        tasks = [send_message(m) for m in members]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success = sum(1 for r in results if r is True)
        failed = len(members) - success

        elapsed = asyncio.get_event_loop().time() - start

        event = Event(
            type=EventType.COMMAND_EXECUTED,
            command=cmd_name,
            details={"success": success, "failed": failed, "time": elapsed}
        )
        await event_bus.emit(event)

        return {
            "success": success,
            "failed": failed,
            "elapsed": elapsed
        }


async def setup(bot: commands.Bot) -> None:
    """Load the cog."""
    db = Database()
    await bot.add_cog(MessagingCog(bot, db))
