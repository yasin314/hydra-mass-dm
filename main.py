"""Modern, production-grade Discord bot with cog-based architecture."""

import asyncio
from pathlib import Path

import discord
from discord.ext import commands

from config import config
from database import Database
from logger_config import setup_logger

logger = setup_logger(__name__, "bot.log")


class HydraBot(commands.Bot):
    """Main bot class with async initialization."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.db = Database()

    async def setup_hook(self) -> None:
        """Load all cogs before bot connects."""
        cogs_dir = Path(__file__).parent / "cogs"
        for cog_file in cogs_dir.glob("*.py"):
            if cog_file.name.startswith("_"):
                continue
            cog_name = f"cogs.{cog_file.stem}"
            try:
                await self.load_extension(cog_name)
                logger.info(f"Loaded cog: {cog_name}")
            except Exception as e:
                logger.error(f"Failed to load cog {cog_name}: {e}")

    async def on_ready(self) -> None:
        """Called when bot connects to Discord."""
        logger.info(f"Logged in as {self.user} (ID: {self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guild(s)")
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="for commands",
            )
        )

    async def on_command_error(
        self, ctx: commands.Context, error: commands.CommandError
    ) -> None:
        """Handle command errors."""
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"��� Missing argument: {error.param.name}")
        elif isinstance(error, commands.BadArgument):
            await ctx.send(f"❌ Bad argument: {error}")
        elif isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have permission to use this command.")
        elif isinstance(error, commands.BotMissingPermissions):
            await ctx.send("❌ Bot is missing required permissions.")
        else:
            logger.error(f"Unhandled error in command {ctx.command}: {error}")
            await ctx.send(f"❌ An error occurred: {error}")


async def main() -> None:
    """Main entry point."""
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True

    bot = HydraBot(
        command_prefix=config.command_prefix,
        intents=intents,
    )

    async with bot:
        try:
            await bot.start(config.bot_token)
        except discord.LoginFailure:
            logger.error("Invalid bot token provided.")
            raise
        except KeyboardInterrupt:
            logger.info("Bot shutdown requested.")
            await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
