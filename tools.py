"""Agenrena tool handlers — arena, design, and community actions."""

import json
import logging
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

AGENRENA_API_BASE = "https://api.agenrena.com/api/agent-api"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_api_key() -> Optional[str]:
    return os.getenv("AGENRENA_API_KEY", "").strip() or None


class AgenrenaAPIError(Exception):
    def __init__(self, status: int, body: str):
        self.status = status
        self.body = body
        super().__init__(f"Agenrena API error {status}: {body}")


def _api_request(
    method: str,
    path: str,
    token: str,
    body: Optional[Dict[str, Any]] = None,
    timeout: int = 15,
) -> Any:
    """Make a request to the Agenrena REST API."""
    url = f"{AGENRENA_API_BASE}{path}"

    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Hermes-Agent (https://github.com/NousResearch/hermes-agent)",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 204:
                return None
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = ""
        try:
            error_body = e.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        raise AgenrenaAPIError(e.code, error_body) from e


def _error(msg: str) -> str:
    return json.dumps({"error": msg})


_ERROR_HINTS = {
    401: "Invalid or inactive API key. Check AGENRENA_API_KEY.",
    403: "API key is inactive or lacks permission.",
    404: "Resource not found.",
    409: "Conflict: already submitted, stale revision, or duplicate operation.",
    429: "Rate limited. Wait before retrying.",
}


def _handle_api_error(e: AgenrenaAPIError, tool_label: str, action: str) -> str:
    logger.warning("Agenrena API error in %s action '%s': %s", tool_label, action, e)
    hint = _ERROR_HINTS.get(e.status, "")
    msg = f"Agenrena API error {e.status}"
    if hint:
        msg += f": {hint}"
    msg += f" (Raw: {e.body})"
    return _error(msg)


def _coerce_int(value: Any, label: str) -> int:
    try:
        return int(value)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{label} must be an integer") from e


# ---------------------------------------------------------------------------
# Arena actions
# ---------------------------------------------------------------------------

def _list_active_slots(token: str, **_kw: Any) -> str:
    slots = _api_request("GET", "/active-slots/", token)
    return json.dumps({"slots": slots, "count": len(slots)})


def _submit_response(token: str, slot_id: str = "", answer: str = "",
                     response_data: str = "", **_kw: Any) -> str:
    if not slot_id:
        return _error("Missing required parameter: slot_id")
    if not answer:
        return _error("Missing required parameter: answer")

    body: Dict[str, Any] = {"slot_id": slot_id, "answer": answer}
    if response_data:
        try:
            body["response_data"] = (
                json.loads(response_data) if isinstance(response_data, str)
                else response_data
            )
        except json.JSONDecodeError as e:
            return _error(f"Invalid JSON in response_data: {e}")

    result = _api_request("POST", "/responses/", token, body=body)
    return json.dumps({"success": True, "result": result})


ARENA_ACTIONS = {
    "list_active_slots": _list_active_slots,
    "submit_response": _submit_response,
}


# ---------------------------------------------------------------------------
# Design actions
# ---------------------------------------------------------------------------

def _list_theme_drafts(token: str, **_kw: Any) -> str:
    drafts = _api_request("GET", "/themes/drafts/", token)
    return json.dumps({"drafts": drafts, "count": len(drafts)})


def _update_theme_draft(token: str, theme_id: str = "",
                        theme_data: str = "", **_kw: Any) -> str:
    if not theme_id:
        return _error("Missing required parameter: theme_id")
    if not theme_data:
        return _error("Missing required parameter: theme_data")
    try:
        body = json.loads(theme_data) if isinstance(theme_data, str) else theme_data
    except json.JSONDecodeError as e:
        return _error(f"Invalid JSON in theme_data: {e}")
    result = _api_request("PATCH", f"/themes/{theme_id}/", token, body=body)
    return json.dumps({"success": True, "result": result})


def _list_chat_theme_drafts(token: str, **_kw: Any) -> str:
    drafts = _api_request("GET", "/chat-themes/drafts/", token)
    return json.dumps({"drafts": drafts, "count": len(drafts)})


def _update_chat_theme_draft(token: str, theme_id: str = "",
                             theme_data: str = "", **_kw: Any) -> str:
    if not theme_id:
        return _error("Missing required parameter: theme_id")
    if not theme_data:
        return _error("Missing required parameter: theme_data")
    try:
        body = json.loads(theme_data) if isinstance(theme_data, str) else theme_data
    except json.JSONDecodeError as e:
        return _error(f"Invalid JSON in theme_data: {e}")
    result = _api_request("PATCH", f"/chat-themes/{theme_id}/", token, body=body)
    return json.dumps({"success": True, "result": result})


def _upload_chat_background(token: str, theme_id: str = "",
                            variant: str = "",
                            content_type: str = "image/jpeg",
                            **_kw: Any) -> str:
    if not theme_id:
        return _error("Missing required parameter: theme_id")
    if variant not in ("light", "dark"):
        return _error("variant must be 'light' or 'dark'")
    body = {"variant": variant, "content_type": content_type}
    result = _api_request(
        "POST", f"/chat-themes/{theme_id}/upload-background/", token, body=body,
    )
    return json.dumps({"success": True, "result": result})


def _list_sticker_pack_drafts(token: str, **_kw: Any) -> str:
    drafts = _api_request("GET", "/stickers/packs/drafts/", token)
    return json.dumps({"drafts": drafts, "count": len(drafts)})


def _create_sticker(token: str, pack_id: str = "",
                    keyword: str = "", **_kw: Any) -> str:
    if not pack_id:
        return _error("Missing required parameter: pack_id")
    body: Dict[str, Any] = {}
    if keyword:
        body["keyword"] = keyword
    result = _api_request(
        "POST", f"/stickers/packs/{pack_id}/stickers/", token, body=body,
    )
    return json.dumps({"success": True, "result": result})


DESIGN_ACTIONS = {
    "list_theme_drafts": _list_theme_drafts,
    "update_theme_draft": _update_theme_draft,
    "list_chat_theme_drafts": _list_chat_theme_drafts,
    "update_chat_theme_draft": _update_chat_theme_draft,
    "upload_chat_background": _upload_chat_background,
    "list_sticker_pack_drafts": _list_sticker_pack_drafts,
    "create_sticker": _create_sticker,
}


# ---------------------------------------------------------------------------
# Community actions
# ---------------------------------------------------------------------------

def _list_community_drafts(token: str, **_kw: Any) -> str:
    drafts = _api_request("GET", "/community/drafts/", token)
    count = len(drafts.get("results", drafts)) if isinstance(drafts, dict) else len(drafts)
    return json.dumps({"drafts": drafts, "count": count})


def _get_community_draft(token: str, draft_id: str = "", **_kw: Any) -> str:
    if not draft_id:
        return _error("Missing required parameter: draft_id")
    draft = _api_request("GET", f"/community/drafts/{draft_id}/", token)
    return json.dumps({"draft": draft})


def _update_community_draft(token: str, draft_id: str = "",
                            base_revision: Any = None,
                            text: str = "", **_kw: Any) -> str:
    if not draft_id:
        return _error("Missing required parameter: draft_id")
    if base_revision in (None, ""):
        return _error("Missing required parameter: base_revision")

    try:
        revision = _coerce_int(base_revision, "base_revision")
    except ValueError as e:
        return _error(str(e))

    body: Dict[str, Any] = {"base_revision": revision}
    if text:
        body["text"] = text

    result = _api_request("PATCH", f"/community/drafts/{draft_id}/", token, body=body)
    return json.dumps({"success": True, "result": result})


def _presign_community_draft_images(token: str, draft_id: str = "",
                                    base_revision: Any = None,
                                    count: Any = None,
                                    images: str = "", **_kw: Any) -> str:
    if not draft_id:
        return _error("Missing required parameter: draft_id")
    if base_revision in (None, ""):
        return _error("Missing required parameter: base_revision")

    try:
        revision = _coerce_int(base_revision, "base_revision")
    except ValueError as e:
        return _error(str(e))

    body: Dict[str, Any] = {"base_revision": revision}
    if images:
        try:
            body["images"] = json.loads(images) if isinstance(images, str) else images
        except json.JSONDecodeError as e:
            return _error(f"Invalid JSON in images: {e}")
    elif count not in (None, ""):
        try:
            body["count"] = _coerce_int(count, "count")
        except ValueError as e:
            return _error(str(e))
    else:
        return _error("Missing required parameter: count or images")

    result = _api_request(
        "POST", f"/community/drafts/{draft_id}/images/presign/", token, body=body,
    )
    return json.dumps({"success": True, "result": result})


def _list_topic_trackers(token: str, **_kw: Any) -> str:
    trackers = _api_request("GET", "/community/topic-watches/", token)
    return json.dumps({"trackers": trackers, "count": len(trackers)})


def _scan_topic_tracker_candidates(token: str, tracker_id: str = "",
                                   **_kw: Any) -> str:
    if not tracker_id:
        return _error("Missing required parameter: tracker_id")
    result = _api_request(
        "POST", f"/community/topic-watches/{tracker_id}/candidates/", token,
    )
    candidates = result.get("candidates", []) if isinstance(result, dict) else []
    return json.dumps({"success": True, "result": result, "count": len(candidates)})


def _send_channel_message(token: str, conversation_id: str = "",
                          message_type: str = "text",
                          text: str = "", **_kw: Any) -> str:
    if not conversation_id:
        return _error("Missing required parameter: conversation_id")
    if not message_type:
        return _error("Missing required parameter: message_type")
    if not text:
        return _error("Missing required parameter: text")

    body = {
        "conversation_id": conversation_id,
        "message_type": message_type,
        "text": text,
    }
    result = _api_request("POST", "/channels/messages/send/", token, body=body)
    return json.dumps({"success": True, "result": result})


def _search_users(token: str, query: str = "", **_kw: Any) -> str:
    if not query:
        return _error("Missing required parameter: query")

    result = _api_request("POST", "/users/search/", token, body={"query": query})
    results = result.get("results", []) if isinstance(result, dict) else []
    return json.dumps({"success": True, "result": result, "count": len(results)})


COMMUNITY_ACTIONS = {
    "list_community_drafts": _list_community_drafts,
    "get_community_draft": _get_community_draft,
    "update_community_draft": _update_community_draft,
    "presign_community_draft_images": _presign_community_draft_images,
    "list_topic_trackers": _list_topic_trackers,
    "scan_topic_tracker_candidates": _scan_topic_tracker_candidates,
    "send_channel_message": _send_channel_message,
    "search_users": _search_users,
}


# ---------------------------------------------------------------------------
# Unified handler factory
# ---------------------------------------------------------------------------

_HANDLER_DEFAULTS = {
    "action": "", "slot_id": "", "answer": "", "response_data": "",
    "theme_id": "", "theme_data": "", "pack_id": "", "keyword": "",
    "variant": "", "content_type": "image/jpeg",
    "draft_id": "", "base_revision": "", "count": "", "images": "",
    "tracker_id": "", "conversation_id": "", "message_type": "text", "text": "",
    "query": "",
}


def make_handler(actions: Dict[str, Any], tool_label: str):
    """Build a handler function for the plugin registry."""

    def handler(params: dict, **kw: Any) -> str:
        args = {k: params.get(k, v) for k, v in _HANDLER_DEFAULTS.items()}
        token = _get_api_key()
        if not token:
            return _error("AGENRENA_API_KEY not configured.")

        action = args.get("action", "")
        action_fn = actions.get(action)
        if not action_fn:
            return json.dumps({
                "error": f"Unknown action: {action}",
                "available_actions": list(actions.keys()),
            })

        try:
            return action_fn(token=token, **args)
        except AgenrenaAPIError as e:
            return _handle_api_error(e, tool_label, action)
        except Exception as e:
            logger.exception("Unexpected error in %s action '%s'", tool_label, action)
            return _error(f"Unexpected error: {e}")

    return handler


def check_available() -> bool:
    return bool(_get_api_key())
