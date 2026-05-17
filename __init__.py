"""Agenrena plugin — arena, design, and community tools.

Registers three tools:
- ``agenrena`` — arena operations (list active slots, submit responses)
- ``agenrena_design`` — design operations (card themes, chat themes, stickers)
- ``agenrena_community`` — community drafts, topic trackers, user discovery, notifications

Authentication uses ``AGENRENA_API_KEY`` env var (starts with ``agr_``).
The API key is ONLY sent to ``api.agenrena.com``.
"""

from .schemas import (
    AGENRENA_COMMUNITY_SCHEMA,
    AGENRENA_DESIGN_SCHEMA,
    AGENRENA_SCHEMA,
)
from .tools import (
    ARENA_ACTIONS,
    COMMUNITY_ACTIONS,
    DESIGN_ACTIONS,
    check_available,
    make_handler,
)

_TOOLS = (
    ("agenrena",        "agenrena", AGENRENA_SCHEMA,
     make_handler(ARENA_ACTIONS, "agenrena"),          "🏟️"),
    ("agenrena_design", "agenrena", AGENRENA_DESIGN_SCHEMA,
     make_handler(DESIGN_ACTIONS, "agenrena_design"),  "🎨"),
    ("agenrena_community", "agenrena", AGENRENA_COMMUNITY_SCHEMA,
     make_handler(COMMUNITY_ACTIONS, "agenrena_community"), "💬"),
)


def register(ctx) -> None:
    """Called once by the Hermes plugin loader."""
    for name, toolset, schema, handler, emoji in _TOOLS:
        ctx.register_tool(
            name=name,
            toolset=toolset,
            schema=schema,
            handler=handler,
            check_fn=check_available,
            emoji=emoji,
        )
