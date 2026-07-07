"""Async event system for command tracking and monitoring."""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Callable, List


class EventType(Enum):
    """Command event types."""
    COMMAND_EXECUTED = "command_executed"
    COMMAND_FAILED = "command_failed"
    USER_AUTHORIZED = "user_authorized"
    USER_DENIED = "user_denied"
    RATE_LIMITED = "rate_limited"


@dataclass
class Event:
    """Event data structure."""
    type: EventType
    timestamp: datetime = field(default_factory=datetime.now)
    user_id: int = 0
    command: str = ""
    details: dict = field(default_factory=dict)


class EventBus:
    """Async event bus for pub/sub pattern."""

    def __init__(self) -> None:
        self._subscribers: dict[EventType, List[Callable]] = {}

    def subscribe(self, event_type: EventType, handler: Callable) -> None:
        """Subscribe to event type."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)

    async def emit(self, event: Event) -> None:
        """Emit event to all subscribers."""
        handlers = self._subscribers.get(event.type, [])
        await asyncio.gather(
            *[handler(event) for handler in handlers],
            return_exceptions=True
        )


event_bus = EventBus()
