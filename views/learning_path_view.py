"""
EduGenius AI - Personalized Learning Path View
Adaptive curriculum roadmaps, mastery tracking, and next-topic recommendation engine.
"""

import streamlit as st
from utils.helpers import render_page_header
from ai_engine.recommendation_engine import RecommendationEngine


def render_learning_path_view():
    """Render the personalized learning roadmap and skill tree."""
    render_page_header("Personalized Learning Path", "AI-recommended study roadmaps customized to your current mastery and diagnostic accuracy.", "🗺️")

    user_id = st.session_state.get("user", {}).get("id", 1)

    # Subject Selector
    selected_subject = st.radio("Select Learning Curriculum:", ["Python", "C", "Java"], horizontal=True)

    path_data = RecommendationEngine.analyze_student_state(user_id, selected_subject, comprehensive=True)

    # Overview Progress Card
    st.markdown(f"""
    <div class="edu-card">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <span class="stat-badge">{selected_subject.upper()} ROADMAP</span>
                <h2 style="margin: 8px 0 4px 0;">Curriculum Mastery: {path_data['progress_pct']}%</h2>
                <p style="color: #94a3b8; margin: 0;">{path_data['completed_count']} of {path_data['total_topics']} core modules fully mastered.</p>
            </div>
            <div style="text-align: right;">
                <span class="pill-mastered" style="font-size: 0.9rem; padding: 6px 14px;">
                    {len(path_data['strong_topics'])} Strong Topics
                </span>
                <span class="pill-weak" style="font-size: 0.9rem; padding: 6px 14px; margin-left: 6px;">
                    {len(path_data['weak_topics'])} Revision Needs
                </span>
            </div>
        </div>
        <div style="margin-top: 16px; background: #1e293b; height: 10px; border-radius: 5px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, #38bdf8 0%, #10b981 100%); width: {path_data['progress_pct']}%; height: 100%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # AI Recommendation Card
    rec = path_data["recommendation"]
    st.subheader("💡 AI Recommended Next Action")
    st.markdown(f"""
    <div class="edu-card" style="border-left: 4px solid #38bdf8;">
        <span class="stat-badge">{rec['action'].upper()}</span>
        <h3 style="margin: 8px 0 4px 0; color: #38bdf8;">{rec['topic']}</h3>
        <p style="color: #cbd5e1; font-size: 0.95rem;">{rec['reason']}</p>
    </div>
    """, unsafe_allow_html=True)

    b1, b2, b3 = st.columns(3)
    with b1:
        if st.button(f"🤖 Study '{rec['topic']}' with AI Tutor", key="btn_path_tutor", use_container_width=True):
            st.session_state.tutor_topic_preset = rec["topic"]
            st.session_state.current_page = "AI Personal Tutor"
            st.rerun()

    with b2:
        if st.button(f"🎬 Watch Explainer Video", key="btn_path_video", use_container_width=True):
            st.session_state.video_topic_preset = rec["topic"]
            st.session_state.current_page = "AI Video Generator"
            st.rerun()

    with b3:
        if st.button(f"🎯 Test Diagnostic Quiz", key="btn_path_quiz", use_container_width=True):
            st.session_state.quiz_topic_preset = rec["topic"]
            st.session_state.current_page = "Quiz and Assessments"
            st.rerun()

    st.write("")
    st.write("---")

    # Sequential Roadmap Visual Tree
    st.subheader(f"📋 Complete Sequential {selected_subject} Curriculum")

    for item in path_data["roadmap_status"]:
        status = item["status"]
        if status == "mastered":
            pill_html = '<span class="pill-mastered">✅ Mastered (80%+)</span>'
            border_color = "#10b981"
        elif status == "improving":
            pill_html = f'<span class="pill-improving">🟡 In Progress ({item["score"]}%)</span>'
            border_color = "#f59e0b"
        elif status == "weak":
            pill_html = f'<span class="pill-weak">🔴 Needs Focus ({item["score"]}%)</span>'
            border_color = "#ef4444"
        else:
            pill_html = '<span style="color: #64748b; font-size: 0.8rem;">⚪ Not Started</span>'
            border_color = "#334155"

        topic_label = item['topic'] if item['topic'].lower().startswith('module') else f"Module {item['order']}: {item['topic']}"
        st.markdown(f"""
        <div style="background: #151e2e; border: 1px solid {border_color}; border-radius: 10px; padding: 14px 20px; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center;">
            <div>
                <b style="font-size: 1rem;">{topic_label}</b>
            </div>
            <div>
                {pill_html}
            </div>
        </div>
        """, unsafe_allow_html=True)
