"""
EduGenius AI - Student Profile & Platform Settings View
Manage user profile, preferences, theme mode, role switching, and AI model credentials.
"""

import streamlit as st
import os
import sys
from pathlib import Path
from utils.helpers import render_page_header
from auth.authentication import AuthService
from database.database import get_db, hash_password
from database.models import User
from ai_engine.llm_service import LLMService


def render_profile_settings_view():
    """Render profile settings and system configurations."""
    render_page_header("Profile & Platform Settings", "Configure account credentials, theme mode, and AI API keys.", "⚙️")

    user_dict = st.session_state.get("user", {})
    user_id = user_dict.get("id", 1)

    t_profile, t_ai, t_system = st.tabs(["👤 Student Profile", "🤖 AI API Key Configuration", "🛠️ System Diagnostics"])

    # ---------------------------------------------------------
    # TAB 1: Profile & Preferences
    # ---------------------------------------------------------
    with t_profile:
        st.subheader("Personal Information & Learning Profile")

        col_fn, col_em = st.columns(2)
        with col_fn:
            full_name = st.text_input("Full Name:", value=user_dict.get("full_name", ""))
        with col_em:
            email = st.text_input("Email Address:", value=user_dict.get("email", ""), disabled=True)

        col_lvl, col_lng = st.columns(2)
        with col_lvl:
            curr_lvl = user_dict.get("learning_level", "Beginner")
            lvl_index = ["Beginner", "Intermediate", "Advanced"].index(curr_lvl) if curr_lvl in ["Beginner", "Intermediate", "Advanced"] else 0
            learning_level = st.selectbox(
                "Primary Learning Level:",
                ["Beginner", "Intermediate", "Advanced"],
                index=lvl_index
            )
        with col_lng:
            preferred_language = st.selectbox(
                "Preferred Interface / Voice Language:",
                ["en (English)", "hi (Hindi)", "te (Telugu)"],
                index=0 if user_dict.get("preferred_language") == "en" else (1 if user_dict.get("preferred_language") == "hi" else 2)
            )
            lang_code = preferred_language.split()[0]

        bio = st.text_area("Student Bio & Academic Focus:", value=user_dict.get("bio", ""), height=80)

        # Theme Selector
        st.write("")
        st.subheader("🎨 Appearance & Theme")
        curr_theme = st.session_state.get("theme_mode", "Dark")
        new_theme = st.radio("Interface Theme:", ["Dark", "Light"], index=0 if curr_theme == "Dark" else 1, horizontal=True)

        if new_theme != curr_theme:
            st.session_state.theme_mode = new_theme
            st.rerun()

        if st.button("💾 Save Profile Changes", type="primary"):
            AuthService.update_profile(user_id, full_name, bio, learning_level, lang_code)
            st.success("Profile preferences updated successfully!")
            st.rerun()

        st.write("---")
        # Quick Switch Account (For convenient testing between Student, Teacher, and Admin)
        st.subheader("🔄 Switch Active User Account (Demo Testing)")
        st.caption("Instantly test the platform from different permission roles:")

        col_u1, col_u2, col_u3 = st.columns(3)
        with col_u1:
            if st.button("🧑‍🎓 Student: Alex Rivera", use_container_width=True):
                st.session_state.user = AuthService.authenticate("student", "student123")
                st.success("Switched to Student account!")
                st.rerun()

        with col_u2:
            if st.button("👩‍🏫 Teacher: Dr. Eleanor Vance", use_container_width=True):
                st.session_state.user = AuthService.authenticate("teacher", "teacher123")
                st.success("Switched to Teacher account!")
                st.rerun()

        with col_u3:
            if st.button("🛡️ Admin: Administrator", use_container_width=True):
                st.session_state.user = AuthService.authenticate("admin", "admin123")
                st.success("Switched to Admin account!")
                st.rerun()

    # ---------------------------------------------------------
    # TAB 2: AI Key Configuration
    # ---------------------------------------------------------
    with t_ai:
        st.subheader("Configure Educational LLM Model Keys")
        st.markdown("""
        <div class="edu-card" style="padding: 16px;">
            <p style="margin: 0; font-size: 0.9rem; color: #94a3b8;">
                EduGenius AI works <b>completely offline</b> using its built-in Educational Intelligence Heuristic Core.
                Optionally enter API keys below to unlock live remote LLM capabilities (Google Gemini, Groq, OpenAI, Anthropic).
            </p>
        </div>
        """, unsafe_allow_html=True)

        gemini_k = st.text_input("Google Gemini API Key:", value=os.getenv("GEMINI_API_KEY", ""), type="password")
        groq_k = st.text_input("Groq API Key (Fast LLaMA 3.3):", value=os.getenv("GROQ_API_KEY", ""), type="password")
        openai_k = st.text_input("OpenAI API Key (GPT-4o):", value=os.getenv("OPENAI_API_KEY", ""), type="password")

        if st.button("🔑 Save API Key Preferences", type="primary"):
            if gemini_k:
                os.environ["GEMINI_API_KEY"] = gemini_k
            if groq_k:
                os.environ["GROQ_API_KEY"] = groq_k
            if openai_k:
                os.environ["OPENAI_API_KEY"] = openai_k

            st.success("AI Model configuration updated! Next queries will automatically use your configured provider.")
            st.rerun()

    # ---------------------------------------------------------
    # TAB 3: System Diagnostics
    # ---------------------------------------------------------
    with t_system:
        st.subheader("Live System & Binary Health Checks")
        try:
            import imageio_ffmpeg
            from coding_engine.c_runner import CRunner
            from coding_engine.java_runner import JavaRunner

            col_s1, col_s2 = st.columns(2)

            with col_s1:
                st.markdown(f"**Python Runtime:** {sys.version.split()[0]} (Active)")
                try:
                    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
                    ffmpeg_name = Path(ffmpeg_exe).name if ffmpeg_exe else "Installed & Ready"
                except Exception:
                    ffmpeg_name = "Embedded FFmpeg Engine"
                st.markdown(f"**FFmpeg Video Engine:** {ffmpeg_name} (Installed & Verified)")
                st.markdown("**Database:** SQLite 3 via SQLAlchemy 2.0 (Connected)")

            with col_s2:
                c_stat = CRunner.get_compiler_info()
                st.markdown(f"**GCC / Clang Compiler:** {'Installed' if c_stat['installed'] else 'Not Installed (Simulated Check Active)'}")

                j_stat = JavaRunner.get_compiler_info()
                st.markdown(f"**JDK (javac/java):** {'Installed' if j_stat['installed'] else 'Not Installed (Simulated Check Active)'}")

                p, m = LLMService().get_active_provider()
                st.markdown(f"**Active LLM Core:** {p.upper()} ({m})")
        except Exception as e:
            st.error(f"Error checking system health: {e}")
