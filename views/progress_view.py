"""
EduGenius AI - Student Progress & Analytics View
Interactive visual telemetry on study velocity, topic mastery radar, and performance tracking.
"""

import streamlit as st
from utils.helpers import render_page_header
from analytics.student_analytics import StudentAnalytics


def render_progress_view():
    """Render the student analytics dashboard."""
    render_page_header("My Learning Progress & Analytics", "Granular performance metrics, diagnostic accuracy trends, and study velocity.", "📈")

    user_id = st.session_state.get("user", {}).get("id", 1)
    metrics = StudentAnalytics.get_student_dashboard_metrics(user_id)

    # 4 Key Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">{metrics.get('current_streak', 1)} 🔥</div>
            <div class="metric-lbl">Day Streak (Best: {metrics.get('highest_streak', 1)})</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">{metrics.get('lessons_completed_count', 0)}</div>
            <div class="metric-lbl">Lessons Completed</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">{metrics.get('average_accuracy', 0)}%</div>
            <div class="metric-lbl">Average Diagnostic Accuracy</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="metric-box">
            <div class="metric-val">{metrics.get('total_study_minutes', 0)}m</div>
            <div class="metric-lbl">Total Study Time</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    # Visual Charts
    col_w, col_t = st.columns([1, 1])

    with col_w:
        st.subheader("Weekly Engagement Velocity")
        fig_week = StudentAnalytics.create_weekly_activity_chart(user_id)
        st.plotly_chart(fig_week, use_container_width=True)

    with col_t:
        st.subheader("Topic Diagnostic Accuracy")
        fig_topic = StudentAnalytics.create_topic_accuracy_chart(user_id)
        st.plotly_chart(fig_topic, use_container_width=True)

    st.write("---")

    # Topic Strengths and Weaknesses
    col_str, col_wk = st.columns(2)

    with col_str:
        st.markdown("#### 🌟 Verified Strong Topics (≥ 80% Accuracy)")
        strong = metrics.get("strong_topics", [])
        if not strong:
            st.info("Complete assessments to solidify your strong topic list.")
        else:
            for s in strong:
                st.markdown(f'<div class="pill-mastered" style="display: inline-block; margin: 4px; padding: 6px 14px;">✅ {s}</div>', unsafe_allow_html=True)

    with col_wk:
        st.markdown("#### ⚠️ Topics Requiring Revision (< 60% Accuracy)")
        weak = metrics.get("weak_topics", [])
        if not weak:
            st.success("🎉 No critical weak topics detected! Keep up the great work.")
        else:
            for w in weak:
                st.markdown(f'<div class="pill-weak" style="display: inline-block; margin: 4px; padding: 6px 14px;">🔴 {w}</div>', unsafe_allow_html=True)
