"""
EduGenius AI - Smart Video Revision & Segment Quiz View
Enables students to select and revise specific video intervals (e.g. 00:05:00 - 00:12:00),
transcribe audio, generate segment summaries/revision notes, ask segment-grounded questions,
and generate assessments grounded strictly in the selected portion.
"""

import streamlit as st
import os
from pathlib import Path

from utils.helpers import render_page_header
from utils.file_manager import FileManager
from video_engine.video_segment_processor import VideoSegmentProcessor
from video_engine.segment_quiz_generator import SegmentQuizGenerator
from database.database import get_db
from database.models import GeneratedVideo, VideoSegmentRevision, SegmentQuizRecord


def render_smart_video_revision_view():
    """Render the Smart Video Revision and Segment-Based Quiz Studio."""
    render_page_header(
        "Smart Video Revision & Segment Quiz Studio",
        "Select a specific portion of an educational video to revise concepts, generate transcripts, and take targeted quizzes.",
        "🎬"
    )

    user_id = st.session_state.get("user", {}).get("id", 1)
    processor = VideoSegmentProcessor()
    quiz_gen = SegmentQuizGenerator()

    # =========================================================================
    # 1. Video Selection & Upload Section
    # =========================================================================
    st.markdown("#### 📹 1. Select or Upload Educational Video")

    # Check for previously generated videos in the database
    with get_db() as db:
        user_videos = (
            db.query(GeneratedVideo)
            .filter(GeneratedVideo.user_id == user_id)
            .order_by(GeneratedVideo.id.desc())
            .all()
        )

    vid_options = ["-- Upload New Educational Video --"]
    if user_videos:
        vid_options.extend([f"Generated: {v.topic} ({int(v.duration_seconds)}s)" for v in user_videos if Path(v.video_path).exists()])

    # Check if existing sample video files exist in generated_videos/
    sample_videos_dir = Path("generated_videos")
    existing_samples = list(sample_videos_dir.glob("*.mp4")) if sample_videos_dir.exists() else []
    if existing_samples:
        for s in existing_samples:
            vid_options.append(f"Sample: {s.name}")

    col_vsel, col_up = st.columns([1, 1])

    with col_vsel:
        chosen_source = st.selectbox("Select Video Source:", vid_options)

    video_path_to_use = None
    video_title_to_use = "Educational Video"

    with col_up:
        if chosen_source == "-- Upload New Educational Video --":
            uploaded_vid = st.file_uploader("Upload Video File (MP4, MKV, WebM):", type=["mp4", "mkv", "webm"])
            if uploaded_vid:
                ok, p, _ = FileManager.save_uploaded_file(uploaded_vid)
                if ok:
                    video_path_to_use = str(p)
                    video_title_to_use = uploaded_vid.name.rsplit(".", 1)[0]
                    st.success(f"Uploaded '{uploaded_vid.name}' successfully!")
        elif chosen_source.startswith("Generated:"):
            # Lookup selected video
            topic_name = chosen_source.split("Generated: ")[-1].split(" (")[0]
            for v in user_videos:
                if v.topic == topic_name and Path(v.video_path).exists():
                    video_path_to_use = str(v.video_path)
                    video_title_to_use = v.topic
                    break
        elif chosen_source.startswith("Sample:"):
            s_name = chosen_source.split("Sample: ")[-1]
            video_path_to_use = str(sample_videos_dir / s_name)
            video_title_to_use = s_name.rsplit(".", 1)[0]

    # If no video is selected, create or load a fallback educational video
    if not video_path_to_use:
        # Check if there is any mp4 in the project
        any_mp4 = list(Path(".").glob("**/*.mp4"))
        if any_mp4:
            video_path_to_use = str(any_mp4[0])
            video_title_to_use = any_mp4[0].stem
        else:
            st.info("👆 Please upload an educational video or select one from your library above to begin segment revision.")
            return

    # Extract Video Metadata
    meta = processor.get_video_metadata(video_path_to_use)
    total_dur_sec = meta["duration"]
    total_dur_str = processor.seconds_to_timestamp(total_dur_sec)

    st.write("")
    col_vid_play, col_seg_ctrl = st.columns([3, 2])

    with col_vid_play:
        st.markdown(f"**Now Playing:** `{video_title_to_use}` *(Total Duration: {total_dur_str} | {meta['width']}x{meta['height']} @ {meta['fps']} fps)*")
        st.video(video_path_to_use)

    with col_seg_ctrl:
        st.markdown("""
        <div class="edu-card" style="padding: 16px; margin-bottom: 12px;">
            <div style="font-weight: 700; color: #38bdf8; font-size: 1.05rem;">🎯 Segment Revision Selector</div>
            <p style="font-size: 0.8rem; color: #94a3b8; margin: 4px 0 10px 0;">
                Specify the exact time range you want to revise. The AI will extract and analyze ONLY this portion.
            </p>
        </div>
        """, unsafe_allow_html=True)

        c_s1, c_s2 = st.columns(2)
        with c_s1:
            start_input = st.text_input("Start Time (MM:SS or HH:MM:SS):", value="00:00")
        with c_s2:
            default_end = processor.seconds_to_timestamp(min(total_dur_sec, 60.0))
            end_input = st.text_input("End Time (MM:SS or HH:MM:SS):", value=default_end)

        start_sec = processor.timestamp_to_seconds(start_input)
        end_sec = processor.timestamp_to_seconds(end_input)

        if end_sec <= start_sec:
            st.error("End timestamp must be strictly greater than start timestamp.")
            return

        seg_dur_sec = end_sec - start_sec
        seg_dur_str = processor.seconds_to_timestamp(seg_dur_sec)

        st.markdown(f"""
        <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid #10b981; border-radius: 8px; padding: 10px; margin-bottom: 14px; text-align: center;">
            <div style="color: #10b981; font-weight: 700; font-size: 0.95rem;">
                Selected Segment: ⏱️ {start_input} ➔ {end_input}
            </div>
            <div style="font-size: 0.78rem; color: #94a3b8;">
                Segment Duration: {seg_dur_str} ({round(seg_dur_sec, 1)} seconds)
            </div>
        </div>
        """, unsafe_allow_html=True)

        btn_extract = st.button("🚀 Extract & Revise This Segment", type="primary", use_container_width=True)

    # =========================================================================
    # 2. Segment Processing & Extraction
    # =========================================================================
    if btn_extract:
        with st.spinner(f"Extracting segment clip [{start_input} - {end_input}] and transcribing audio..."):
            seg_video, seg_audio = processor.slice_segment(
                video_path=video_path_to_use,
                start_sec=start_sec,
                end_sec=end_sec,
                output_filename=f"rev_{user_id}_{int(start_sec)}_{int(end_sec)}"
            )

            # Transcribe audio for this segment
            transcript = processor.transcribe_segment(
                audio_path=seg_audio,
                video_title=video_title_to_use,
                start_sec=start_sec,
                end_sec=end_sec
            )

            # Analyze segment content
            analysis = processor.analyze_segment(
                transcript=transcript,
                video_title=video_title_to_use,
                start_ts=start_input,
                end_ts=end_input
            )

            st.session_state.active_segment_data = {
                "video_title": video_title_to_use,
                "source_video_path": video_path_to_use,
                "segment_video_path": seg_video,
                "start_ts": start_input,
                "end_ts": end_input,
                "start_sec": start_sec,
                "end_sec": end_sec,
                "duration_sec": seg_dur_sec,
                "transcript": transcript,
                "analysis": analysis
            }

            # Save in database
            with get_db() as db:
                db_seg = VideoSegmentRevision(
                    user_id=user_id,
                    video_title=video_title_to_use,
                    source_video_path=video_path_to_use,
                    segment_video_path=seg_video,
                    start_time_str=start_input,
                    end_time_str=end_input,
                    start_seconds=start_sec,
                    end_seconds=end_sec,
                    duration_seconds=seg_dur_sec,
                    transcript_text=transcript,
                    summary_text=analysis.get("analysis_markdown", "")[:500],
                    key_concepts_json=json.dumps(analysis.get("concepts", []))
                )
                db.add(db_seg)
                db.flush()
                st.session_state.active_segment_db_id = db_seg.id

            st.success(f"Segment [{start_input} – {end_input}] successfully extracted and analyzed!")

    # =========================================================================
    # 3. Active Segment Revision Hub
    # =========================================================================
    if "active_segment_data" in st.session_state:
        seg_data = st.session_state.active_segment_data
        analysis = seg_data["analysis"]

        st.write("---")
        st.subheader(f"🎬 Segment Revision: {seg_data['video_title']} [{seg_data['start_ts']} – {seg_data['end_ts']}]")

        if analysis.get("insufficient_content"):
            st.warning(analysis["message"])
            return

        col_seg_vid, col_seg_info = st.columns([2, 3])

        with col_seg_vid:
            st.markdown(f"**Extracted Segment Clip ({seg_data['start_ts']} – {seg_data['end_ts']}):**")
            if Path(seg_data["segment_video_path"]).exists():
                st.video(seg_data["segment_video_path"])
            else:
                st.info("Segment clip extracted.")

        with col_seg_info:
            st.markdown(f"""
            <div class="edu-card" style="padding: 14px;">
                <span class="stat-badge">SEGMENT INTELLIGENCE</span>
                <h4 style="margin: 6px 0;">{seg_data['video_title']}</h4>
                <div style="font-size: 0.85rem; color: #94a3b8;">
                    Interval: <b>{seg_data['start_ts']} to {seg_data['end_ts']}</b> ({round(seg_data['duration_sec'], 1)}s)
                </div>
                <div style="margin-top: 8px;">
                    <b>Key Topics Covered:</b> {', '.join([f'`{c}`' for c in analysis.get('concepts', [])])}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Revision Tabs
        t_trans, t_sum, t_qa, t_quiz = st.tabs([
            "📜 Segment Transcript",
            "📝 Summary & Revision Notes",
            "💬 Ask AI About This Segment",
            "🎯 Segment-Based Quiz Generator"
        ])

        # TAB 1: Transcript
        with t_trans:
            st.markdown("#### 📜 Segment-Specific Transcript")
            st.markdown(f"*{seg_data['transcript']}*")
            st.download_button(
                "📥 Download Segment Transcript (.txt)",
                data=seg_data["transcript"],
                file_name=f"Transcript_{seg_data['video_title']}_{seg_data['start_ts']}_{seg_data['end_ts']}.txt",
                mime="text/plain",
                use_container_width=True
            )

        # TAB 2: Summary & Revision Notes
        with t_sum:
            st.markdown(analysis.get("analysis_markdown", "No summary generated."))

        # TAB 3: Segment Q&A
        with t_qa:
            st.markdown("#### 💬 Ask Questions Grounded Strictly in this Segment")
            st.caption(f"The AI will only answer based on what was explained between **{seg_data['start_ts']}** and **{seg_data['end_ts']}**.")

            seg_q = st.text_input("Enter question about this segment:", placeholder="e.g. What base condition was explained here?")
            if seg_q:
                with st.spinner("Searching segment transcript..."):
                    ans = processor.answer_segment_question(
                        question=seg_q,
                        transcript=seg_data["transcript"],
                        video_title=seg_data["video_title"],
                        start_ts=seg_data["start_ts"],
                        end_ts=seg_data["end_ts"]
                    )
                    st.markdown(ans["answer"])
                    st.caption(f"Grounded in segment interval: {ans['interval']}")

        # TAB 4: Segment-Based Quiz Generator (Requirement 5)
        with t_quiz:
            st.markdown("#### 🎯 Segment-Based Quiz Generator")
            st.caption("Generate assessments derived exclusively from the concepts taught in this video portion.")

            c_qtypes, c_qdiff, c_qnum = st.columns([2, 1, 1])

            with c_qtypes:
                chosen_types = st.multiselect(
                    "Select Question Types:",
                    ["Multiple Choice (MCQ)", "True / False", "Short-Answer", "Long-Answer", "Programming Challenge", "Conceptual"],
                    default=["Multiple Choice (MCQ)", "True / False", "Short-Answer"]
                )

            with c_qdiff:
                quiz_diff = st.selectbox("Cognitive Difficulty:", ["Easy", "Medium", "Hard", "Mixed Difficulty"], index=1)

            with c_qnum:
                num_questions = st.select_slider("Number of Questions:", options=[2, 3, 4, 5, 8], value=4)

            if st.button("🚀 Generate Quiz from this Segment", type="primary", use_container_width=True):
                with st.spinner(f"Formulating {num_questions} questions grounded strictly in interval [{seg_data['start_ts']} – {seg_data['end_ts']}]..."):
                    quiz_res = quiz_gen.generate_quiz(
                        transcript=seg_data["transcript"],
                        video_title=seg_data["video_title"],
                        start_ts=seg_data["start_ts"],
                        end_ts=seg_data["end_ts"],
                        question_types=chosen_types,
                        difficulty=quiz_diff,
                        count=num_questions
                    )

                    if not quiz_res["success"]:
                        st.warning(quiz_res["message"])
                    else:
                        st.session_state.active_segment_quiz = quiz_res
                        st.session_state.pop("quiz_evaluation_result", None)
                        st.success(f"Generated {quiz_res['total_questions']} questions derived from this video portion!")

            # Render Active Quiz Form
            if "active_segment_quiz" in st.session_state:
                quiz_obj = st.session_state.active_segment_quiz
                questions = quiz_obj.get("questions", [])

                st.write("---")
                st.markdown(f"### 📝 Quiz on: {quiz_obj['video_title']} [{quiz_obj['segment_interval']}]")

                user_responses = {}
                with st.form("segment_quiz_form"):
                    for idx, q in enumerate(questions):
                        q_id = str(q.get("id", idx + 1))
                        st.markdown(f"**Q{idx + 1}. ({q.get('type', 'mcq').upper()} • {q.get('points', 10)} pts)** {q['question']}")

                        if q.get("type") in ["mcq", "tf"]:
                            opts = q.get("options", ["True", "False"])
                            user_responses[q_id] = st.radio(f"Select answer for Q{idx + 1}:", opts, key=f"sq_{q_id}", index=None)
                        else:
                            user_responses[q_id] = st.text_area(f"Write your answer for Q{idx + 1}:", key=f"sq_{q_id}", height=80)
                        st.write("")

                    submitted = st.form_submit_button("🏁 Submit Answers for Evaluation", use_container_width=True)

                if submitted:
                    with st.spinner("Evaluating your responses against segment concepts..."):
                        eval_res = quiz_gen.evaluate_submission(
                            questions=questions,
                            user_answers=user_responses,
                            segment_interval=quiz_obj["segment_interval"]
                        )
                        st.session_state.quiz_evaluation_result = eval_res

                # Display Quiz Evaluation Results
                if "quiz_evaluation_result" in st.session_state:
                    res = st.session_state.quiz_evaluation_result

                    st.write("---")
                    st.markdown("### 🏆 Quiz Assessment Results")

                    col_sc1, col_sc2 = st.columns(2)
                    with col_sc1:
                        st.metric("Total Score", f"{res['earned_points']} / {res['total_points']}", f"{res['score_percentage']}%")
                    with col_sc2:
                        status = "🎉 PASSED" if res["passed"] else "⚠️ NEEDS REVISION"
                        st.metric("Assessment Outcome", status)

                    st.markdown("#### 📋 Detailed Question Review & Rationales:")
                    for ev in res["evaluations"]:
                        badge = "✅ Correct" if ev["is_correct"] else "❌ Incorrect / Partial"
                        with st.expander(f"{badge} — Q: {ev['question_text'][:70]}..."):
                            st.markdown(f"**Your Answer:** `{ev['user_answer']}`")
                            st.markdown(f"**Correct / Model Answer:** `{ev['correct_answer']}`")
                            st.markdown(f"**Explanation:** {ev['explanation']}")
                            st.caption(f"Points Awarded: {ev['points_earned']} / {ev['max_points']} | Topic: {ev['topic']}")

                    # Weak Areas & Recommendations
                    st.write("")
                    st.markdown("#### 🔍 Weak Areas & Actionable Recommendations:")
                    for rec in res["recommendations"]:
                        st.info(f"💡 {rec}")
