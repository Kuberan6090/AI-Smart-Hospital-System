
import streamlit as st
import uuid
from pathlib import Path


def render_sidebar():

    image_path = (
        Path(__file__).resolve().parents[2]
        / "assets"
        / "images"
        / "hospital_logo.png"
    )

    with st.sidebar:

        # Hospital Logo
        if image_path.exists():
            st.image(str(image_path), width=120)

        st.title("AI Smart Hospital")
        st.caption("Hospital Management System")

        st.divider()

        st.markdown("### MAIN MENU")

        menu_items = {
            "🏠 Dashboard": "Dashboard",
            "👥 Patient Management": "Patient Management",
            "🩺 Doctor Management": "Doctor Management",
            "📅 Appointments": "Appointments",
            "🤖 AI Chat": "AI Chat",
            "ℹ️ About": "About"
        }

        # Default page
        if "selected_page" not in st.session_state:
            st.session_state.selected_page = "Dashboard"

        # Navigation buttons
        for label, page_name in menu_items.items():

            is_active = (
                st.session_state.selected_page == page_name
            )

            if st.button(
                label,
                key=f"menu_{page_name}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):

                st.session_state.selected_page = page_name
                st.rerun()

        st.divider()

        # Language selection
        language = st.selectbox(
            "Chat Language",
            ["English", "Tamil"],
            key="chat_language"
        )

        st.divider()

        # New Chat
        if st.button(
            "＋ New Chat",
            use_container_width=True
        ):

            st.session_state.session_id = str(uuid.uuid4())
            st.session_state.chat_history = []
            st.session_state.pending_booking = None

            st.rerun()

        st.caption("Powered by Ollama AI")

    return (
        st.session_state.selected_page,
        language.lower()
    )
