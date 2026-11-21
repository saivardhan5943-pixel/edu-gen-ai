# ==============================================================================
# EDUGENIUS AI – INTELLIGENT PERSONALIZED LEARNING & AI VIDEO GENERATION PLATFORM
# Main Streamlit Application Router & Executive Orchestrator
# ==============================================================================

import streamlit as st
from pathlib import Path
import os
import sys

# Add workspace directory to python system path for clean imports
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Core imports
from config.settings import APP_NAME, APP_TAGLINE, APP_VERSION
from database.database import init_db, get_db
from database.models import User
from auth.authentication import init_session, AuthService
from utils.helpers import apply_custom_theme

# Import all view modules
from views.home_view import render_home_view
from views.courses_view import render_courses_view
from views.ai_tutor_view import render_ai_tutor_view
from views.question_paper_analyzer_view import render_question_paper_analyzer_view
from views.handwritten_notes_view import render_handwritten_notes_view
from views.smart_video_revision_view import render_smart_video_revision_view
from views.video_generator_view import render_video_generator_view
from views.document_analyzer_view import render_document_analyzer_view
from views.doubt_solver_view import render_doubt_solver_view
from views.quiz_view import render_quiz_view
from views.learning_path_view import render_learning_path_view
from views.coding_lab_view import render_coding_lab_view
from views.notes_generator_view import render_notes_generator_view
from views.mindmap_view import render_mindmap_view
from views.voice_learning_view import render_voice_learning_view
from views.exam_prep_view import render_exam_prep_view
from views.progress_view import render_progress_view
from views.achievements_view import render_achievements_view
from views.profile_settings_view import render_profile_settings_view
from views.teacher_dashboard_view import render_teacher_dashboard_view

