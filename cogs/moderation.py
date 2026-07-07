"""Moderation commands: ban, kick, change nicknames, grant admin."""

import asyncio
from datetime import datetime
from typing import Optional

import discord
from discord import Member, Role
from discord.ext import commands

from config import config
from database import Database
from logger_config import setup_logger

logger = setup_logger(__name__, "moderation.log")


class ModerationCog(commands.Cog):
    """Moderation commands for member and role management."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db

    async def cog_check(self, ctx: commands.Context) -> bool:
        """Check if user is whitelisted before any command."""
        is_whitelisted = await self.db.is_whitelisted(ctx.author.id)
        if not is_whitelisted:
            await ctx.send(
                f"❌ {ctx.author.mention}, you are not authorized to use this command."
            )
            logger.warning(
                f"Unauthorized command attempt by {ctx.author} ({ctx.author.id})"
            )
        return is_whitelisted

    @commands.command(name="changenick", aliases=["nick"])
    @commands.bot_has_permissions(manage_nicknames=True)
    async def change_nickname(
        self, ctx: commands.Context, target: Optional[str] = None, *, nickname: str
    ) -> None:
        """Change nickname of a user or all users.

        Usage:
            !changenick all NewNickname
            !changenick @user NewNickname
        """
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()
        count = 0
        errors = 0

        if target and target.lower() == "all":
            async with ctx.typing():
                for member in guild.members:
                    if (
                        str(member.id) not in [str(uid) for uid in await self.db.get_whitelist()]
                        and member.id != self.bot.user.id
                    ):
                        try:
                            await member.edit(nick=nickname)
                            count += 1
                            logger.info(
                                f"Changed {member}'s nickname to {nickname}"
                            )
                        except discord.Forbidden:
                            errors += 1
                            logger.warning(
                                f"Permission denied changing {member}'s nickname"
                            )
                        except discord.HTTPException as e:
                            errors += 1
                            logger.error(f"HTTP error changing {member}'s nickname: {e}")
                        await asyncio.sleep(config.rate_limit_cooldown)
        else:
            try:
                member = await commands.MemberConverter().convert(ctx, target or "")
                await member.edit(nick=nickname)
                count = 1
                logger.info(f"Changed {member}'s nickname to {nickname}")
            except commands.BadArgument:
                await ctx.send(f"❌ Member not found: {target}")
                return
            except discord.Forbidden:
                await ctx.send(
                    f"❌ Cannot change {member.mention}'s nickname (role hierarchy)."
                )
                return

        await ctx.send(
            f"✅ Nickname change completed: {count} changed, {errors} errors."
        )

    @commands.command(name="grantadmin")
    @commands.bot_has_permissions(manage_roles=True)
    async def grant_admin(
        self, ctx: commands.Context, target: Optional[str] = None
    ) -> None:
        """Grant admin role to a user or all users.

        Usage:
            !grantadmin all
            !grantadmin @user
        """
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()

        # Check if admin role exists
        admin_role: Optional[Role] = discord.utils.get(
            guild.roles, name="admin-hydra"
        )
        if not admin_role:
            try:
                admin_role = await guild.create_role(
                    name="admin-hydra",
                    permissions=discord.Permissions(administrator=True),
                    reason="Hydra admin role",
                )
                logger.info(f"Created admin role in {guild.name}")
            except discord.Forbidden:
                await ctx.send("❌ Cannot create admin role (missing permissions).")
                return

        count = 0
        errors = 0

        if target and target.lower() == "all":
            async with ctx.typing():
                for member in guild.members:
                    if (
                        str(member.id) not in [str(uid) for uid in await self.db.get_whitelist()]
                        and member.id != self.bot.user.id
                    ):
                        try:
                            await member.add_roles(admin_role)
                            count += 1
                            logger.info(f"Granted admin to {member}")
                        except discord.Forbidden:
                            errors += 1
                            logger.warning(f"Permission denied for {member}")
                        except discord.HTTPException as e:
                            errors += 1
                            logger.error(f"HTTP error granting admin to {member}: {e}")
                        await asyncio.sleep(config.rate_limit_cooldown)
        else:
            try:
                member = await commands.MemberConverter().convert(ctx, target or "")
                await member.add_roles(admin_role)
                count = 1
                logger.info(f"Granted admin to {member}")
            except commands.BadArgument:
                await ctx.send(f"❌ Member not found: {target}")
                return
            except discord.Forbidden:
                await ctx.send(f"❌ Cannot grant admin to {member.mention}.")
                return

        await ctx.send(
            f"✅ Admin grant completed: {count} users granted, {errors} errors."
        )


async def setup(bot: commands.Bot) -> None:
    """Load the cog."""
    db = Database()
    await bot.add_cog(ModerationCog(bot, db))
