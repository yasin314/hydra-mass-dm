"""Ultra-modern async bot with optimizations."""

import asyncio
from pathlib import Path

import discord
from discord.ext import commands, tasks

from config import config
from database import Database
from logger_config import setup_logger
from middleware import MiddlewareStack, logging_middleware

logger = setup_logger(__name__, "bot.log")


class HydraBot(commands.Bot):
    """Lightning-fast production bot."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.db = Database()
        self.middleware_stack = MiddlewareStack()
        self.middleware_stack.use(logging_middleware)
        self.ready = False

    async def setup_hook(self) -> None:
        """Parallel cog loading."""
        cogs_dir = Path(__file__).parent / "cogs"
        cog_files = list(cogs_dir.glob("*.py"))
        
        # Load cogs concurrently
        tasks_list = []
        for cog_file in cog_files:
            if cog_file.name.startswith("_"):
                continue
            cog_name = f"cogs.{cog_file.stem}"
            tasks_list.append(self._load_cog(cog_name))
        
        await asyncio.gather(*tasks_list, return_exceptions=True)
        self.ready = True

    async def _load_cog(self, cog_name: str) -> None:
        """Load single cog with error handling."""
        try:
            await self.load_extension(cog_name)
            logger.info(f"✅ Loaded: {cog_name}")
        except Exception as e:
            logger.error(f"❌ Failed to load {cog_name}: {e}")

    async def on_ready(self) -> None:
        """Bot startup sequence."""
        if self.ready:
            return
        
        logger.info(f"\n{'='*50}")
        logger.info(f"✅ Hydra v2.0 Ready")
        logger.info(f"🤖 User: {self.user}")
        logger.info(f"🔗 Guilds: {len(self.guilds)}")
        logger.info(f"⚡ Latency: {self.latency*1000:.0f}ms")
        logger.info(f"{'='*50}\n")
        
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name=f"🔥 {len(self.guilds)} servers",
            )
        )

    async def on_command_error(
        self, ctx: commands.Context, error: commands.CommandError
    ) -> None:
        """Handle command errors gracefully."""
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"❌ Missing: `{error.param.name}`")
        elif isinstance(error, commands.BadArgument):
            await ctx.send(f"❌ Bad argument: {error}")
        elif isinstance(error, commands.CommandOnCooldown):
            await ctx.send(
                f"⏱️ Cooldown: Try again in {error.retry_after:.1f}s"
            )
        elif isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You need permissions for this.")
        elif isinstance(error, commands.BotMissingPermissions):
            await ctx.send("❌ Bot missing permissions.")
        else:
            logger.error(f"Error in {ctx.command}: {error}")
            await ctx.send(f"❌ Error: {str(error)[:100]}")


async def main() -> None:
    """Entry point."""
    intents = discord.Intents.default()
    intents.message_content = True
    intents.members = True

    bot = HydraBot(
        command_prefix=config.command_prefix,
        intents=intents,
        help_command=None,
    )

    async with bot:
        try:
            await bot.start(config.bot_token)
        except discord.LoginFailure:
            logger.error("❌ Invalid token.")
            raise
        except KeyboardInterrupt:
            logger.info("⏹️ Shutdown.")
            await bot.close()


if __name__ == "__main__":
    asyncio.run(main())
