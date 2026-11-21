"""
EduGenius AI - Study Material Analyzer & RAG Research Engine
Upload PDFs, PPTs, DOCX, TXT, and Images for grounded Q&A, definitions, summaries, and flashcards.
"""

import streamlit as st
from pathlib import Path
from utils.helpers import render_page_header
from utils.file_manager import FileManager
from document_engine.document_processor import DocumentProcessor
from ai_engine.rag_engine import RAGEngine
from database.database import get_db
from database.models import Document
from auth.authentication import AuthService


def render_document_analyzer_view():
    """Render the document analysis and RAG Q&A interface."""
    render_page_header("Study Material Analyzer & RAG Assistant", "Extract, summarize, generate flashcards, and query documents with exact citations.", "📄")

    user_id = st.session_state.get("user", {}).get("id", 1)

    # 1. File Upload Section
    c_up, c_stats = st.columns([2, 1])

    with c_up:
        uploaded_file = st.file_uploader(
            "Upload Academic Study Material (PDF, PPTX, DOCX, TXT, Image):",
            type=["pdf", "pptx", "ppt", "docx", "doc", "txt", "png", "jpg", "jpeg"]
        )

    with c_stats:
        st.markdown("""
        <div class="edu-card" style="padding: 18px;">
            <div style="font-weight: 700; color: #38bdf8; margin-bottom: 4px;">RAG Anti-Hallucination Guard</div>
            <p style="font-size: 0.85rem; color: #94a3b8; margin: 0;">
                All answers are grounded strictly in the source text. When context is missing, the system will explicitly state so.
            </p>
        </div>
        """, unsafe_allow_html=True)

    if uploaded_file:
        if st.session_state.get("active_doc_name") != uploaded_file.name:
            with st.spinner("Ingesting and vector-indexing document chunks..."):
                ok, saved_path, file_type = FileManager.save_uploaded_file(uploaded_file)
                if not ok:
                    st.error(saved_path)
                    return

                doc_data = DocumentProcessor.process_file(saved_path)
                rag_engine = RAGEngine(doc_data["chunks"])

                st.session_state.active_doc_name = uploaded_file.name
                st.session_state.active_doc_data = doc_data
                st.session_state.active_rag_engine = rag_engine

                # Save record to Database
                with get_db() as db:
                    db_doc = Document(
                        user_id=user_id,
                        filename=uploaded_file.name,
                        file_path=str(saved_path),
                        file_type=file_type,
                        file_size_kb=round(uploaded_file.size / 1024, 1),
                        page_count=doc_data["page_count"],
                        extracted_text=doc_data["full_text"][:5000],
                        summary="Indexed for RAG Q&A"
                    )
                    db.add(db_doc)
                    db.flush()

                AuthService.award_points(user_id, 90, f"Analyzed document: {uploaded_file.name}")
                st.success(f"Successfully processed '{uploaded_file.name}' ({doc_data['page_count']} pages/slides indexed)!")

    # Check if a document is actively loaded
    if "active_rag_engine" not in st.session_state:
        st.info("👆 Please upload a study document above to activate the RAG engine.")
        return

    doc_data = st.session_state.active_doc_data
    rag = st.session_state.active_rag_engine

    # Quick Action Bar
    q_col1, q_col2, q_col3, q_col4 = st.columns(4)
    with q_col1:
        if st.button("🎬 Generate Video", use_container_width=True):
            st.session_state.video_topic_preset = st.session_state.active_doc_name.split(".")[0]
            st.session_state.current_page = "AI Video Generator"
            st.rerun()

    with q_col2:
        if st.button("📝 Revision Notes", use_container_width=True):
            st.session_state.notes_topic_preset = st.session_state.active_doc_name.split(".")[0]
            st.session_state.notes_source_text = doc_data["full_text"][:3000]
            st.session_state.current_page = "AI Notes Generator"
            st.rerun()

    with q_col3:
        if st.button("🎯 Practice Quiz", use_container_width=True):
            st.session_state.quiz_topic_preset = st.session_state.active_doc_name.split(".")[0]
            st.session_state.current_page = "Quiz and Assessments"
            st.rerun()

    with q_col4:
        if st.button("✍️ Handwritten OCR", use_container_width=True):
            st.session_state.current_page = "Handwritten Notes Intelligence"
            st.rerun()

    st.write("")
    # Tabs for RAG features
    t1, t2, t3, t4, t5 = st.tabs([
        "💬 Ask Questions (RAG Q&A)",
        "📋 Executive Summary",
        "📖 Important Definitions",
        "🗂️ Interactive Flashcards",
        "📄 Raw Extracted Text"
    ])

    # Tab 1: RAG Q&A
    with t1:
        st.markdown("#### Document Question-Answering with Page Citations")
        user_query = st.text_input(
            "Enter your question based on the document:",
            placeholder="e.g., What is the primary invariant? Where does page 3 discuss memory boundaries?"
        )

        if st.button("Search & Answer", type="primary"):
            if not user_query.strip():
                st.warning("Please type a question.")
            else:
                with st.spinner("Retrieving relevant passages and deriving answer..."):
                    rag_result = rag.answer_question(user_query)

                    st.markdown("### Answer")
                    st.markdown(rag_result["answer"])

                    if rag_result.get("sources"):
                        st.markdown("#### 📚 Verified Source Passages")
                        for s in rag_result["sources"]:
                            st.info(f"**[Source: Page {s['page']}]** (Relevance Score: {s['relevance_score']})\n\n> {s['preview']}")

    # Tab 2: Executive Summary
    with t2:
        st.markdown("#### Comprehensive Academic Summary")
        if "cached_summary" not in st.session_state or st.session_state.get("cached_summary_doc") != st.session_state.active_doc_name:
            with st.spinner("Synthesizing multi-chapter summary..."):
                st.session_state.cached_summary = rag.generate_summary()
                st.session_state.cached_summary_doc = st.session_state.active_doc_name

        st.markdown(st.session_state.cached_summary)

    # Tab 3: Definitions
    with t3:
        st.markdown("#### Key Technical Definitions & Glossary")
        definitions = rag.extract_definitions()
        for d in definitions:
            st.markdown(f"**🔹 {d['term']}**: {d['definition']}")

    # Tab 4: Flashcards
    with t4:
        st.markdown("#### Study Flashcards")
        cards = rag.generate_flashcards()
        for idx, c in enumerate(cards, 1):
            with st.expander(f"Card {idx}: {c['question']}", expanded=False):
                st.success(f"**Answer:** {c['answer']}")

    # Tab 5: Raw Text
    with t5:
        st.markdown("#### Full Ingested Text")
        st.text_area("Extracted Corpus:", value=doc_data["full_text"], height=350, disabled=True)
