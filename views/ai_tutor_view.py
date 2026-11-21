"""
EduGenius AI - AI Personal Tutor View
Multi-turn conversational educational agent with pedagogical mode switching
and integrated Retrieval-Augmented Generation (RAG) document grounding.
"""

import streamlit as st
import uuid
from pathlib import Path
from utils.helpers import render_page_header
from utils.file_manager import FileManager
from ai_engine.tutor_engine import TutorEngine
from ai_engine.rag_engine import RAGEngine
from document_engine.document_processor import DocumentProcessor
from video_engine.narration import NarrationEngine
from database.database import get_db
from database.models import Document


def render_ai_tutor_view():
    """Render interactive AI Personal Tutor with RAG integration."""
    render_page_header("AI Personal Tutor & RAG Assistant", "Interactive step-by-step personalized learning across Beginner, Intermediate, and Advanced tiers.", "🤖")

    user_id = st.session_state.get("user", {}).get("id", 1)
    tutor = TutorEngine()

    if "tutor_session_id" not in st.session_state:
        st.session_state.tutor_session_id = f"tut_{uuid.uuid4().hex[:8]}"

    session_id = st.session_state.tutor_session_id

    # Preset topic if navigated from courses or recommendations
    preset_topic = st.session_state.pop("tutor_topic_preset", None)

    # =========================================================================
    # RAG Grounding & Knowledge Source Configuration
    # =========================================================================
    st.markdown("#### 📚 1. Knowledge Mode & Context Grounding")
    col_mode_type, col_doc_sel = st.columns([1, 2])

    with col_mode_type:
        tutoring_mode_type = st.radio(
            "Tutoring Knowledge Source:",
            ["🌐 General AI Knowledge", "📄 Document-Grounded (RAG)"],
            index=0 if "tutor_rag_engine" not in st.session_state else 1,
            horizontal=True
        )

    active_rag_engine = None

    if "Document-Grounded" in tutoring_mode_type:
        with col_doc_sel:
            # Query existing documents uploaded by user
            with get_db() as db:
                existing_docs = (
                    db.query(Document)
                    .filter(Document.user_id == user_id)
                    .order_by(Document.id.desc())
                    .all()
                )

            doc_choices = ["-- Upload New Document --"] + [f"{d.filename} ({d.page_count} pages, {d.file_type.upper()})" for d in existing_docs]
            selected_doc_label = st.selectbox("Select Study Document to Ground Tutor:", doc_choices)

            if selected_doc_label == "-- Upload New Document --":
                doc_file = st.file_uploader("Upload Course Document (PDF, DOCX, TXT):", type=["pdf", "docx", "doc", "txt", "pptx"], key="tutor_doc_upload")
                if doc_file:
                    if st.session_state.get("tutor_uploaded_filename") != doc_file.name:
                        with st.spinner(f"Ingesting and vector-indexing '{doc_file.name}'..."):
                            ok, p, f_type = FileManager.save_uploaded_file(doc_file)
                            if ok:
                                doc_data = DocumentProcessor.process_file(p)
                                rag_inst = RAGEngine(doc_data["chunks"], doc_name=doc_file.name)
                                st.session_state.tutor_uploaded_filename = doc_file.name
                                st.session_state.tutor_rag_engine = rag_inst
                                st.session_state.tutor_active_doc_name = doc_file.name
                                st.session_state.active_tutor_topic = doc_file.name.rsplit(".", 1)[0]
                                st.success(f"Grounded tutor on '{doc_file.name}' ({doc_data['page_count']} pages indexed)!")
                                st.rerun()
            else:
                chosen_fname = selected_doc_label.split(" (")[0]
                # Check if already loaded
                if st.session_state.get("tutor_active_doc_name") != chosen_fname:
                    with get_db() as db:
                        doc_rec = db.query(Document).filter(Document.user_id == user_id, Document.filename == chosen_fname).first()
                        if doc_rec and Path(doc_rec.file_path).exists():
                            doc_data = DocumentProcessor.process_file(doc_rec.file_path)
                            rag_inst = RAGEngine(doc_data["chunks"], doc_name=chosen_fname)
                            st.session_state.tutor_rag_engine = rag_inst
                            st.session_state.tutor_active_doc_name = chosen_fname
                            st.session_state.active_tutor_topic = chosen_fname.rsplit(".", 1)[0]
                            st.rerun()

        if "tutor_rag_engine" in st.session_state:
            active_rag_engine = st.session_state.tutor_rag_engine
            st.info(f"📄 **Active Grounding:** The AI Tutor is referencing **{st.session_state.tutor_active_doc_name}** ({len(active_rag_engine.chunks)} indexed chunks). Every factual claim cites exact page coordinates.")
    else:
        # Clear RAG grounding if switched to general
        st.session_state.pop("tutor_rag_engine", None)
        st.session_state.pop("tutor_active_doc_name", None)

    # =========================================================================
    # Tutor Topic & Pedagogical Mode Controls
    # =========================================================================
    st.write("")
    col_topic, col_mode, col_actions = st.columns([2, 1, 1])

    with col_topic:
        current_topic = st.text_input(
            "Current Topic / Concept:",
            value=preset_topic or st.session_state.get("active_tutor_topic", "Binary Search Trees"),
            placeholder="e.g. Memory Management, Newton's Laws, Python Lists..."
        )
        st.session_state.active_tutor_topic = current_topic

    with col_mode:
        mode = st.selectbox(
            "Pedagogical Mode:",
            ["Beginner", "Intermediate", "Advanced"],
            index=["Beginner", "Intermediate", "Advanced"].index(st.session_state.get("user", {}).get("learning_level", "Beginner"))
        )

    with col_actions:
        st.write("")
        st.write("")
        if st.button("🔄 Reset Dialogue", use_container_width=True):
            tutor.clear_session(user_id, session_id)
            st.session_state.tutor_session_id = f"tut_{uuid.uuid4().hex[:8]}"
            st.session_state.pop("latest_tutor_res", None)
            st.success("Session reset.")
            st.rerun()

    # Pedagogical mode descriptor
    mode_descs = {
        "Beginner": "🌱 **Beginner Mode:** Everyday real-life analogies, conceptual intuition, and zero unexplained jargon.",
        "Intermediate": "⚖️ **Intermediate Mode:** Balances formal definitions, concrete code snippets, structural diagrams, and practical applications.",
        "Advanced": "🔬 **Advanced Mode:** Deep-dives into rigorous mathematical foundations, asymptotic bounds, compiler/kernel behavior, and systems architecture."
    }
    st.caption(mode_descs[mode])

    # =========================================================================
    # Quick Learning Prompts & Actions
    # =========================================================================
    st.write("")
    st.caption("⚡ Quick Pedagogical Prompts:")
    qp1, qp2, qp3, qp4, qp5, qp6 = st.columns(6)
    selected_quick_prompt = None

    with qp1:
        if st.button("🍎 Analogy", use_container_width=True):
            selected_quick_prompt = f"Explain {current_topic} using an everyday real-life analogy."
    with qp2:
        if st.button("💻 Code Example", use_container_width=True):
            selected_quick_prompt = f"Provide a clean, well-commented code implementation of {current_topic} in Python, C, or Java."
    with qp3:
        if st.button("📐 Derivation", use_container_width=True):
            selected_quick_prompt = f"Provide the mathematical or algorithmic derivation and complexity of {current_topic}."
    with qp4:
        if st.button("⚠️ Pitfalls", use_container_width=True):
            selected_quick_prompt = f"What are the top 3 mistakes and misconceptions students have when learning {current_topic}?"
    with qp5:
        if st.button("📝 Revision Notes", use_container_width=True):
            selected_quick_prompt = f"Provide a concise summary and high-yield revision notes for {current_topic}."
    with qp6:
        if st.button("🎯 Micro-Challenge", use_container_width=True):
            selected_quick_prompt = f"Give me a step-by-step follow-up micro-challenge on {current_topic} to test my understanding."

    # =========================================================================
    # Conversation History Display
    # =========================================================================
    history = tutor.get_session_history(user_id, session_id)

    if not history:
        with st.chat_message("assistant", avatar="🤖"):
            grounding_note = f" referencing **'{st.session_state.get('tutor_active_doc_name', '')}'**" if active_rag_engine else ""
            st.markdown(
                f"Hello! I am your **EduGenius Personal Tutor**{grounding_note}. We are exploring **{current_topic}** in **{mode} Mode**.\n\n"
                f"What concept or question would you like to explore first? You can also click any of the quick prompts above."
            )

    for msg in history:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "🤖"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["message"])

    # =========================================================================
    # Chat Input & Response Generation
    # =========================================================================
    user_input = st.chat_input("Ask a question, enter code, or request an explanation...") or selected_quick_prompt

    if user_input:
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(user_input)

        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("EduGenius AI is formulating tailored explanation..."):
                res = tutor.chat(
                    user_id=user_id,
                    session_id=session_id,
                    message=user_input,
                    topic=current_topic,
                    mode=mode,
                    rag_engine=active_rag_engine
                )
                st.session_state.latest_tutor_res = res
                st.markdown(res["reply"])

                # Display Knowledge Provenance Badge
                k_type = res.get("knowledge_type", "General AI Knowledge")
                if "Document" in k_type:
                    st.success(f"🛡️ **Knowledge Provenance:** Grounded in '{st.session_state.get('tutor_active_doc_name', 'Document')}' with Page Citations.")
                else:
                    st.info(f"🌐 **Knowledge Provenance:** {k_type}")

                # Display RAG Source References if available
                sources = res.get("sources", [])
                if sources:
                    with st.expander(f"📑 View {len(sources)} Verified Document Sources / Citations", expanded=False):
                        for s_idx, src in enumerate(sources):
                            st.markdown(f"**Source {s_idx + 1} — Page {src['page']}** *(Relevance Score: {src['relevance_score']})*")
                            st.caption(f"\"{src['preview']}\"")
                            st.write("---")

                # Display Follow-up questions
                follow_ups = res.get("follow_up_questions", [])
                if follow_ups:
                    st.markdown("**💡 Follow-up Exploration:**")
                    for fu in follow_ups:
                        st.markdown(f"- *{fu}*")

                st.caption(f"Delivered via: {res['provider']} ({res['model']})")

                # Listen to Audio Explanation
                if st.button("🔊 Listen to Explanation", key=f"btn_audio_tutor_{uuid.uuid4().hex[:6]}"):
                    with st.spinner("Synthesizing audio narration..."):
                        audio_res = NarrationEngine.generate_narration(res["reply"][:500], language="en")
                        st.audio(str(audio_res["audio_path"]))
        st.rerun()
