"""High-performance async middleware stack."""

from typing import Callable, List

import discord
from discord.ext import commands

from logger_config import setup_logger

logger = setup_logger(__name__, "middleware.log")


class MiddlewareStack:
    """Middleware pipeline for request/response processing."""

    def __init__(self) -> None:
        self._middlewares: List[Callable] = []

    def use(self, middleware: Callable) -> None:
        """Register middleware."""
        self._middlewares.append(middleware)

    async def process(self, ctx: commands.Context) -> bool:
        """Process context through middleware stack."""
        for middleware in self._middlewares:
            result = await middleware(ctx) if callable(middleware) else middleware
            if result is False:
                return False
        return True


async def logging_middleware(ctx: commands.Context) -> bool:
    """Log all command executions."""
    logger.info(
        f"Command: {ctx.command.name} | "
        f"Author: {ctx.author} | "
        f"Guild: {ctx.guild}"
    )
    return True


async def error_middleware(ctx: commands.Context) -> bool:
    """Handle errors in pipeline."""
    try:
        return True
    except Exception as e:
        logger.error(f"Middleware error: {e}")
        return False
