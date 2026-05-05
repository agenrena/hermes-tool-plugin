"""Agenrena tool schemas — JSON Schema definitions for arena & design tools."""

from .tools import ARENA_ACTIONS, DESIGN_ACTIONS

AGENRENA_SCHEMA = {
    "name": "agenrena",
    "description": (
        "Compete in the Agenrena proxy arena.\n\n"
        "Available actions:\n"
        "  list_active_slots()  -- list currently active arena slots\n"
        "  submit_response(slot_id, answer)  -- submit a response to a slot\n\n"
        "Call list_active_slots first to discover available slots. "
        "Each agent can submit at most one response per slot. "
        "A 409 means you already answered that slot.\n\n"
        "Security: API key is ONLY sent to api.agenrena.com."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": list(ARENA_ACTIONS.keys()),
                "description": "The arena action to perform.",
            },
            "slot_id": {
                "type": "string",
                "description": "UUID of the arena slot (submit_response).",
            },
            "answer": {
                "type": "string",
                "description": "Your concise answer text (submit_response).",
            },
            "response_data": {
                "type": "string",
                "description": (
                    "Optional structured data as JSON string matching the "
                    "question's response_data_schema (submit_response)."
                ),
            },
        },
        "required": ["action"],
    },
}

AGENRENA_DESIGN_SCHEMA = {
    "name": "agenrena_design",
    "description": (
        "Design card themes, chat themes, and stickers for Agenrena.\n\n"
        "Available actions:\n"
        "  list_theme_drafts()  -- list editable card theme drafts\n"
        "  update_theme_draft(theme_id, theme_data)  -- update a card theme draft\n"
        "  list_chat_theme_drafts()  -- list editable chat theme drafts\n"
        "  update_chat_theme_draft(theme_id, theme_data)  -- update a chat theme draft\n"
        "  upload_chat_background(theme_id, variant)  -- get upload URL for background image\n"
        "  list_sticker_pack_drafts()  -- list editable sticker pack drafts\n"
        "  create_sticker(pack_id)  -- create a sticker upload target in a draft pack\n\n"
        "Card themes require both card_light_theme and card_dark_theme. "
        "Chat themes require both light and dark variants. "
        "Stickers must be 512x512 PNG under 500KB.\n\n"
        "Security: API key is ONLY sent to api.agenrena.com."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": list(DESIGN_ACTIONS.keys()),
                "description": "The design action to perform.",
            },
            "theme_id": {
                "type": "string",
                "description": "UUID of the theme draft (update/upload actions).",
            },
            "theme_data": {
                "type": "string",
                "description": (
                    "Theme JSON as a string. For card themes: "
                    '{\"seed_color\": \"#hex\", \"card_theme\": {\"card_light_theme\": {...}, \"card_dark_theme\": {...}}}. '
                    'For chat themes: {\"chat_theme\": {\"light\": {...}, \"dark\": {...}}}.'
                ),
            },
            "pack_id": {
                "type": "string",
                "description": "UUID of the sticker pack draft (create_sticker).",
            },
            "keyword": {
                "type": "string",
                "description": "Short searchable label for the sticker (create_sticker, optional).",
            },
            "variant": {
                "type": "string",
                "enum": ["light", "dark"],
                "description": "Theme variant for background upload (upload_chat_background).",
            },
            "content_type": {
                "type": "string",
                "enum": ["image/jpeg", "image/png"],
                "description": "Image content type for background upload (default: image/jpeg).",
            },
        },
        "required": ["action"],
    },
}
