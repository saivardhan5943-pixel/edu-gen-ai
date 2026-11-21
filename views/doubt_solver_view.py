"""
EduGenius AI - AI Doubt Solver View
Step-by-step problem solver for typed questions and uploaded images of handwritten math,
code bugs, and textbook problems with common mistake analysis and practice variants.
"""

import streamlit as st
from utils.helpers import render_page_header
from utils.file_manager import FileManager
from ai_engine.doubt_solver import DoubtSolverEngine
from database.database import get_db
from database.models import DoubtRecord
from auth.authentication import AuthService


def render_doubt_solver_view():
    """Render the AI Doubt Solver studio."""
    render_page_header("AI Doubt Solver", "Step-by-step resolution of handwritten math, code errors, and textbook problems.", "💡")

    user_id = st.session_state.get("user", {}).get("id", 1)
    solver = DoubtSolverEngine()

    c_input, c_meta = st.columns([2, 1])

    with c_input:
        doubt_text = st.text_area(
            "Enter your question or paste code / problem description:",
            placeholder="e.g. Find the eigenvalues of matrix [[2, 1], [1, 2]] or why does my C pointer code segfault on line 14?",
            height=130
        )
        uploaded_img = st.file_uploader(
            "Upload Problem Photo or Screenshot:",
            type=["png", "jpg", "jpeg"],
            help="Upload handwritten math notes, code compiler errors, or textbook problems."
        )
        st.caption("📷 Supports handwritten mathematics, textbook problems, and compiler error screenshots.")

    with c_meta:
        subject_hint = st.selectbox(
            "Academic Subject Domain:",
            ["Auto-Detect", "Computer Science", "Mathematics", "Physics", "Chemistry", "Engineering"]
        )
        st.markdown("""
        <div class="edu-card" style="padding: 16px; margin-top: 10px;">
            <div style="font-weight: 800; color: #0284c7; margin-bottom: 6px; font-size: 0.95rem;">💡 Pedagogical Framework</div>
            <p style="font-size: 0.85rem; margin: 0; line-height: 1.5;">
                Derives the formal mathematical or code solution step-by-step, analyzes common pitfalls to avoid, and generates 2 self-test practice variants.
            </p>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🔍 Solve My Doubt Step-by-Step", type="primary", use_container_width=True):
        if not doubt_text.strip() and not uploaded_img:
            st.warning("Please provide a question statement or upload an image.")
            return

        image_path = None
        if uploaded_img:
            ok, path_saved, _ = FileManager.save_uploaded_file(uploaded_img)
            if ok:
                image_path = path_saved

        with st.spinner("Analyzing problem, deriving formal solution and identifying pitfalls..."):
            res = solver.solve_doubt(
                user_id=user_id,
                question_text=doubt_text,
                image_path=image_path,
                subject_hint=subject_hint
            )

            AuthService.award_points(user_id, 30, "Solved academic doubt")
            st.session_state.latest_doubt_res = res
            st.success(f"Doubt resolved under domain: **{res['subject']}** (+30 XP)")

    # Display Solution
    if "latest_doubt_res" in st.session_state:
        res = st.session_state.latest_doubt_res
        st.write("")
        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">{res['subject']}</span>
            <h3 style="margin: 8px 0;">Pedagogical Solution & Derivation</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(res["solution"])

    # Recent Doubts History
    st.write("")
    st.write("---")
    st.subheader("📜 Past Resolved Doubts")

    with get_db() as db:
        doubts = (
            db.query(DoubtRecord)
            .filter(DoubtRecord.user_id == user_id)
            .order_by(DoubtRecord.id.desc())
            .limit(5)
            .all()
        )

    if not doubts:
        st.info("No past doubts recorded yet.")
    else:
        for d in doubts:
            with st.expander(f"[{d.subject}] {d.topic[:60]}... ({d.created_at.strftime('%b %d')})", expanded=False):
                st.markdown(f"**Question:**\n{d.question_text}")
                st.markdown("---")
                st.markdown(d.solution_text)
