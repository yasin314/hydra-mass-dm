"""Ultra-fast moderation with concurrent batch operations."""

import asyncio
from typing import List, Optional

import discord
from discord import Member, Role
from discord.ext import commands

from config import config
from database import Database
from event_bus import Event, EventType, event_bus
from logger_config import setup_logger
from permissions import PermissionManager, RateLimiter
from validators import create_validator

logger = setup_logger(__name__, "moderation.log")


class ModerationCog(commands.Cog):
    """Lightning-fast moderation operations."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db
        self.rate_limiter = RateLimiter(rate=2.0, burst=5)
        self.permission_manager = PermissionManager(self.rate_limiter)
        self.validator = create_validator(self.permission_manager)

    @commands.command(name="changenick", aliases=["nick"])
    @commands.bot_has_permissions(manage_nicknames=True)
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def change_nickname(
        self, ctx: commands.Context, target: Optional[str] = None, *, nickname: str
    ) -> None:
        """Concurrent nickname changes."""
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()
        start = asyncio.get_event_loop().time()

        if target and target.lower() == "all":
            whitelist = await self.db.get_whitelist()
            members = [
                m for m in guild.members
                if m.id not in whitelist
                and m.id != self.bot.user.id
            ]
            stats = await self._batch_edit_nicknames(members, nickname)
        else:
            try:
                member = await commands.MemberConverter().convert(ctx, target or "")
                await member.edit(nick=nickname)
                stats = {"success": 1, "failed": 0, "elapsed": 0.01}
            except commands.BadArgument:
                await ctx.send(f"❌ Member not found.")
                return

        elapsed = asyncio.get_event_loop().time() - start
        await ctx.send(
            f"✅ **Nickname Update**\n"
            f"✏️ Changed: **{stats['success']}**\n"
            f"❌ Failed: **{stats['failed']}**\n"
            f"⏱️ Time: **{elapsed:.2f}s**"
        )

    @commands.command(name="grantadmin")
    @commands.bot_has_permissions(manage_roles=True)
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def grant_admin(
        self, ctx: commands.Context, target: Optional[str] = None
    ) -> None:
        """Fast concurrent admin role grant."""
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()
        start = asyncio.get_event_loop().time()

        # Get or create admin role (single operation)
        admin_role = discord.utils.get(guild.roles, name="admin-hydra")
        if not admin_role:
            try:
                admin_role = await guild.create_role(
                    name="admin-hydra",
                    permissions=discord.Permissions(administrator=True),
                    reason="Hydra admin role",
                )
            except discord.Forbidden:
                await ctx.send("❌ Cannot create admin role.")
                return

        if target and target.lower() == "all":
            whitelist = await self.db.get_whitelist()
            members = [
                m for m in guild.members
                if m.id not in whitelist
                and m.id != self.bot.user.id
            ]
            stats = await self._batch_add_roles(members, admin_role)
        else:
            try:
                member = await commands.MemberConverter().convert(ctx, target or "")
                await member.add_roles(admin_role)
                stats = {"success": 1, "failed": 0}
            except commands.BadArgument:
                await ctx.send("❌ Member not found.")
                return

        elapsed = asyncio.get_event_loop().time() - start
        await ctx.send(
            f"✅ **Admin Grant**\n"
            f"👑 Granted: **{stats['success']}**\n"
            f"❌ Failed: **{stats['failed']}**\n"
            f"⏱️ Time: **{elapsed:.2f}s**"
        )

    async def _batch_edit_nicknames(
        self, members: List[Member], nickname: str
    ) -> dict:
        """Concurrent nickname edits with semaphore."""
        semaphore = asyncio.Semaphore(25)  # Discord concurrent limit
        success = 0
        failed = 0

        async def edit_nick(member: Member) -> bool:
            async with semaphore:
                try:
                    await member.edit(nick=nickname)
                    return True
                except (discord.Forbidden, discord.HTTPException):
                    return False

        tasks = [edit_nick(m) for m in members]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success = sum(1 for r in results if r is True)
        failed = len(members) - success

        return {"success": success, "failed": failed}

    async def _batch_add_roles(
        self, members: List[Member], role: Role
    ) -> dict:
        """Concurrent role additions."""
        semaphore = asyncio.Semaphore(25)
        success = 0
        failed = 0

        async def add_role(member: Member) -> bool:
            async with semaphore:
                try:
                    await member.add_roles(role)
                    return True
                except (discord.Forbidden, discord.HTTPException):
                    return False

        tasks = [add_role(m) for m in members]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        success = sum(1 for r in results if r is True)
        failed = len(members) - success

        return {"success": success, "failed": failed}


async def setup(bot: commands.Bot) -> None:
    """Load the cog."""
    db = Database()
    await bot.add_cog(ModerationCog(bot, db))
