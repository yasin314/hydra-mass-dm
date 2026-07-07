"""Admin commands for whitelist management and bot info."""

import discord
from discord.ext import commands

from database import Database
from logger_config import setup_logger

logger = setup_logger(__name__, "admin.log")


class AdminCog(commands.Cog):
    """Admin and info commands."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db

    @commands.command(name="whitelist")
    @commands.is_owner()
    async def manage_whitelist(
        self, ctx: commands.Context, action: str, member: discord.Member
    ) -> None:
        """Manage whitelist (owner only).

        Usage:
            !whitelist add @user
            !whitelist add @user
        """
        if action.lower() == "add":
            success = await self.db.add_whitelist_user(member.id, str(member))
            if success:
                await ctx.send(f"✅ Added {member.mention} to whitelist.")
            else:
                await ctx.send(f"❌ Failed to add {member.mention} to whitelist.")
        else:
            await ctx.send("❌ Unknown action. Use 'add'.")

    @commands.command(name="botinfo")
    async def bot_info(self, ctx: commands.Context) -> None:
        """Display bot information."""
        embed = discord.Embed(
            title="🤖 Hydra Bot Info",
            color=discord.Color.blue(),
        )
        embed.add_field(name="Version", value="2.0.0", inline=False)
        embed.add_field(name="Latency", value=f"{self.bot.latency * 1000:.0f}ms")
        embed.add_field(name="Guilds", value=len(self.bot.guilds))
        embed.set_footer(text="Production-grade Discord bot")
        await ctx.send(embed=embed)

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context) -> None:
        """Display help information."""
        embed = discord.Embed(
            title="📖 Hydra Bot Commands",
            description="All available commands:",
            color=discord.Color.green(),
        )
        embed.add_field(
            name="Messaging",
            value="`!massdm <msg>` - Mass DM all members\n"
            "`!dm <user> <msg>` - DM a specific user\n"
            "`!spamuser <user> <amount> <msg>` - Spam a user",
            inline=False,
        )
        embed.add_field(
            name="Moderation",
            value="`!changenick [all|@user] <name>` - Change nicknames\n"
            "`!grantadmin [all|@user]` - Grant admin role",
            inline=False,
        )
        embed.add_field(
            name="Info",
            value="`!help` - Show this message\n"
            "`!botinfo` - Bot information",
            inline=False,
        )
        await ctx.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load the cog."""
    db = Database()
    await bot.add_cog(AdminCog(bot, db))
