"""
EduGenius AI - Home Dashboard View
Main landing and student command center.
"""

import streamlit as st
from utils.helpers import render_page_header
from analytics.student_analytics import StudentAnalytics
from ai_engine.llm_service import LLMService


def render_home_view():
    """Render the student home dashboard."""
    user = st.session_state.get("user", {})
    user_id = user.get("id", 1)

    # Hero Banner
    provider, model = LLMService().get_active_provider()
    provider_label = "⚡ Live API (" + provider.title() + ")" if provider != "offline_smart" else "🧠 EduGenius Core Engine (Offline Mode Active)"

    st.markdown(
        f"""
        <div class="edu-hero">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;">
                <div>
                    <span style="background: rgba(255,255,255,0.2); padding: 4px 14px; border-radius: 20px; font-size: 0.85rem; font-weight: 600;">
                        {provider_label}
                    </span>
                    <h1 style="margin: 12px 0 6px 0; font-size: 2.2rem; font-weight: 800;">
                        Welcome back, {user.get('full_name', 'Scholar')}! 🚀
                    </h1>
                    <p style="margin: 0; font-size: 1.05rem; opacity: 0.95; max-width: 650px;">
                        Ready to accelerate your learning? Generate animated educational videos, engage with your personal AI tutor, or conquer coding labs.
                    </p>
                </div>
                <div style="text-align: right; margin-top: 10px;">
                    <div style="font-size: 2.2rem; font-weight: 800;">🔥 {user.get('current_streak', 1)} Days</div>
                    <div style="font-size: 0.9rem; opacity: 0.85;">Current Learning Streak</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Metrics Strip
    metrics = StudentAnalytics.get_student_dashboard_metrics(user_id)
    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">⭐ {metrics.get('total_points', 0)}</div>
            <div class="metric-lbl">Total XP Points</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">📚 {metrics.get('lessons_completed_count', 0)}</div>
            <div class="metric-lbl">Lessons Completed</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">🎯 {metrics.get('average_accuracy', 0)}%</div>
            <div class="metric-lbl">Quiz Accuracy</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">⏱️ {metrics.get('total_study_minutes', 0)}m</div>
            <div class="metric-lbl">Study Time</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Quick Access Launchpad
    st.subheader("⚡ Quick Learning Launchpad")
    q1, q2, q3, q4 = st.columns(4)

    with q1:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">🎬</div>
            <h4 style="margin: 0 0 6px 0;">AI Video Lab</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Generate educational MP4 explainers with animations and narration.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Create Video ➔", key="btn_goto_video", use_container_width=True):
            st.session_state.current_page = "AI Video Generator"
            st.rerun()

    with q2:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">🤖</div>
            <h4 style="margin: 0 0 6px 0;">AI Personal Tutor</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Interactive step-by-step teaching in Beginner, Intermediate, or Advanced mode.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Tutor ➔", key="btn_goto_tutor", use_container_width=True):
            st.session_state.current_page = "AI Personal Tutor"
            st.rerun()

    with q3:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">💻</div>
            <h4 style="margin: 0 0 6px 0;">Coding Lab</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Write, run, and auto-explain Python, C, and Java in safe sandboxes.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Open Lab ➔", key="btn_goto_lab", use_container_width=True):
            st.session_state.current_page = "Programming Learning Lab"
            st.rerun()

    with q4:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">📄</div>
            <h4 style="margin: 0 0 6px 0;">Document RAG</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Upload PDFs, PPTs, or textbooks for grounded Q&A with exact page citations.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Analyze Docs ➔", key="btn_goto_docs", use_container_width=True):
            st.session_state.current_page = "Study Material Analyzer"
            st.rerun()

    # Second Row: Faculty Enhanced AI Modules
    q5, q6, q7, q8 = st.columns(4)

    with q5:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">📊</div>
            <h4 style="margin: 0 0 6px 0;">Paper Analyzer</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Upload past question papers to detect repeated topics, trends & mock exams.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Analyze Papers ➔", key="btn_goto_papers", use_container_width=True):
            st.session_state.current_page = "Previous Question Paper Analyzer"
            st.rerun()

    with q6:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">✍️</div>
            <h4 style="margin: 0 0 6px 0;">Handwritten Notes</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">OCR recognition for handwritten pages, digital notes, and RAG Q&A.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Digitize Notes ➔", key="btn_goto_handwritten", use_container_width=True):
            st.session_state.current_page = "Handwritten Notes Intelligence"
            st.rerun()

    with q7:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">🎞️</div>
            <h4 style="margin: 0 0 6px 0;">Smart Video Revision</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Select specific video timestamps for focused interval revision and transcripts.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Revise Video ➔", key="btn_goto_smart_vid", use_container_width=True):
            st.session_state.current_page = "Smart Video Revision"
            st.rerun()

    with q8:
        st.markdown("""
        <div class="edu-card" style="text-align: center; min-height: 175px; padding: 20px;">
            <div style="font-size: 2.2rem; margin-bottom: 8px;">🎯</div>
            <h4 style="margin: 0 0 6px 0;">Segment Quiz</h4>
            <p style="font-size: 0.88rem; margin-bottom: 12px; line-height: 1.5;">Take tests grounded strictly in a chosen video segment with automated grading.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Take Segment Quiz ➔", key="btn_goto_seg_quiz", use_container_width=True):
            st.session_state.current_page = "Segment-Based Quiz Generator"
            st.rerun()

    st.write("")
    # Two Column Layout: Recommended Path & Activity
    col_path, col_chart = st.columns([1, 1])

    with col_path:
        st.subheader("🎯 Recommended Next Step")
        from ai_engine.recommendation_engine import RecommendationEngine
        rec_data = RecommendationEngine.analyze_student_state(user_id, "Python")
        rec = rec_data["recommendation"]

        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">{rec['action'].upper()}</span>
            <h3 style="margin: 12px 0 6px 0; color: #0284c7;">{rec['topic']}</h3>
            <p style="font-size: 0.95rem; line-height: 1.6;">{rec['reason']}</p>
            <div style="margin-top: 16px;">
                <div style="display: flex; justify-content: space-between; font-size: 0.85rem; font-weight: 600; margin-bottom: 4px;">
                    <span>Curriculum Completion</span>
                    <span>{rec_data['progress_pct']}%</span>
                </div>
                <div style="background: {'#1e293b' if st.session_state.get('theme_mode') == 'Dark' else '#e2e8f0'}; height: 8px; border-radius: 4px; overflow: hidden;">
                    <div style="background: #0284c7; width: {rec_data['progress_pct']}%; height: 100%;"></div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        b1, b2 = st.columns(2)
        with b1:
            if st.button("Learn Topic with AI Tutor", key="btn_rec_tutor", use_container_width=True):
                st.session_state.tutor_topic_preset = rec["topic"]
                st.session_state.current_page = "AI Personal Tutor"
                st.rerun()
        with b2:
            if st.button("View Full Learning Path", key="btn_rec_path", use_container_width=True):
                st.session_state.current_page = "Personalized Learning Path"
                st.rerun()

    with col_chart:
        st.subheader("📈 Study Velocity")
        fig_weekly = StudentAnalytics.create_weekly_activity_chart(user_id)
        st.plotly_chart(fig_weekly, use_container_width=True)