# Streamlit Page Setup
st.set_page_config(
    page_title=f"{APP_NAME} - Personalized Learning & AI Video Generation",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Ensure Database Tables and Seed Data are Initialized
init_db()

# Initialize Session State
init_session()

# Apply Theme & Responsive CSS
apply_custom_theme()

# ==============================================================================
# SIDEBAR NAVIGATION
# ==============================================================================
with st.sidebar:
    # Branding
    st.markdown(f"""
    <div style="padding: 10px 0 16px 0; border-bottom: 1px solid #243247; margin-bottom: 16px;">
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="font-size: 2.2rem;">✨</div>
            <div>
                <h2 style="margin: 0; font-size: 1.4rem; font-weight: 800; color: #38bdf8;">{APP_NAME}</h2>
                <span style="font-size: 0.72rem; color: #94a3b8; letter-spacing: 0.05em; text-transform: uppercase;">AI Learning & Video Lab</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Theme Mode Quick Selector (Instant Light / Dark Mode option)
    curr_theme = st.session_state.get("theme_mode", "Dark")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        if st.button("🌙 Dark", type="primary" if curr_theme == "Dark" else "secondary", use_container_width=True, key="btn_theme_dark"):
            st.session_state.theme_mode = "Dark"
            st.rerun()
    with col_t2:
        if st.button("☀️ Light", type="primary" if curr_theme == "Light" else "secondary", use_container_width=True, key="btn_theme_light"):
            st.session_state.theme_mode = "Light"
            st.rerun()

    st.write("")

    # Active User Profile Card (Theme Aware)
    user = st.session_state.get("user", {})
    user_card_bg = "rgba(30, 41, 59, 0.7)" if curr_theme == "Dark" else "#f1f5f9"
    user_card_border = "#334155" if curr_theme == "Dark" else "#cbd5e1"
    user_card_name_color = "#f8fafc" if curr_theme == "Dark" else "#000000"

    st.markdown(f"""
    <div style="background: {user_card_bg}; border: 1.5px solid {user_card_border}; border-radius: 10px; padding: 12px; margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <div style="font-weight: 700; font-size: 0.95rem; color: {user_card_name_color};">{user.get('full_name', 'Student')}</div>
                <div style="color: #0284c7; font-size: 0.78rem; font-weight: 600; text-transform: capitalize;">Role: {user.get('role', 'student')} • {user.get('learning_level', 'Beginner')}</div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 0.9rem; font-weight: 700; color: #f59e0b;">🔥 {user.get('current_streak', 1)}d</div>
                <div style="font-size: 0.75rem; color: #10b981; font-weight: 700;">⭐ {user.get('total_points', 0)} XP</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Comprehensive Navigation Sections (16 Canonical + 4 Faculty Enhancement Modules)
    NAV_SECTIONS = [
        ("Home", "🏠 Home"),
        ("My Courses", "📘 My Courses"),
        ("AI Personal Tutor", "🤖 AI Personal Tutor"),
        ("Previous Question Paper Analyzer", "📊 Question Paper Analyzer"),
        ("Handwritten Notes Intelligence", "✍️ Handwritten Notes"),
        ("Smart Video Revision", "🎞️ Smart Video Revision"),
        ("Segment-Based Quiz Generator", "🎯 Segment Quiz Generator"),
        ("AI Video Generator", "🎬 AI Video Generator"),
        ("Study Material Analyzer", "📄 Study Material Analyzer"),
        ("AI Doubt Solver", "💡 AI Doubt Solver"),
        ("Quiz and Assessments", "🎯 Quiz and Assessments"),
        ("Personalized Learning Path", "🗺️ Personalized Learning Path"),
        ("Programming Learning Lab", "💻 Programming Learning Lab"),
        ("AI Notes Generator", "📝 AI Notes Generator"),
        ("Mind Map Generator", "🧠 Mind Map Generator"),
        ("Voice Learning", "🎙️ Voice Learning"),
        ("Exam Preparation", "📑 Exam Preparation"),
        ("My Progress", "📈 My Progress"),
        ("Achievements", "🏆 Achievements"),
        ("Profile and Settings", "⚙️ Profile and Settings"),
        ("Teacher Dashboard", "👩‍🏫 Teacher Dashboard")
    ]

    nav_keys = [k for k, _ in NAV_SECTIONS]
    nav_labels = [label for _, label in NAV_SECTIONS]

    # Resolve current page index safely
    curr_page = st.session_state.get("current_page", "Home")
    if curr_page not in nav_keys:
        curr_page = "Home"
        st.session_state.current_page = "Home"

    selected_idx = nav_keys.index(curr_page)

    chosen_label = st.radio(
        "Navigation Menu:",
        nav_labels,
        index=selected_idx,
        label_visibility="collapsed"
    )

    # Detect user page change via sidebar
    new_page = nav_keys[nav_labels.index(chosen_label)]
    if new_page != st.session_state.current_page:
        st.session_state.current_page = new_page
        st.rerun()

    # Footer
    st.markdown("""---""")
    st.markdown(f"""
    <div style="font-size: 0.75rem; color: #64748b; text-align: center;">
        EduGenius AI v{APP_VERSION}<br>
        Python 3.13 • Streamlit • SQLite • FFmpeg
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# MAIN PAGE ROUTER
# ==============================================================================
current_page = st.session_state.get("current_page", "Home")

if current_page == "Home":
    render_home_view()
elif current_page == "My Courses":
    render_courses_view()
elif current_page == "AI Personal Tutor":
    render_ai_tutor_view()
elif current_page == "Previous Question Paper Analyzer":
    render_question_paper_analyzer_view()
elif current_page == "Handwritten Notes Intelligence":
    render_handwritten_notes_view()
elif current_page == "Smart Video Revision":
    render_smart_video_revision_view()
elif current_page == "Segment-Based Quiz Generator":
    render_smart_video_revision_view()
elif current_page == "AI Video Generator":
    render_video_generator_view()
elif current_page == "Study Material Analyzer":
    render_document_analyzer_view()
elif current_page == "AI Doubt Solver":
    render_doubt_solver_view()
elif current_page == "Quiz and Assessments":
    render_quiz_view()
elif current_page == "Personalized Learning Path":
    render_learning_path_view()
elif current_page == "Programming Learning Lab":
    render_coding_lab_view()
elif current_page == "AI Notes Generator":
    render_notes_generator_view()
elif current_page == "Mind Map Generator":
    render_mindmap_view()
elif current_page == "Voice Learning":
    render_voice_learning_view()
elif current_page == "Exam Preparation":
    render_exam_prep_view()
elif current_page == "My Progress":
    render_progress_view()
elif current_page == "Achievements":
    render_achievements_view()
elif current_page == "Profile and Settings":
    render_profile_settings_view()
elif current_page == "Teacher Dashboard":
    render_teacher_dashboard_view()
else:
    render_home_view()
