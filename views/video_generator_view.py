"""
EduGenius AI - AI Video Generator View (Signature Feature)
End-to-end automated educational video creation pipeline:
Script -> Scene Breakdown -> Visual Slides & Plots -> Multi-language TTS -> FFmpeg MP4.
"""

import streamlit as st
from pathlib import Path
from utils.helpers import render_page_header
from video_engine.video_composer import VideoComposer
from database.database import get_db
from database.models import GeneratedVideo
from auth.authentication import AuthService


def render_video_generator_view():
    """Render the AI educational video generation studio."""
    render_page_header("AI Video Generator", "Turn any concept into an animated educational video with diagrams, narration & subtitles.", "🎬")

    user_id = st.session_state.get("user", {}).get("id", 1)

    # Preset topic if redirected
    preset_topic = st.session_state.pop("video_topic_preset", None)

    # Studio Configuration
    st.subheader("1. Video Customization & Parameters")

    quick_topics = [
        "Binary Search Tree",
        "Memory Management & Paging",
        "Newton's Laws of Motion",
        "Biochemistry of Photosynthesis",
        "Python Functions & Scope",
        "Operating System CPU Scheduling"
    ]

    st.caption("Quick Topic Suggestions:")
    cols_qt = st.columns(len(quick_topics))
    chosen_quick = None
    for idx, qt in enumerate(quick_topics):
        with cols_qt[idx]:
            if st.button(qt, key=f"qt_{idx}", use_container_width=True):
                chosen_quick = qt

    topic_val = chosen_quick or preset_topic or st.session_state.get("last_video_topic", "Binary Search Tree")

    c_topic, c_style = st.columns([2, 1])
    with c_topic:
        topic_input = st.text_input(
            "Enter Educational Topic:",
            value=topic_val,
            placeholder="e.g., QuickSort Algorithm, Chemical Reactions, Neural Networks..."
        )
        st.session_state.last_video_topic = topic_input

    with c_style:
        video_style = st.selectbox(
            "Visual Animation Style:",
            [
                "Animated Educational Explainer",
                "Diagram-based Explanation",
                "Mathematical Step-by-Step Animation",
                "Slide-based Narrated Explanation"
            ]
        )

    c_dur, c_diff, c_lang = st.columns(3)
    with c_dur:
        duration_type = st.selectbox("Target Video Duration:", ["2-minute explanation", "5-minute explanation", "10-minute detailed explanation"])
        dur_code = "2min" if "2" in duration_type else ("5min" if "5" in duration_type else "10min")

    with c_diff:
        difficulty = st.selectbox("Target Audience Level:", ["Beginner", "Intermediate", "Advanced"])

    with c_lang:
        language = st.selectbox("Narration Voice Language:", ["English (en)", "Hindi (hi)", "Telugu (te)", "Spanish (es)"])
        lang_code = language.split("(")[-1].replace(")", "").strip()

    st.write("")
    # Launch Generation Button
    if st.button("🚀 Generate Educational Video Now", type="primary", use_container_width=True):
        if not topic_input.strip():
            st.error("Please enter a topic before generating.")
            return

        progress_bar = st.progress(0)
        status_text = st.empty()

        def update_progress(pct, msg):
            progress_bar.progress(pct)
            status_text.markdown(f"**Step {int(pct/10)}/10:** {msg}")

        try:
            composer = VideoComposer()
            res = composer.generate_full_video(
                user_id=user_id,
                topic=topic_input.strip(),
                duration_type=dur_code,
                difficulty=difficulty,
                language=lang_code,
                style=video_style,
                progress_callback=update_progress
            )

            AuthService.award_points(user_id, 120, "Generated AI educational video")
            st.session_state.latest_generated_video = res
            status_text.success("🎉 Video generation successfully completed!")
            st.balloons()

        except Exception as e:
            status_text.error(f"Error generating video: {str(e)}")

    # Preview Latest Video
    if "latest_generated_video" in st.session_state:
        vid_data = st.session_state.latest_generated_video
        vid_path = Path(vid_data["video_path"])

        if vid_path.exists():
            st.write("")
            st.markdown(f"""
            <div class="edu-card">
                <span class="stat-badge">READY TO WATCH</span>
                <h3 style="margin: 8px 0;">🎬 Preview: {vid_data['topic']}</h3>
                <p style="color: #94a3b8; font-size: 0.9rem;">Duration: {vid_data['duration_seconds']}s | Scenes: {len(vid_data.get('scenes', []))}</p>
            </div>
            """, unsafe_allow_html=True)

            col_vid, col_script = st.columns([3, 2])

            with col_vid:
                st.video(str(vid_path))

                # Action Buttons
                d1, d2, d3 = st.columns(3)
                with d1:
                    with open(vid_path, "rb") as vf:
                        st.download_button(
                            "📥 Download MP4",
                            data=vf,
                            file_name=f"EduGenius_{vid_data['topic'].replace(' ', '_')}.mp4",
                            mime="video/mp4",
                            use_container_width=True
                        )
                with d2:
                    srt_path = Path(vid_data.get("subtitles_path", ""))
                    if srt_path.exists():
                        with open(srt_path, "r", encoding="utf-8") as sf:
                            st.download_button(
                                "📝 Subtitles (.srt)",
                                data=sf.read(),
                                file_name="subtitles.srt",
                                mime="text/plain",
                                use_container_width=True
                            )
                with d3:
                    if st.button("🎞️ Revise Segment ➔", use_container_width=True):
                        st.session_state.current_page = "Smart Video Revision"
                        st.rerun()

            with col_script:
                st.markdown("#### 📜 Script & Scene Breakdown")
                for s in vid_data.get("scenes", []):
                    with st.expander(f"Scene {s.get('scene_number', 1)}: {s.get('title', 'Scene')}", expanded=False):
                        st.markdown(f"**Narration:** {s.get('narration', '')}")
                        st.caption(f"Visual Type: {s.get('visual_type', 'diagram')}")

    # Video History Gallery
    st.write("")
    st.write("---")
    st.subheader("📚 Previously Generated Videos Gallery")

    with get_db() as db:
        history_videos = (
            db.query(GeneratedVideo)
            .filter(GeneratedVideo.user_id == user_id)
            .order_by(GeneratedVideo.id.desc())
            .all()
        )

    if not history_videos:
        st.info("No generated videos yet. Create your first video above!")
    else:
        grid_cols = st.columns(3)
        for i, gv in enumerate(history_videos[:6]):
            with grid_cols[i % 3]:
                st.markdown(f"""
                <div class="edu-card" style="padding: 16px; margin-bottom: 12px;">
                    <div style="font-weight: 700; font-size: 1.05rem; margin-bottom: 4px;">{gv.topic}</div>
                    <div style="color: #94a3b8; font-size: 0.8rem; margin-bottom: 8px;">
                        {gv.duration_type} • {gv.difficulty} • {gv.language.upper()}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if Path(gv.video_path).exists():
                    with open(gv.video_path, "rb") as f_arch:
                        st.download_button(
                            f"⬇️ Download {gv.topic[:15]}",
                            data=f_arch,
                            file_name=f"{gv.topic[:20]}.mp4",
                            mime="video/mp4",
                            key=f"dl_hist_{gv.id}",
                            use_container_width=True
                        )
