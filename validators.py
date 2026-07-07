"""Fast async command validator with caching."""

from functools import wraps
from typing import Callable

import discord
from discord.ext import commands

from event_bus import Event, EventType, event_bus
from permissions import PermissionManager


class CommandValidator:
    """Validate commands with permission checking and events."""

    def __init__(self, permission_manager: PermissionManager) -> None:
        self.pm = permission_manager

    def require_whitelist(self, func: Callable) -> Callable:
        """Decorator: require user in whitelist."""
        @wraps(func)
        async def wrapper(self_cog, ctx: commands.Context, *args, **kwargs):
            is_allowed, reason = await self.pm.check_permission(
                ctx.author.id,
                self_cog.db.is_whitelisted,
            )

            if not is_allowed:
                event = Event(
                    type=EventType.USER_DENIED,
                    user_id=ctx.author.id,
                    command=ctx.command.name if ctx.command else "unknown",
                    details={"reason": reason}
                )
                await event_bus.emit(event)
                await ctx.send(f"❌ **Unauthorized.** ({reason})")
                return

            event = Event(
                type=EventType.USER_AUTHORIZED,
                user_id=ctx.author.id,
                command=ctx.command.name if ctx.command else "unknown"
            )
            await event_bus.emit(event)
            return await func(self_cog, ctx, *args, **kwargs)

        return wrapper


def create_validator(permission_manager: PermissionManager) -> CommandValidator:
    """Factory for command validator."""
    return CommandValidator(permission_manager)
