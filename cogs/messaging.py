"""Messaging commands: mass DM, single DM, spam."""

import asyncio
from typing import Optional

import discord
from discord import Member
from discord.ext import commands

from config import config
from database import Database
from logger_config import setup_logger

logger = setup_logger(__name__, "messaging.log")


class MessagingCog(commands.Cog):
    """DM and messaging commands."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db

    async def cog_check(self, ctx: commands.Context) -> bool:
        """Check if user is whitelisted."""
        is_whitelisted = await self.db.is_whitelisted(ctx.author.id)
        if not is_whitelisted:
            await ctx.send(
                f"❌ {ctx.author.mention}, you are not authorized to use this command."
            )
            logger.warning(
                f"Unauthorized command attempt by {ctx.author} ({ctx.author.id})"
            )
        return is_whitelisted

    @commands.command(name="massdm")
    async def mass_dm(self, ctx: commands.Context, *, message: str) -> None:
        """Send a message to all members in the guild.

        Usage:
            !massdm Hello everyone!
        """
        guild = ctx.guild or self.bot.get_guild(config.guild_id)
        if not guild:
            await ctx.send("❌ Guild not found.")
            return

        await ctx.message.delete()
        whitelist = await self.db.get_whitelist()
        success = 0
        failed = 0

        async with ctx.typing():
            for member in guild.members:
                if (
                    member.id not in whitelist
                    and member.id != self.bot.user.id
                    and not member.bot
                ):
                    try:
                        await member.send(message)
                        success += 1
                        logger.info(f"DM sent to {member}")
                    except discord.Forbidden:
                        failed += 1
                        logger.debug(f"DMs blocked by {member}")
                    except discord.HTTPException as e:
                        failed += 1
                        logger.error(f"HTTP error sending to {member}: {e}")
                    await asyncio.sleep(config.rate_limit_cooldown)

        await ctx.send(
            f"✅ Mass DM completed: {success} sent, {failed} failed."
        )

    @commands.command(name="dm")
    async def direct_message(
        self, ctx: commands.Context, member: Member, *, message: str
    ) -> None:
        """Send a DM to a specific member.

        Usage:
            !dm @user Hello!
        """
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
            await ctx.send(f"❌ Error sending message: {e}")
            logger.error(f"Error sending DM to {member}: {e}")

    @commands.command(name="spamuser")
    async def spam_user(
        self, ctx: commands.Context, member: Member, amount: int, *, message: str
    ) -> None:
        """Spam a user with repeated messages.

        Usage:
            !spamuser @user 10 Spam message here
        """
        if amount > config.max_spam_messages:
            await ctx.send(
                f"❌ Maximum {config.max_spam_messages} messages allowed."
            )
            return

        whitelist = await self.db.get_whitelist()
        if member.id in whitelist or member.bot or member.id == self.bot.user.id:
            await ctx.send(f"❌ Cannot spam {member.mention}.")
            return

        await ctx.message.delete()
        success = 0

        async with ctx.typing():
            for i in range(amount):
                try:
                    await member.send(message)
                    success += 1
                except discord.Forbidden:
                    break
                except discord.HTTPException:
                    break
                await asyncio.sleep(config.rate_limit_cooldown)

        await ctx.send(f"✅ Spam completed: {success}/{amount} messages sent.")
        logger.info(f"Spammed {member} with {success} messages")


async def setup(bot: commands.Bot) -> None:
    """Load the cog."""
    db = Database()
    await bot.add_cog(MessagingCog(bot, db))
