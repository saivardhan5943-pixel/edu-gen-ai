"""
EduGenius AI - AI Notes Generator View
Synthesize exam revision notes, formula sheets, syntax cheat-sheets, and downloadable markdown/PDF summaries.
"""

import streamlit as st
from pathlib import Path
from utils.helpers import render_page_header
from ai_engine.content_generator import ContentGenerator
from database.database import get_db
from database.models import GeneratedNote
from auth.authentication import AuthService


def render_notes_generator_view():
    """Render the AI Notes Studio."""
    render_page_header("AI Notes Generator", "Generate comprehensive study notes, formula sheets, and syntax summaries from any topic.", "📝")

    user_id = st.session_state.get("user", {}).get("id", 1)
    generator = ContentGenerator()

    preset_topic = st.session_state.pop("notes_topic_preset", None)
    preset_source = st.session_state.pop("notes_source_text", "")

    c_topic, c_format = st.columns([2, 1])

    with c_topic:
        topic = st.text_input(
            "Topic or Chapter:",
            value=preset_topic or "Python Functions and Memory Scope",
            placeholder="e.g. Operating Systems Paging, Calculus Integration, C Pointers..."
        )

    with c_format:
        note_format = st.selectbox(
            "Note Format / Style:",
            [
                "Detailed Academic Notes",
                "Concise Revision Summary",
                "Formula & Theorem Sheet",
                "Programming Syntax Cheat-Sheet",
                "High-Yield Exam Preparation Notes",
                "Technical Interview Revision"
            ]
        )
        format_code = note_format.lower().replace(" ", "_").replace("-", "_")

    source_text = st.text_area(
        "Optional Source Excerpt or Textbook Passages to Ground Notes:",
        value=preset_source,
        placeholder="Paste excerpt, lecture transcript, or leave blank to synthesize from EduGenius AI Knowledge Core...",
        height=100
    )

    if st.button("✨ Generate Educational Notes", type="primary", use_container_width=True):
        if not topic.strip():
            st.warning("Please enter a topic.")
            return

        with st.spinner("Synthesizing structured notes, formulas, and diagrams..."):
            note_res = generator.generate_notes(
                user_id=user_id,
                topic=topic,
                note_type=format_code,
                source_text=source_text
            )
            AuthService.award_points(user_id, 40, f"Generated notes: {topic}")
            st.session_state.latest_note_res = note_res
            st.success(f"Generated {note_format} on '{topic}'!")

    # Display Generated Notes
    if "latest_note_res" in st.session_state:
        note = st.session_state.latest_note_res
        st.write("")
        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">READY TO STUDY</span>
            <h3 style="margin: 8px 0;">{note['title']}</h3>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(note["content"])

        # Download Buttons
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "📥 Download as Markdown (.md)",
                data=note["content"],
                file_name=f"{topic.replace(' ', '_')}_notes.md",
                mime="text/markdown",
                use_container_width=True
            )
        with d2:
            st.download_button(
                "📄 Download as Text Document (.txt)",
                data=note["content"],
                file_name=f"{topic.replace(' ', '_')}_notes.txt",
                mime="text/plain",
                use_container_width=True
            )

    # Saved Notes Library
    st.write("")
    st.write("---")
    st.subheader("📚 Saved Notes Library")

    with get_db() as db:
        saved_notes = (
            db.query(GeneratedNote)
            .filter(GeneratedNote.user_id == user_id)
            .order_by(GeneratedNote.id.desc())
            .limit(6)
            .all()
        )

    if not saved_notes:
        st.info("No saved notes in your personal library yet.")
    else:
        for sn in saved_notes:
            with st.expander(f"📑 {sn.title} ({sn.created_at.strftime('%b %d, %Y')})", expanded=False):
                st.markdown(sn.content)
