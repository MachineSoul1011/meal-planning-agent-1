"""
Streamlit chatbot interface for the Smart Meal Planning Assistant.

Run with:
    streamlit run meal_planning_agent/streamlit_app.py
"""

from __future__ import annotations
import sys
import os
import uuid
from pathlib import Path
from typing import Dict, List

import streamlit as st
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from meal_planning_agent.service import run_meal_planner_sync


def _load_environment() -> None:
    """Load environment variables from a local .env if present."""
    base_dir = Path(__file__).parent
    env_path = base_dir / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path, override=False)
    else:
        load_dotenv(override=False)


def _init_session_state() -> None:
    """Initialize Streamlit session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history: List[Dict[str, str]] = []

    if "session_id" not in st.session_state:
        st.session_state.session_id = f"streamlit_{uuid.uuid4().hex[:8]}"

    if "user_id" not in st.session_state:
        st.session_state.user_id = "streamlit_user"


def main() -> None:
    _load_environment()
    _init_session_state()

    st.set_page_config(
        page_title="Smart Meal Planning Assistant",
        page_icon="🥗",
        layout="wide",
    )

    st.title("🥗 Smart Meal Planning Assistant")
    st.caption(
        "Powered by Google's Agent Development Kit — ask for meal plans, "
        "recipe ideas, and organized shopping lists."
    )

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error(
            "Missing `GOOGLE_API_KEY`. Please set it in your environment or .env file "
            "before using the assistant."
        )

    with st.sidebar:
        st.header("How to use")
        st.markdown(
            "- Describe your dietary preferences, cuisines, or time period.\n"
            "- Example: *\"Plan meals for next week. I'm vegetarian and love Italian food.\"*\n"
            "- The agent will remember this session while the app stays open."
        )
        if st.button("Clear conversation"):
            st.session_state.chat_history = []
            st.rerun()

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input("Describe the meal plan you'd like to generate")
    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Crafting your meal plan..."):
                result = run_meal_planner_sync(
                    user_prompt,
                    user_id=st.session_state.user_id,
                    session_id=st.session_state.session_id,
                )

            if result.get("success"):
                assistant_text = result.get("full_response") or "I couldn't generate a response."
                st.markdown(assistant_text)
            else:
                assistant_text = (
                    "⚠️ I ran into a problem while generating your meal plan. "
                    f"Details: {result.get('error', 'Unknown error')}."
                )
                st.error(assistant_text)

            st.session_state.chat_history.append(
                {"role": "assistant", "content": assistant_text}
            )


if __name__ == "__main__":
    main()


