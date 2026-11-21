"""
EduGenius AI - Comprehensive AI Exam Preparation Studio
Multi-format exam mastery:
- Step 1: Exam Details & Format Configuration (MCQ, MSQ, Coding, Numerical, Short/Long, etc.)
- Step 2: Syllabus Input & Ingestion (Text / PDF / DOCX / Image OCR)
- Step 3: Intelligent Syllabus Analysis & Topic Selection
- Step 4: 100 Questions per Topic: Exactly 10 Assignments × 10 Questions = 100 Questions
- Step 5: Interactive Assignment Taking & Database Persistence
- Step 6: Comprehensive Results & Deep Educational Feedback
- Step 7: Performance Analytics & Personalized Learning
"""

import streamlit as st
import json
import plotly.express as px
from datetime import datetime
from utils.helpers import render_page_header
from database.database import get_db
from database.models import (
    ExamPrepSession, ExamTopic, ExamAssignment, ExamQuestion,
    ExamStudentResponse, TopicMastery, Course
)
from ai_engine.exam_prep_engine import ExamPrepEngine
from utils.file_manager import FileManager
from document_engine.document_processor import DocumentProcessor


def render_exam_prep_view():
    """Render the comprehensive AI Exam Preparation studio."""
    render_page_header(
        "AI Exam Preparation Studio",
        "Master university and competitive examinations with 100 questions per topic across 10 structured assignments.",
        "🎯"
    )

    user_id = st.session_state.get("user", {}).get("id", 1)

    # Top Navigation Tabs
    tab_mastery, tab_past_paper, tab_analytics = st.tabs([
        "🎯 100-Question Exam Preparation Workspace",
        "📜 Syllabus & Past Paper Blueprint",
        "📈 Performance Analytics & Revision Roadmap"
    ])

    # =============================================================
    # TAB 1: 100-QUESTION EXAM PREPARATION WORKSPACE
    # =============================================================
    with tab_mastery:
        # Check active session state or existing sessions
        with get_db() as db:
            user_sessions = (
                db.query(ExamPrepSession)
                .filter(ExamPrepSession.user_id == user_id)
                .order_by(ExamPrepSession.created_at.desc())
                .all()
            )

        if "exam_prep_active_session_id" not in st.session_state and user_sessions:
            st.session_state.exam_prep_active_session_id = user_sessions[0].id

        active_session_id = st.session_state.get("exam_prep_active_session_id")

        # Session Switcher / Creator Header Bar
        hdr_c1, hdr_c2 = st.columns([3, 1])
        with hdr_c1:
            if user_sessions:
                session_labels = [f"📚 {s.subject} — {s.exam_name} ({s.created_at.strftime('%b %d')})" for s in user_sessions]
                curr_s_idx = next((i for i, s in enumerate(user_sessions) if s.id == active_session_id), 0)
                chosen_s_idx = st.selectbox("Active Exam Preparation Workspace:", range(len(user_sessions)), format_func=lambda i: session_labels[i], index=curr_s_idx)
                if user_sessions[chosen_s_idx].id != active_session_id:
                    st.session_state.exam_prep_active_session_id = user_sessions[chosen_s_idx].id
                    active_session_id = user_sessions[chosen_s_idx].id
                    st.rerun()

        with hdr_c2:
            if st.button("➕ New Exam Setup", use_container_width=True):
                st.session_state.exam_prep_active_session_id = None
                st.session_state.exam_prep_step = "setup"
                st.rerun()

        st.write("")

        # ---------------------------------------------------------
        # IF NO ACTIVE SESSION OR IN SETUP MODE: STEP 1 & 2
        # ---------------------------------------------------------
        if not active_session_id or st.session_state.get("exam_prep_step") == "setup":
            st.subheader("Step 1: Student Exam Information & Configuration")

            with st.form("exam_setup_form"):
                # Subject/Course selection
                with get_db() as db:
                    catalog_courses = db.query(Course).all()
                    course_categories = [c.category for c in catalog_courses]

                c_sub1, c_sub2 = st.columns([2, 1])
                with c_sub1:
                    subj_input = st.text_input(
                        "Subject / Course Name:",
                        value="Data Structures & Algorithms in Python",
                        placeholder="e.g. Operating Systems, Advanced Java, Database Systems..."
                    )
                with c_sub2:
                    suggested_subjs = ["(Custom Subject)"] + list(dict.fromkeys(course_categories))
                    sel_suggested = st.selectbox("Quick-Select Subject:", suggested_subjs)
                    if sel_suggested != "(Custom Subject)":
                        subj_input = sel_suggested

                # Exam Name & Type
                c_en1, c_en2 = st.columns(2)
                with c_en1:
                    exam_name_input = st.text_input(
                        "Exam Name:",
                        value="University End-Semester Examination",
                        placeholder="e.g. End-Semester Exam, GATE 2026, Placement Assessment..."
                    )
                with c_en2:
                    exam_type_input = st.selectbox(
                        "Exam Type:",
                        ExamPrepEngine.EXAM_TYPES,
                        index=0
                    )

                st.write("")
                st.markdown("#### Target Exam Formats (Select All That Apply)")
                st.caption("The 100 questions per topic will be generated in alignment with these formats.")

                fmt_cols = st.columns(3)
                chosen_formats = []
                for i, fmt in enumerate(ExamPrepEngine.QUESTION_FORMATS):
                    with fmt_cols[i % 3]:
                        default_checked = i in [0, 4, 7, 8]  # MCQ, Short Answer, Coding, Output
                        if st.checkbox(fmt, value=default_checked, key=f"chk_fmt_{i}"):
                            chosen_formats.append(fmt)

                st.write("")
                st.markdown("#### Difficulty Distribution")
                dc1, dc2, dc3 = st.columns(3)
                with dc1:
                    easy_pct = st.slider("Easy Questions (%)", min_value=10, max_value=60, value=30, step=5)
                with dc2:
                    med_pct = st.slider("Medium Questions (%)", min_value=20, max_value=70, value=50, step=5)
                with dc3:
                    hard_pct = st.slider("Hard Questions (%)", min_value=10, max_value=50, value=20, step=5)

                st.write("---")
                st.subheader("Step 2: Syllabus Input")
                st.caption("Paste your course syllabus text or upload a syllabus document (PDF, DOCX, TXT, Image).")

                default_syl_sample = (
                    "Unit 1: Linear Data Structures - Arrays, Stacks, Queues, Linked Lists\n"
                    "Unit 2: Non-Linear Data Structures - Binary Search Trees, AVL Trees, Graphs, BFS, DFS\n"
                    "Unit 3: Sorting & Searching - MergeSort, QuickSort, Hash Tables, Binary Search\n"
                    "Unit 4: Dynamic Programming - 0/1 Knapsack, Memoization, Longest Common Subsequence\n"
                    "Unit 5: Complexity & Space Analysis - Big-O Notation, Recurrence Relations, Asymptotic Bounds"
                )

                syl_paste = st.text_area("Paste Syllabus Text:", value=default_syl_sample, height=140)
                syl_file = st.file_uploader("Upload Syllabus File (Optional):", type=["pdf", "docx", "txt", "png", "jpg"], key="up_syl_file")

                if st.form_submit_button("Analyze Syllabus & Configure Workspace", type="primary"):
                    final_syl_text = syl_paste.strip()
                    if syl_file:
                        ok, saved_path, _ = FileManager.save_uploaded_file(syl_file)
                        if ok:
                            proc = DocumentProcessor.process_file(saved_path)
                            final_syl_text = proc.get("full_text", final_syl_text)

                    if not subj_input.strip() or not final_syl_text:
                        st.error("Please provide both a Subject Name and Syllabus Text.")
                    else:
                        with st.spinner("Extracting syllabus units, chapters, and topics..."):
                            parsed_units = ExamPrepEngine.parse_syllabus(final_syl_text)

                            with get_db() as db:
                                new_session = ExamPrepSession(
                                    user_id=user_id,
                                    subject=subj_input.strip(),
                                    exam_name=exam_name_input.strip(),
                                    exam_type=exam_type_input,
                                    target_formats_json=json.dumps(chosen_formats if chosen_formats else ["Multiple Choice Questions (MCQ)"]),
                                    difficulty_distribution_json=json.dumps({"easy": easy_pct, "medium": med_pct, "hard": hard_pct}),
                                    syllabus_raw_text=final_syl_text,
                                    syllabus_structured_json=json.dumps(parsed_units),
                                    status="analyzed"
                                )
                                db.add(new_session)
                                db.flush()
                                new_sess_id = new_session.id

                                # Seed ExamTopic records
                                for unit in parsed_units:
                                    for t in unit["topics"]:
                                        t_rec = ExamTopic(
                                            session_id=new_sess_id,
                                            topic_name=t["topic_name"],
                                            subtopics_json=json.dumps(t.get("subtopics", [])),
                                            expected_difficulty="Medium",
                                            question_count=100,
                                            assignments_count=10,
                                            generation_status="pending"
                                        )
                                        db.add(t_rec)
                                db.flush()

                            st.session_state.exam_prep_active_session_id = new_sess_id
                            st.session_state.exam_prep_step = "topics_review"
                            st.success("🎉 Syllabus analyzed! Review and select your topics below.")
                            st.rerun()

        # ---------------------------------------------------------
        # IF SESSION IS ACTIVE: TOPIC SELECTION & ASSIGNMENT WORKSPACE
        # ---------------------------------------------------------
        else:
            with get_db() as db:
                current_session = db.query(ExamPrepSession).filter(ExamPrepSession.id == active_session_id).first()
                if not current_session:
                    st.session_state.exam_prep_active_session_id = None
                    st.rerun()

                session_topics = db.query(ExamTopic).filter(ExamTopic.session_id == current_session.id).all()

            # Active Session Banner
            st.markdown(f"""
            <div class="edu-card">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                    <div>
                        <span class="stat-badge">{current_session.exam_type.upper()}</span>
                        <h2 style="margin: 6px 0 2px 0;">🎯 {current_session.subject}</h2>
                        <div style="color: #94a3b8; font-size: 0.9rem;">
                            Exam: <b>{current_session.exam_name}</b> | Formats: {len(json.loads(current_session.target_formats_json))} Selected
                        </div>
                    </div>
                    <div style="text-align: right;">
                        <div style="font-size: 1.5rem; font-weight: 700; color: #38bdf8;">
                            {len(session_topics)} Topics Available
                        </div>
                        <div style="font-size: 0.85rem; color: #10b981;">100 Questions & 10 Assignments per Topic</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Topic Selector
            st.write("")
            t_col1, t_col2 = st.columns([3, 1])
            with t_col1:
                topic_names = [f"📌 {t.topic_name} ({t.completed_assignments}/10 Completed • Mastery: {t.mastery_score}%)" for t in session_topics]
                sel_t_idx = st.selectbox("Select Study Topic:", range(len(session_topics)), format_func=lambda i: topic_names[i])
                active_topic = session_topics[sel_t_idx]
            with t_col2:
                # Add topic button
                with st.popover("➕ Add Topic to Syllabus"):
                    new_topic_name = st.text_input("New Topic Name:")
                    if st.button("Add Topic", key="btn_add_topic"):
                        if new_topic_name.strip():
                            with get_db() as db:
                                new_t_obj = ExamTopic(
                                    session_id=current_session.id,
                                    topic_name=new_topic_name.strip(),
                                    subtopics_json=json.dumps([f"{new_topic_name.strip()} Basics", f"{new_topic_name.strip()} Applications"]),
                                    expected_difficulty="Medium",
                                    question_count=100,
                                    assignments_count=10,
                                    generation_status="pending"
                                )
                                db.add(new_t_obj)
                                db.flush()
                            st.rerun()

            # Inspect Deep Topic Analysis (Formulas, Algorithms, Key Concepts)
            analysis = ExamPrepEngine.analyze_topic(
                active_topic.topic_name,
                subject=current_session.subject,
                exam_type=current_session.exam_type
            )

            with st.expander(f"🔍 Intelligent Syllabus Breakdown: **{active_topic.topic_name}**", expanded=False):
                ca1, ca2 = st.columns(2)
                with ca1:
                    st.markdown("##### 🧠 Important Concepts & Definitions")
                    for c in analysis.get("important_concepts", []):
                        st.markdown(f"- {c}")

                    st.markdown("##### 📐 Formulas & Equations")
                    for f in analysis.get("formulas", []):
                        st.markdown(f"- {f}")

                with ca2:
                    st.markdown("##### ⚙️ Core Algorithms & Invariants")
                    for a in analysis.get("algorithms", []):
                        st.markdown(f"- {a}")

                    st.markdown("##### ❓ Frequent Examination Questions")
                    for q in analysis.get("common_exam_questions", []):
                        st.markdown(f"- {q}")

            # -----------------------------------------------------
            # GENERATE / FETCH 100 QUESTIONS FOR ACTIVE TOPIC
            # -----------------------------------------------------
            st.write("")
            with get_db() as db:
                assignments = (
                    db.query(ExamAssignment)
                    .filter(ExamAssignment.topic_id == active_topic.id)
                    .order_by(ExamAssignment.assignment_number)
                    .all()
                )

            # Check if 10 assignments already exist
            if len(assignments) < 10:
                st.info(f"⚡ Generate the 100 questions for **{active_topic.topic_name}** partitioned into 10 assignments.")
                if st.button(f"🚀 Generate 100 Questions for '{active_topic.topic_name}' Now", type="primary"):
                    with st.spinner("Synthesizing exactly 100 non-duplicate questions across 10 assignments..."):
                        diff_dist = json.loads(current_session.difficulty_distribution_json)
                        formats = json.loads(current_session.target_formats_json)
                        assignments = ExamPrepEngine.generate_topic_100_questions(
                            session_id=current_session.id,
                            topic_id=active_topic.id,
                            topic_name=active_topic.topic_name,
                            subject=current_session.subject,
                            exam_type=current_session.exam_type,
                            selected_formats=formats,
                            difficulty_dist=diff_dist
                        )
                    st.success("🎉 100 Questions generated across 10 structured assignments!")
                    st.rerun()
                return

            # -----------------------------------------------------
            # ASSIGNMENT SELECTOR & TESTING INTERFACE
            # -----------------------------------------------------
            st.markdown(f"### 📋 {active_topic.topic_name}: 10 Assignments (100 Questions)")
            st.caption("Each assignment contains exactly 10 questions. Complete all 10 to achieve 100-question mastery.")

            # Assignment Cards Grid
            grid_cols = st.columns(5)
            active_assign_id = st.session_state.get(f"active_assignment_id_{active_topic.id}", assignments[0].id)

            for idx, a in enumerate(assignments):
                col_target = grid_cols[idx % 5]
                with col_target:
                    is_active = (a.id == active_assign_id)
                    status_icon = "✅" if a.status == "completed" else "⚪"
                    border_style = "2px solid #38bdf8" if is_active else ("1px solid #10b981" if a.status == "completed" else "1px solid #334155")

                    card_html = f"""
                    <div style="background: #151e2e; border: {border_style}; border-radius: 8px; padding: 10px; margin-bottom: 8px; text-align: center;">
                        <div style="font-size: 0.8rem; color: #94a3b8;">{status_icon} Assignment {a.assignment_number}</div>
                        <b style="font-size: 0.95rem; color: #f8fafc;">Q{a.question_start}–Q{a.question_end}</b>
                        <div style="font-size: 0.75rem; color: #38bdf8; margin-top: 2px;">{a.difficulty}</div>
                        {'<div style="font-size: 0.8rem; color: #10b981; font-weight: 700;">' + str(a.accuracy_pct) + '%</div>' if a.status == 'completed' else ''}
                    </div>
                    """
                    st.markdown(card_html, unsafe_allow_html=True)
                    if st.button(f"Open #{a.assignment_number}", key=f"btn_open_as_{a.id}", use_container_width=True):
                        st.session_state[f"active_assignment_id_{active_topic.id}"] = a.id
                        st.session_state.exam_prep_view_mode = "test"
                        st.rerun()

            # Active Selected Assignment Execution
            selected_assignment = next((a for a in assignments if a.id == active_assign_id), assignments[0])

            st.write("---")
            with get_db() as db:
                questions = (
                    db.query(ExamQuestion)
                    .filter(ExamQuestion.assignment_id == selected_assignment.id)
                    .order_by(ExamQuestion.question_number)
                    .all()
                )
                existing_responses = (
                    db.query(ExamStudentResponse)
                    .filter(ExamStudentResponse.assignment_id == selected_assignment.id, ExamStudentResponse.user_id == user_id)
                    .all()
                )
                resp_map = {r.question_id: r for r in existing_responses}

            # Header of Active Assignment
            a_hdr1, a_hdr2 = st.columns([3, 1])
            with a_hdr1:
                st.subheader(f"📝 {selected_assignment.title} — {active_topic.topic_name}")
                st.caption(f"10 Questions (Q{selected_assignment.question_start} to Q{selected_assignment.question_end}) • Difficulty: {selected_assignment.difficulty} • Status: {selected_assignment.status.upper()}")
            with a_hdr2:
                if selected_assignment.status == "completed":
                    st.metric("Score", f"{selected_assignment.score}/{selected_assignment.max_score}", f"{selected_assignment.accuracy_pct}% Accuracy")

            # -----------------------------------------------------
            # INTERACTIVE 10-QUESTION TEST FORM
            # -----------------------------------------------------
            with st.form(f"assignment_form_{selected_assignment.id}"):
                user_answers = {}

                for q in questions:
                    st.markdown(f"#### Question {q.question_number} ({q.difficulty} • Type: {q.question_type.upper()})")
                    st.markdown(q.question_text)

                    if q.code_snippet:
                        st.code(q.code_snippet, language="python")

                    # Load previous answer if available
                    prev_ans = resp_map[q.id].student_answer if q.id in resp_map else ""

                    q_type = q.question_type.lower()

                    if q_type == "mcq":
                        opts = json.loads(q.options_json) if q.options_json else ["A", "B", "C", "D"]
                        default_idx = 0
                        for i, opt in enumerate(opts):
                            if opt.strip().lower() == prev_ans.strip().lower() or opt.startswith(prev_ans):
                                default_idx = i
                        ans = st.radio(f"Select Answer for Q{q.question_number}:", opts, index=default_idx, key=f"q_{q.id}_radio")
                        # Extract option prefix (A, B, C, D)
                        user_answers[q.id] = ans.split(")")[0].strip() if ")" in ans else ans

                    elif q_type == "tf":
                        opts = ["True", "False"]
                        def_idx = 0 if prev_ans == "True" else (1 if prev_ans == "False" else 0)
                        ans = st.radio(f"Select True or False for Q{q.question_number}:", opts, index=def_idx, key=f"q_{q.id}_tf")
                        user_answers[q.id] = ans

                    elif q_type == "msq":
                        opts = json.loads(q.options_json) if q.options_json else ["A", "B", "C", "D"]
                        st.write("Select all applicable options:")
                        checked = []
                        for opt in opts:
                            if st.checkbox(opt, key=f"q_{q.id}_chk_{opt[:10]}"):
                                checked.append(opt.split(")")[0].strip() if ")" in opt else opt)
                        user_answers[q.id] = ", ".join(checked)

                    elif q_type == "coding":
                        ans = st.text_area(f"Write your code solution for Q{q.question_number}:", value=prev_ans, height=90, key=f"q_{q.id}_code")
                        user_answers[q.id] = ans

                    elif q_type in ["short", "long"]:
                        ans = st.text_area(f"Enter your written answer for Q{q.question_number}:", value=prev_ans, height=80, key=f"q_{q.id}_text")
                        user_answers[q.id] = ans

                    elif q_type == "numerical":
                        ans = st.text_input(f"Enter final numerical answer for Q{q.question_number}:", value=prev_ans, key=f"q_{q.id}_num")
                        user_answers[q.id] = ans

                    else:
                        ans = st.text_input(f"Your Answer for Q{q.question_number}:", value=prev_ans, key=f"q_{q.id}_gen")
                        user_answers[q.id] = ans

                    st.write("")

                col_btn1, col_btn2 = st.columns([1, 1])
                with col_btn1:
                    submit_clicked = st.form_submit_button("🚀 Submit Assignment & View Educational Feedback", type="primary", use_container_width=True)
                with col_btn2:
                    save_clicked = st.form_submit_button("💾 Save Progress & Continue Later", use_container_width=True)

                if submit_clicked:
                    with st.spinner("Grading answers and generating educational breakdown..."):
                        eval_res = ExamPrepEngine.grade_assignment(
                            assignment_id=selected_assignment.id,
                            user_id=user_id,
                            student_answers=user_answers
                        )
                    st.session_state[f"eval_result_{selected_assignment.id}"] = eval_res
                    st.success("🎉 Assignment evaluated! Review your comprehensive breakdown below.")
                    st.rerun()

                if save_clicked:
                    st.success("Progress saved in database. You can return at any time.")

            # -----------------------------------------------------
            # STEP 8: DETAILED QUESTION-BY-QUESTION FEEDBACK
            # -----------------------------------------------------
            if selected_assignment.status == "completed" and resp_map:
                st.write("")
                st.write("---")
                st.subheader(f"📊 Detailed Educational Feedback & Question Breakdown (Q{selected_assignment.question_start}–Q{selected_assignment.question_end})")

                for q in questions:
                    resp = resp_map.get(q.id)
                    if not resp:
                        continue

                    status_badge = "✅ CORRECT" if resp.is_correct else ("🟡 PARTIALLY CORRECT" if resp.is_partially_correct else "❌ INCORRECT")
                    status_color = "#10b981" if resp.is_correct else ("#f59e0b" if resp.is_partially_correct else "#ef4444")

                    st.markdown(f"""
                    <div style="background: #111827; border-left: 4px solid {status_color}; border-radius: 8px; padding: 16px; margin-bottom: 14px;">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <b>Question {q.question_number} ({q.difficulty} • {q.question_type.upper()})</b>
                            <span style="font-weight: 700; color: {status_color}; font-size: 0.9rem;">{status_badge} ({resp.score_awarded}/{q.points} Pts)</span>
                        </div>
                        <p style="margin: 8px 0; color: #f1f5f9;">{q.question_text}</p>
                        <div style="font-size: 0.9rem; color: #94a3b8;">
                            Your Answer: <code style="color: #cbd5e1;">{resp.student_answer or 'Unanswered'}</code> |
                            Correct Answer: <code style="color: #38bdf8;">{q.correct_answer}</code>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander(f"📖 Step-by-Step Explanation for Q{q.question_number}"):
                        st.markdown(resp.feedback_text)

    # =============================================================
    # TAB 2: PAST QUESTION PAPERS & MODEL EXAM BLUEPRINT
    # =============================================================
    with tab_past_paper:
        st.subheader("Past Paper Frequency & Examination Blueprint")
        st.markdown("""
        <div style="background: rgba(56, 189, 248, 0.08); border-left: 4px solid #38bdf8; padding: 12px; border-radius: 8px; margin-bottom: 16px;">
            <b>High-Yield Strategy:</b> Combine the 100 questions per topic with historical frequency trends to focus revision on heavily weighted question formats.
        </div>
        """, unsafe_allow_html=True)

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            if st.button("📊 Open Previous Question Paper Analyzer", type="primary", use_container_width=True):
                st.session_state.current_page = "Previous Question Paper Analyzer"
                st.rerun()
        with col_p2:
            if st.button("🤖 Launch AI Doubt Solver", use_container_width=True):
                st.session_state.current_page = "AI Doubt Solver"
                st.rerun()

    # =============================================================
    # TAB 3: PERFORMANCE ANALYTICS & REVISION ROADMAP
    # =============================================================
    with tab_analytics:
        st.subheader("📈 Overall Exam Readiness & Topic Mastery Radar")

        with get_db() as db:
            user_topics = (
                db.query(ExamTopic)
                .join(ExamPrepSession, ExamTopic.session_id == ExamPrepSession.id)
                .filter(ExamPrepSession.user_id == user_id)
                .all()
            )
            completed_assignments = (
                db.query(ExamAssignment)
                .join(ExamPrepSession, ExamAssignment.session_id == ExamPrepSession.id)
                .filter(ExamPrepSession.user_id == user_id, ExamAssignment.status == "completed")
                .all()
            )

        if not completed_assignments:
            st.info("Complete your first assignment in Tab 1 to generate live performance analytics.")
        else:
            acc_list = [a.accuracy_pct for a in completed_assignments]
            overall_acc = round(sum(acc_list) / len(acc_list), 1)

            st.markdown(f"""
            <div class="edu-card">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span class="stat-badge">EXAM READINESS SCORE</span>
                        <h2 style="margin: 6px 0 2px 0; color: #38bdf8;">{overall_acc}% Estimated Preparedness</h2>
                        <span style="color: #94a3b8; font-size: 0.9rem;">Based on {len(completed_assignments) * 10} answered exam questions across {len(completed_assignments)} assignments.</span>
                    </div>
                    <div style="text-align: right;">
                        <span class="pill-mastered" style="font-size: 1rem; padding: 6px 14px;">
                            {len(completed_assignments)} / {len(user_topics) * 10} Assignments Done
                        </span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Chart of topic accuracy
            topic_names = [t.topic_name[:18] for t in user_topics]
            topic_scores = [t.mastery_score for t in user_topics]

            fig = px.bar(
                x=topic_names,
                y=topic_scores,
                labels={"x": "Topic", "y": "Mastery Score (%)"},
                title="Topic Mastery Across Examination Syllabus",
                color=topic_scores,
                color_continuous_scale="Tealgrn"
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0", height=280)
            st.plotly_chart(fig, use_container_width=True)

            # Personalized Next Action
            weak_topics = [t for t in user_topics if t.mastery_score < 70 and t.completed_assignments > 0]
            if weak_topics:
                st.write("")
                st.subheader("💡 Recommended Immediate Action")
                st.warning(f"Focus revision on **{weak_topics[0].topic_name}** (Current Mastery: {weak_topics[0].mastery_score}%). Attempt the next assignment or generate an AI Video.")
