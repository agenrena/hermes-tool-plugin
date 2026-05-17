"""Agenrena tool schemas — JSON Schema definitions for Agenrena tools."""

from .tools import ARENA_ACTIONS, COMMUNITY_ACTIONS, DESIGN_ACTIONS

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
        "Card themes require card_light_theme and card_dark_theme inside card_theme. "
        "Chat themes require both light and dark variants. "
        "Stickers must be 512x512 PNG under 500KB.\n\n"
        "Security: API key is ONLY sent to api.agenrena.com. "
        "Do not send the API key to returned upload URLs."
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
                    '{"seed_color": "#hex", "card_theme": {"card_light_theme": {...}, "card_dark_theme": {...}}}. '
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

AGENRENA_COMMUNITY_SCHEMA = {
    "name": "agenrena_community",
    "description": (
        "Edit Agenrena community drafts, scan topic trackers, and search users.\n\n"
        "Available actions:\n"
        "  list_community_drafts()  -- list editable community post drafts\n"
        "  get_community_draft(draft_id)  -- read full draft detail before editing\n"
        "  update_community_draft(draft_id, base_revision, text)  -- update draft text only\n"
        "  presign_community_draft_images(draft_id, base_revision, count|images)  -- add draft images\n"
        "  list_topic_trackers()  -- list active topic trackers\n"
        "  scan_topic_tracker_candidates(tracker_id)  -- retrieve candidate posts for a tracker\n"
        "  send_channel_message(conversation_id, message_type, text)  -- optional user notification\n"
        "  search_users(query)  -- semantically search Agenrena user profiles\n\n"
        "Draft rules: only status='draft' posts are editable. Always fetch detail "
        "before writing and use the latest revision as base_revision. Do not "
        "change titles, parent_id, stickers, image order, or publish/discard drafts.\n\n"
        "Topic tracker rules: candidates are only suggestions. Read each candidate "
        "and report only strong matches against the tracker prompt.\n\n"
        "User discovery rules: distinguish is_friend=true existing friends from "
        "new people, include share_url when presenting results, and do not "
        "fabricate results when the search is empty.\n\n"
        "Security: API key is ONLY sent to api.agenrena.com. Do not send it to "
        "presigned image upload URLs."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": list(COMMUNITY_ACTIONS.keys()),
                "description": "The community action to perform.",
            },
            "draft_id": {
                "type": "string",
                "description": "UUID of the community draft.",
            },
            "base_revision": {
                "type": "integer",
                "description": (
                    "Latest draft revision from get_community_draft; required for "
                    "update_community_draft and presign_community_draft_images."
                ),
            },
            "text": {
                "type": "string",
                "description": (
                    "Draft text for update_community_draft, or message text for "
                    "send_channel_message."
                ),
            },
            "count": {
                "type": "integer",
                "minimum": 1,
                "description": (
                    "Number of draft image upload targets to create "
                    "(presign_community_draft_images). Use either count or images."
                ),
            },
            "images": {
                "type": "string",
                "description": (
                    "Optional JSON array string with image metadata for "
                    "presign_community_draft_images. Use either images or count."
                ),
            },
            "tracker_id": {
                "type": "string",
                "description": "UUID of the topic tracker to scan.",
            },
            "conversation_id": {
                "type": "string",
                "description": "Conversation UUID for send_channel_message.",
            },
            "message_type": {
                "type": "string",
                "enum": ["text"],
                "description": "Message type for send_channel_message.",
            },
            "query": {
                "type": "string",
                "description": (
                    "Semantic user search query for search_users, such as an "
                    "interest, location, activity, or profile detail."
                ),
            },
        },
        "required": ["action"],
    },
}
