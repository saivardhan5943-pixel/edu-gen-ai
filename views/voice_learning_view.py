"""
EduGenius AI - AI Voice Learning Assistant View
Audio-first educational experience: audio summaries, spoken lessons, and multilingual speech synthesis.
"""

import streamlit as st
from pathlib import Path
from utils.helpers import render_page_header
from video_engine.narration import NarrationEngine
from ai_engine.llm_service import LLMService


def render_voice_learning_view():
    """Render the voice learning and audio lecture assistant."""
    render_page_header("AI Voice Learning Assistant", "Listen to audio lectures, convert study notes to spoken podcasts, and learn on the go.", "🎙️")

    llm = LLMService()

    col_topic, col_lang = st.columns([2, 1])

    with col_topic:
        topic = st.text_input("Enter Topic or Question for Audio Lesson:", value="Introduction to Artificial Intelligence & Neural Networks")

    with col_lang:
        language = st.selectbox("Voice Narration Language:", ["English (en)", "Hindi (hi)", "Telugu (te)", "Spanish (es)"])
        lang_code = language.split("(")[-1].replace(")", "").strip()

    lecture_type = st.radio(
        "Audio Lecture Format:",
        ["3-Minute Executive Audio Briefing", "Comprehensive Audio Lecture", "Quick Revision Podcast"],
        horizontal=True
    )

    source_text = st.text_area(
        "Optional Custom Text / Notes to Read Aloud:",
        placeholder="Paste any textbook excerpt or personal study notes to convert into narrated speech...",
        height=120
    )

    if st.button("🔊 Synthesize & Play Audio Lecture", type="primary", use_container_width=True):
        with st.spinner("Synthesizing educational audio narration..."):
            if not source_text.strip():
                # Generate script with LLM first
                prompt = (
                    f"Create an engaging spoken audio lecture script on: '{topic}'. "
                    f"Format: {lecture_type}. Style: Clear, conversational, spoken podcast tone. "
                    "Explain the core concept, real-life analogy, and one crucial study takeaway in ~120 words."
                )
                res = llm.generate(prompt=prompt, system_prompt="You are a warm, articulate educational podcast narrator.")
                spoken_script = res["text"]
            else:
                spoken_script = source_text

            audio_res = NarrationEngine.generate_narration(
                text=spoken_script,
                language=lang_code
            )

            st.session_state.latest_audio_res = audio_res
            st.session_state.latest_audio_script = spoken_script
            st.success(f"Audio synthesized via {audio_res['engine']} ({audio_res['duration_seconds']}s)!")

    if "latest_audio_res" in st.session_state:
        audio_data = st.session_state.latest_audio_res
        script = st.session_state.latest_audio_script
        audio_file = Path(audio_data["audio_path"])

        if audio_file.exists():
            st.write("")
            st.markdown(f"""
            <div class="edu-card">
                <span class="stat-badge">NOW PLAYING</span>
                <h3 style="margin: 8px 0;">🎙️ {topic}</h3>
                <p style="color: #94a3b8; font-size: 0.85rem;">Engine: {audio_data['engine']} | Duration: {audio_data['duration_seconds']}s</p>
            </div>
            """, unsafe_allow_html=True)

            st.audio(str(audio_file))

            with st.expander("📖 Read Spoken Transcript", expanded=True):
                st.markdown(script)

            with open(audio_file, "rb") as af:
                st.download_button(
                    "📥 Download Audio Lecture",
                    data=af,
                    file_name=f"{topic.replace(' ', '_')}_audio.wav",
                    mime="audio/wav",
                    use_container_width=True
                )
