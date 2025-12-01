"""
Helper utilities for interacting with the Smart Meal Planning Assistant.

This module exposes a coroutine that can be reused by CLI tools, Streamlit,
or any other interface that needs to obtain structured responses from the
Meal Planning agent without duplicating runner logic.
"""

from __future__ import annotations

import asyncio
import threading
import uuid
from typing import Any, Dict, List, Optional

from google.genai import types

from .agent import production_runner, session_service

APP_NAME = "meal_planning_app"


async def _ensure_session(user_id: str, session_id: str) -> None:
    """Create the session if it does not exist (idempotent)."""
    try:
        await session_service.create_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )
    except Exception:
        # Session may already exist; attempt to fetch to ensure validity.
        await session_service.get_session(
            app_name=APP_NAME, user_id=user_id, session_id=session_id
        )


def _extract_text_from_event(event) -> Optional[str]:
    """Convert an ADK event into plain text for display."""
    if not getattr(event, "content", None):
        return None

    parts = getattr(event.content, "parts", None)
    if not parts:
        return None

    text_chunks: List[str] = []
    for part in parts:
        text = getattr(part, "text", None)
        if text:
            text_chunks.append(text.strip())

    return "\n".join(chunk for chunk in text_chunks if chunk) or None


async def run_meal_planner(
    query: str,
    *,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Execute the meal planning workflow and return structured results.

    Args:
        query: Natural language meal planning request.
        user_id: Optional stable identifier for the user (defaults to "web_user").
        session_id: Optional session ID to reuse conversations (auto-generated if absent).

    Returns:
        Dict with success flag, aggregated text, raw text chunks, and metadata.
    """

    user_id = user_id or "web_user"
    session_id = session_id or f"session_{uuid.uuid4().hex[:8]}"

    await _ensure_session(user_id=user_id, session_id=session_id)

    query_content = types.Content(role="user", parts=[types.Part(text=query)])

    text_chunks: List[str] = []

    try:
        async for event in production_runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=query_content,
        ):
            chunk_text = _extract_text_from_event(event)
            if chunk_text:
                text_chunks.append(chunk_text)
    except Exception as exc:
        return {
            "success": False,
            "error": str(exc),
            "user_id": user_id,
            "session_id": session_id,
            "messages": text_chunks,
        }

    full_response = "\n\n".join(text_chunks).strip()

    return {
        "success": True,
        "messages": text_chunks,
        "full_response": full_response,
        "user_id": user_id,
        "session_id": session_id,
    }


def _start_background_loop() -> asyncio.AbstractEventLoop:
    """Create and start a persistent background event loop."""
    loop = asyncio.new_event_loop()

    def _run_loop():
        asyncio.set_event_loop(loop)
        loop.run_forever()

    thread = threading.Thread(target=_run_loop, name="meal-planner-loop", daemon=True)
    thread.start()
    return loop


_BACKGROUND_LOOP = _start_background_loop()


def run_meal_planner_sync(
    query: str,
    *,
    user_id: Optional[str] = None,
    session_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Synchronous helper that submits work to the background event loop.
    """

    future = asyncio.run_coroutine_threadsafe(
        run_meal_planner(query, user_id=user_id, session_id=session_id),
        _BACKGROUND_LOOP,
    )
    return future.result()


