"""
EduGenius AI - Achievements & Gamification Studio
Badges, XP rank progression, daily learning streaks, and verifiable certificates.
"""

import streamlit as st
from utils.helpers import render_page_header
from database.database import get_db
from database.models import User, Achievement, UserAchievement, Course
from analytics.student_analytics import StudentAnalytics


def render_achievements_view():
    """Render the gamification and achievement badges showcase."""
    render_page_header("Achievements & Gamification", "Earn badges, maintain learning streaks, collect XP, and claim verified certificates.", "🏆")

    user_id = st.session_state.get("user", {}).get("id", 1)

    with get_db() as db:
        user = db.query(User).filter(User.id == user_id).first()
        all_badges = db.query(Achievement).all()
        earned_records = db.query(UserAchievement).filter(UserAchievement.user_id == user_id).all()
        earned_badge_ids = {r.achievement_id for r in earned_records}
        courses = db.query(Course).all()

    # User Gamification Status Bar
    points = user.total_points if user else 350
    level = (points // 250) + 1
    next_level_pts = level * 250
    pts_in_curr_level = points % 250
    progress_level_pct = round((pts_in_curr_level / 250) * 100)

    st.markdown(f"""
    <div class="edu-card">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
            <div>
                <span class="stat-badge">LEVEL {level} SCHOLAR</span>
                <h2 style="margin: 8px 0 4px 0;">⭐ {points} Total Experience Points (XP)</h2>
                <p style="color: #94a3b8; margin: 0;">{250 - pts_in_curr_level} XP needed to reach Level {level + 1} Master.</p>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 2.2rem; font-weight: 800;">🔥 {user.current_streak if user else 4} Days</div>
                <div style="font-size: 0.85rem; color: #94a3b8;">Highest Record: {user.highest_streak if user else 7} Days</div>
            </div>
        </div>
        <div style="margin-top: 16px; background: #1e293b; height: 10px; border-radius: 5px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, #f59e0b 0%, #10b981 100%); width: {progress_level_pct}%; height: 100%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.subheader("🎖️ Academic Achievement Badges")

    badge_cols = st.columns(4)
    for idx, b in enumerate(all_badges):
        is_unlocked = b.id in earned_badge_ids
        with badge_cols[idx % 4]:
            border = "#38bdf8" if is_unlocked else "#334155"
            bg = "#151e2e" if is_unlocked else "#0f172a"
            opacity = "1.0" if is_unlocked else "0.55"

            st.markdown(f"""
            <div class="edu-card" style="text-align: center; border-color: {border}; background: {bg}; opacity: {opacity}; height: 210px; padding: 18px;">
                <div style="font-size: 2.4rem; margin-bottom: 6px;">{b.icon}</div>
                <b style="font-size: 1rem; color: {'#38bdf8' if is_unlocked else '#94a3b8'};">{b.title}</b>
                <p style="font-size: 0.78rem; color: #94a3b8; margin: 6px 0 8px 0;">{b.description}</p>
                <span class="stat-badge" style="font-size: 0.75rem;">+{b.points_reward} XP {'(Unlocked)' if is_unlocked else '(Locked)'}</span>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    st.write("---")

    # Course Completion Certificate Generator
    st.subheader("📜 Course Completion Certificates")

    c_sel, c_btn = st.columns([2, 1])
    with c_sel:
        course_names = [c.title for c in courses]
        chosen_course = st.selectbox("Select Completed Course to Generate Official Certificate:", course_names)

    with c_btn:
        st.write("")
        st.write("")
        gen_cert = st.button("🎓 Claim & Render Certificate", type="primary", use_container_width=True)

    if gen_cert:
        user_name = user.full_name if user else "Alex Rivera"
        cert_md = StudentAnalytics.generate_completion_certificate(user_name, chosen_course)
        st.markdown(f"""
        <div style="border: 4px double #38bdf8; background: #0f172a; padding: 32px; border-radius: 16px; margin: 20px 0; box-shadow: 0 10px 30px rgba(56, 189, 248, 0.2);">
        """, unsafe_allow_html=True)
        st.markdown(cert_md)
        st.markdown("</div>", unsafe_allow_html=True)

        st.download_button(
            "📥 Download Official Certificate (.md)",
            data=cert_md,
            file_name=f"EduGenius_Certificate_{user_name.replace(' ', '_')}.md",
            mime="text/markdown",
            use_container_width=True
        )
