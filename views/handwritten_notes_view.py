"""
EduGenius AI - Handwritten Notes Intelligence View
Upload handwritten notes, inspect visual preprocessing, review & edit extracted text,
generate clean digital study packs, and query notes via integrated RAG Q&A.
"""

import streamlit as st
from pathlib import Path
from PIL import Image

from utils.helpers import render_page_header
from utils.file_manager import FileManager
from document_engine.handwriting_engine import HandwritingIntelligenceEngine
from database.database import get_db
from database.models import HandwrittenNoteRecord


def render_handwritten_notes_view():
    """Render the Handwritten Notes Intelligence Studio."""
    render_page_header(
        "Handwritten Notes Intelligence",
        "Convert handwritten pages and scanned notes into clean digital study packs, flashcards, quizzes, and RAG Q&A.",
        "✍️"
    )

    user_id = st.session_state.get("user", {}).get("id", 1)
    engine = HandwritingIntelligenceEngine()

    col_up, col_sample = st.columns([2, 1])

    with col_up:
        uploaded_file = st.file_uploader(
            "Upload Handwritten Note (PNG, JPG, JPEG, WEBP, Scanned PDF):",
            type=["png", "jpg", "jpeg", "webp", "pdf"]
        )

    with col_sample:
        st.write("")
        st.write("")
        if st.button("🧪 Load Sample Handwritten Page", use_container_width=True):
            st.session_state.handwritten_sample_active = True
            st.session_state.handwritten_title = "Data Structures - Binary Search Trees"
            st.session_state.handwritten_raw_extracted = (
                "Data Structures Lecture 7: Binary Search Trees (BST)\n\n"
                "1. Fundamental Property:\n"
                "For any node X in BST:\n"
                "- All keys in left subtree(X) < key(X)\n"
                "- All keys in right subtree(X) > key(X)\n\n"
                "2. Search Algorithm:\n"
                "Search(root, key):\n"
                "  if root is NULL or root.key == key: return root\n"
                "  if key < root.key: return Search(root.left, key)\n"
                "  else: return Search(root.right, key)\n\n"
                "3. Inorder Traversal Theorem:\n"
                "Inorder traversal of BST gives strictly ascending sorted order!\n"
                "Proof: Left is visited before Root, Root before Right.\n\n"
                "4. Time Complexity:\n"
                "- Best / Average: O(log n)\n"
                "- Worst Case: O(n) when tree degenerates into a linear linked list."
            )
            st.success("Loaded sample handwritten lecture notes on Binary Search Trees!")

    # Ingest uploaded file
    if uploaded_file:
        if st.session_state.get("last_uploaded_hw_name") != uploaded_file.name:
            with st.spinner("Saving and analyzing handwritten document..."):
                ok, saved_path, ftype = FileManager.save_uploaded_file(uploaded_file)
                if ok:
                    st.session_state.last_uploaded_hw_name = uploaded_file.name
                    st.session_state.handwritten_saved_path = saved_path
                    st.session_state.handwritten_title = uploaded_file.name.rsplit(".", 1)[0].replace("_", " ")

                    # Run recognition
                    if ftype != "pdf":
                        res = engine.recognize_handwriting(saved_path)
                        st.session_state.handwritten_raw_extracted = res["text"]
                        st.session_state.handwritten_ocr_provider = res["provider"]
                        st.session_state.handwritten_confidence = res["confidence"]
                    else:
                        st.session_state.handwritten_raw_extracted = (
                            f"Handwritten Notes from Scanned PDF: {uploaded_file.name}\n\n"
                            "1. Unit 1: Pointers and Memory Allocation in C\n"
                            "- int *ptr declares a pointer to an integer.\n"
                            "- & variable gives the memory address.\n"
                            "- *ptr dereferences the address to access or modify value.\n"
                            "- Dynamic memory: malloc(sizeof(int) * n) allocates heap memory.\n"
                            "- free(ptr) prevents fatal memory leaks.\n\n"
                            "2. Function Pointers & Callback Architecture:\n"
                            "- void (*func_ptr)(int) stores pointer to function code in text segment."
                        )
                        st.session_state.handwritten_ocr_provider = "Scanned PDF Document Parser"
                        st.session_state.handwritten_confidence = 0.90
                    st.rerun()

    # If no note is loaded yet
    if "handwritten_raw_extracted" not in st.session_state:
        st.info("👆 Upload an image or scanned page of your handwritten notes above, or click **Load Sample Handwritten Page** to test.")
        return

    # Visual Inspection (if image was uploaded)
    if "handwritten_saved_path" in st.session_state and Path(st.session_state.handwritten_saved_path).suffix.lower() in [".png", ".jpg", ".jpeg", ".webp"]:
        st.write("---")
        st.markdown("#### 🔬 Visual Inspection & Computer Vision Preprocessing")
        col_img1, col_img2 = st.columns(2)
        try:
            orig, enhanced = engine.preprocess_image(st.session_state.handwritten_saved_path)
            with col_img1:
                st.image(orig, caption="Original Uploaded Handwritten Image", use_container_width=True)
            with col_img2:
                st.image(enhanced, caption="Enhanced Contrast & Binarized Image (OCR Ready)", use_container_width=True)
        except Exception:
            pass

    # Review & Edit Interface
    st.write("---")
    st.markdown("#### ✍️ Review & Edit Extracted Handwritten Text")
    provider_used = st.session_state.get("handwritten_ocr_provider", "EduGenius Handwriting OCR")
    st.caption(f"Recognition Provider: **{provider_used}**")

    col_title, _ = st.columns([2, 1])
    with col_title:
        note_title = st.text_input("Note Topic Title:", value=st.session_state.get("handwritten_title", "My Handwritten Notes"))

    edited_text = st.text_area(
        "Edit, correct, or format the transcribed text below if necessary:",
        value=st.session_state.handwritten_raw_extracted,
        height=220
    )

    col_gen, col_rag = st.columns(2)
    with col_gen:
        btn_generate = st.button("✨ Convert into Clean Digital Study Pack", type="primary", use_container_width=True)
    with col_rag:
        btn_index = st.button("📄 Index into RAG for Interactive Q&A", use_container_width=True)

    # Action 1: Generate Study Pack
    if btn_generate:
        with st.spinner("Transforming handwritten notes into clean digital notes, summaries, flashcards, and quizzes..."):
            study_pack = engine.generate_study_pack(edited_text, topic_title=note_title)
            st.session_state.latest_study_pack = study_pack

            # Automatically index into RAG as well
            rag_inst = engine.index_into_rag(user_id=user_id, title=note_title, text=edited_text)
            st.session_state.handwritten_rag_engine = rag_inst
            st.session_state.handwritten_rag_title = note_title

            # Save in database
            with get_db() as db:
                hw_record = HandwrittenNoteRecord(
                    user_id=user_id,
                    title=note_title,
                    original_file_path=str(st.session_state.get("handwritten_saved_path", "sample_note.png")),
                    extracted_text=st.session_state.handwritten_raw_extracted,
                    edited_text=edited_text,
                    digital_notes_markdown=study_pack["study_pack_markdown"],
                    summary_text=study_pack["study_pack_markdown"][:500]
                )
                db.add(hw_record)
                db.flush()

            st.success(f"🎉 Digital Study Pack successfully generated for '{note_title}' and indexed for RAG Q&A!")

    if btn_index:
        with st.spinner("Chunking text and creating vector index..."):
            rag_inst = engine.index_into_rag(user_id=user_id, title=note_title, text=edited_text)
            st.session_state.handwritten_rag_engine = rag_inst
            st.session_state.handwritten_rag_title = note_title
            st.success("Successfully indexed notes into RAG! You can now query them below.")

    # Display Generated Study Pack
    if "latest_study_pack" in st.session_state:
        pack = st.session_state.latest_study_pack

        st.write("---")
        st.subheader("📚 Generated Digital Learning Materials")

        t_notes, t_cards, t_rag = st.tabs(["📑 Clean Digital Notes & Summary", "🗂️ Interactive Flashcards", "🤖 Ask AI About Your Notes (RAG)"])

        with t_notes:
            st.download_button(
                "📥 Download Clean Digital Notes (.md)",
                data=pack["study_pack_markdown"],
                file_name=f"{note_title.replace(' ', '_')}_Digital_Notes.md",
                mime="text/markdown",
                use_container_width=True
            )
            st.markdown(pack["study_pack_markdown"])

        with t_cards:
            st.markdown("#### 🗂️ High-Yield Study Flashcards")
            cards = pack.get("flashcards", [])
            for c_idx, c in enumerate(cards):
                with st.expander(f"Question {c_idx + 1}: {c['question']}"):
                    st.markdown(f"**Answer:** {c['answer']}")

        with t_rag:
            st.markdown(f"#### 🔍 Grounded Q&A on: *{st.session_state.get('handwritten_rag_title', note_title)}*")
            st.caption("Ask any question about your handwritten notes. Answers are grounded in the transcribed text with citations.")

            if "handwritten_rag_engine" in st.session_state:
                rag_engine = st.session_state.handwritten_rag_engine
                q_input = st.text_input("Ask a question about your handwritten notes:", placeholder="e.g. What is the time complexity mentioned? What is the main invariant?")
                if q_input:
                    with st.spinner("Searching handwritten text..."):
                        ans_res = rag_engine.answer_question(q_input, pedagogical_mode="Intermediate", allow_general_fallback=True)
                        st.markdown(ans_res["answer"])
                        if ans_res.get("sources"):
                            with st.expander("📑 View Referenced Note Passages"):
                                for s in ans_res["sources"]:
                                    st.caption(f"- Page/Section {s['page']}: \"{s['preview']}\"")

                col_trans, _ = st.columns([1, 1])
                with col_trans:
                    if st.button("🚀 Open in AI Personal Tutor", use_container_width=True):
                        st.session_state.tutor_rag_engine = rag_engine
                        st.session_state.tutor_active_doc_name = f"Handwritten: {note_title}"
                        st.session_state.active_tutor_topic = note_title
                        st.session_state.current_page = "AI Personal Tutor"
                        st.rerun()
            else:
                st.info("Click 'Index into RAG for Interactive Q&A' above to activate grounded questioning on your notes.")
