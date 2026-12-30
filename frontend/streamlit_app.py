
import streamlit as st
import uuid
from pathlib import Path

from database.db import create_tables

from frontend.components.sidebar import render_sidebar
from frontend.components.dashboard_ui import dashboard_ui
from frontend.components.patients_ui import patient_management
from frontend.components.doctors_ui import doctor_management
from frontend.components.appointments_ui import appointments_management
from frontend.components.chat_ui import render_chat


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Smart Hospital",
    page_icon="🏥",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

def load_custom_css():

    css_path = (
        Path(__file__).resolve().parents[1]
        / "assets"
        / "styles"
        / "style.css"
    )

    if css_path.exists():

        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    else:
        st.warning(f"CSS file not found: {css_path}")


load_custom_css()


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

create_tables()


# --------------------------------------------------
# SESSION INITIALIZATION
# --------------------------------------------------

if "session_id" not in st.session_state:

    st.session_state.session_id = str(uuid.uuid4())


if "chat_history" not in st.session_state:

    st.session_state.chat_history = []


if "department_suggestion" not in st.session_state:

    st.session_state.department_suggestion = None


if "department_suggestion_checked" not in st.session_state:

    st.session_state.department_suggestion_checked = False


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

page, language = render_sidebar()


# --------------------------------------------------
# PAGE ROUTING
# --------------------------------------------------

if page == "Dashboard":

    dashboard_ui()


elif page == "Patient Management":

    patient_management()


elif page == "Doctor Management":

    doctor_management()


elif page == "Appointments":

    appointments_management()


elif page == "AI Chat":

    render_chat(
        st.session_state.session_id,
        st.session_state.chat_history,
        language
    )


elif page == "About":

    st.title("About AI Smart Hospital")

    st.write("""
    AI Smart Hospital is a hospital administration demo
    powered by Artificial Intelligence.

    Main Modules:

    - Patient Management
    - Doctor Management
    - Appointment Management
    - AI Patient Assistant
    - Chat History
    - Hospital Dashboard

    Technologies:

    - Python
    - Streamlit
    - SQLite
    - Ollama
    """)

    st.warning(
        "AI output is informational only. It is not a medical "
        "diagnosis or a replacement for qualified healthcare professionals."
    )


    st.markdown("---")

    st.subheader("📞 Technical Support")

    st.write("""
    If you encounter any technical errors,
    bugs, or issues while using this project,
    please contact the developer.
    """)

    st.info("""
    **Contact Person:** Kuberan

    **Role:** Project Developer

    **Mail:** iamkuberan0304@gmail.com

    **Support:** Project Technical Issues
    """)

else:

    st.error("Page not found.")
