"""Modern admin & info commands."""

import discord
from discord.ext import commands

from database import Database
from logger_config import setup_logger

logger = setup_logger(__name__, "admin.log")


class AdminCog(commands.Cog):
    """Admin & info commands."""

    def __init__(self, bot: commands.Bot, db: Database) -> None:
        self.bot = bot
        self.db = db

    @commands.command(name="whitelist")
    @commands.is_owner()
    async def manage_whitelist(
        self, ctx: commands.Context, action: str, member: discord.Member
    ) -> None:
        """Add user to whitelist."""
        if action.lower() == "add":
            success = await self.db.add_whitelist_user(member.id, str(member))
            msg = f"✅ Added {member.mention}" if success else f"❌ Failed"
            await ctx.send(msg)
        else:
            await ctx.send("❌ Unknown action.")

    @commands.command(name="botinfo")
    async def bot_info(self, ctx: commands.Context) -> None:
        """Bot info embed."""
        embed = discord.Embed(
            title="🤖 Hydra Bot v2.0",
            description="Production-grade Discord bot",
            color=discord.Color.blurple(),
        )
        embed.add_field(name="⚙️ Prefix", value=f"`{self.bot.command_prefix}`")
        embed.add_field(name="🔗 Guilds", value=f"`{len(self.bot.guilds)}`")
        embed.add_field(name="⚡ Latency", value=f"`{self.bot.latency*1000:.0f}ms`")
        embed.add_field(name="🎮 Status", value="✅ Online")
        embed.set_footer(text="Modern async architecture")
        await ctx.send(embed=embed)

    @commands.command(name="help")
    async def help_command(self, ctx: commands.Context) -> None:
        """Help embed."""
        embed = discord.Embed(
            title="📚 Hydra Commands",
            color=discord.Color.green(),
        )
        embed.add_field(
            name="💬 Messaging",
            value="`!massdm <msg>` • `!dm <user> <msg>` • `!spamuser <user> <n> <msg>`",
            inline=False,
        )
        embed.add_field(
            name="🛡️ Moderation",
            value="`!changenick [all|@user] <name>` • `!grantadmin [all|@user]`",
            inline=False,
        )
        embed.add_field(
            name="ℹ️ Info",
            value="`!help` • `!botinfo` • `!whitelist add <@user>`",
            inline=False,
        )
        await ctx.send(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Load cog."""
    db = Database()
    await bot.add_cog(AdminCog(bot, db))
