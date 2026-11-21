"""
EduGenius AI - Teacher & Administrator Dashboard View
Complete educator control center: Class analytics, course/lesson builder, custom quiz publishing,
and deep student roster telemetry with zero missing-column errors.
"""

import streamlit as st
import json
import plotly.express as px
from datetime import datetime
from utils.helpers import render_page_header
from database.database import get_db
from database.models import (
    User, Course, Lesson, Quiz, QuizQuestion, QuizResult,
    TopicMastery, LessonCompletion, ExamAssignment, ExamStudentResponse
)
from auth.authentication import AuthService


def render_teacher_dashboard_view():
    """Render the educator and administrator dashboard."""
    render_page_header(
        "Teacher & Administrator Control Center",
        "Author curriculum courses, deploy assessments, analyze class mastery heatmaps, and monitor student progress.",
        "👩‍🏫"
    )

    user = st.session_state.get("user", {})
    role = user.get("role", "student")

    if role not in ["teacher", "admin"]:
        st.warning(
            f"⚠️ You are currently logged in as a **{role.capitalize()}** ({user.get('full_name', 'Student')}). "
            "Switch to **Teacher (Dr. Eleanor Vance)** in Settings to modify courses, or explore below."
        )
        if st.button("🔄 Switch to Teacher Profile Now", key="btn_switch_teacher"):
            st.session_state.user = AuthService.authenticate("teacher", "teacher123")
            st.rerun()

    t_overview, t_course_builder, t_quiz_builder, t_students = st.tabs([
        "📊 Class-Wide Analytics",
        "➕ Course & Lesson Builder",
        "📝 Publish Custom Quiz",
        "👥 Student Roster & Progress"
    ])

    # =============================================================
    # TAB 1: CLASS-WIDE ANALYTICS
    # =============================================================
    with t_overview:
        try:
            with get_db() as db:
                students = db.query(User).filter(User.role == "student").all()
                total_students = len(students)
                courses = db.query(Course).all()
                total_courses = len(courses)
                published_courses = sum(1 for c in courses if getattr(c, "is_published", True))
                quizzes = db.query(Quiz).all()
                total_quizzes = len(quizzes)
                quiz_results = db.query(QuizResult).all()
                exam_assignments = db.query(ExamAssignment).all()
                completed_assignments = [a for a in exam_assignments if a.status == "completed"]

                # Compute active students (streak > 0 or has quiz/lesson activity)
                completions = db.query(LessonCompletion).all()
                active_user_ids = {c.user_id for c in completions} | {r.user_id for r in quiz_results}
                for s in students:
                    if (s.current_streak or 0) > 0 or (s.total_points or 0) > 0:
                        active_user_ids.add(s.id)
                active_students = len([s for s in students if s.id in active_user_ids])

                # Accuracy & Completion calculations
                all_scores = [float(r.accuracy_pct) for r in quiz_results if r.accuracy_pct is not None]
                for a in completed_assignments:
                    if a.accuracy_pct is not None:
                        all_scores.append(float(a.accuracy_pct))

                avg_class_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0.0
                quiz_accuracy = round(sum((r.accuracy_pct or 0.0) for r in quiz_results) / len(quiz_results), 1) if quiz_results else 0.0
                assignment_completion_rate = round((len(completed_assignments) / max(1, len(exam_assignments))) * 100, 1) if exam_assignments else 100.0

                # Difficult topics requiring review
                weak_masteries = (
                    db.query(TopicMastery)
                    .filter(TopicMastery.status == "weak")
                    .order_by(TopicMastery.mastery_score)
                    .limit(8)
                    .all()
                )

            # 4 High-level Metrics
            m1, m2, m3, m4 = st.columns(4)
            with m1:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-val">{active_students} <span style="font-size: 1rem; color: #94a3b8;">/ {total_students}</span></div>
                    <div class="metric-lbl">Active Students</div>
                </div>
                """, unsafe_allow_html=True)
            with m2:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-val">{published_courses} <span style="font-size: 1rem; color: #94a3b8;">/ {total_courses}</span></div>
                    <div class="metric-lbl">Published Courses</div>
                </div>
                """, unsafe_allow_html=True)
            with m3:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-val">{total_quizzes}</div>
                    <div class="metric-lbl">Active Quizzes</div>
                </div>
                """, unsafe_allow_html=True)
            with m4:
                st.markdown(f"""
                <div class="metric-box">
                    <div class="metric-val">{avg_class_score}%</div>
                    <div class="metric-lbl">Class Average Accuracy</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            # Secondary metrics row
            sm1, sm2, sm3 = st.columns(3)
            with sm1:
                st.markdown(f"""
                <div class="edu-card" style="padding: 14px; text-align: center;">
                    <span class="stat-badge">QUIZ ACCURACY</span>
                    <h3 style="margin: 8px 0; color: #38bdf8;">{quiz_accuracy}%</h3>
                    <span style="font-size: 0.85rem; color: #94a3b8;">Across {len(quiz_results)} student submissions</span>
                </div>
                """, unsafe_allow_html=True)
            with sm2:
                st.markdown(f"""
                <div class="edu-card" style="padding: 14px; text-align: center;">
                    <span class="stat-badge">ASSIGNMENT COMPLETIONS</span>
                    <h3 style="margin: 8px 0; color: #10b981;">{assignment_completion_rate}%</h3>
                    <span style="font-size: 0.85rem; color: #94a3b8;">{len(completed_assignments)} of {len(exam_assignments)} assignments submitted</span>
                </div>
                """, unsafe_allow_html=True)
            with sm3:
                st.markdown(f"""
                <div class="edu-card" style="padding: 14px; text-align: center;">
                    <span class="stat-badge">LESSON COMPLETIONS</span>
                    <h3 style="margin: 8px 0; color: #f59e0b;">{len(completions)}</h3>
                    <span style="font-size: 0.85rem; color: #94a3b8;">Verified curriculum milestones completed</span>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            st.subheader("⚠️ Class Difficulty Heatmap: Topics Requiring In-Class Revision")
            if not weak_masteries:
                st.success("🎉 Excellent! No critical student concept deficiencies are currently detected.")
            else:
                w_col1, w_col2 = st.columns([3, 2])
                with w_col1:
                    for wm in weak_masteries:
                        st.markdown(f"""
                        <div style="background: rgba(239, 68, 68, 0.08); border-left: 4px solid #ef4444; padding: 12px 16px; border-radius: 8px; margin-bottom: 8px;">
                            <b>{wm.topic}</b> ({wm.subject}) — Class Accuracy: <span style="color: #ef4444; font-weight: 700;">{wm.mastery_score or 0}%</span> across {wm.attempts_count or 0} quiz attempts.
                            <div style="font-size: 0.82rem; color: #94a3b8; margin-top: 2px;">
                                Recommendation: Assign review exercises or schedule a targeted revision session.
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                with w_col2:
                    try:
                        # Plotly chart of weak topics
                        topic_labels = [wm.topic[:18] + ".." if len(wm.topic) > 18 else wm.topic for wm in weak_masteries]
                        topic_scores = [float(wm.mastery_score or 0.0) for wm in weak_masteries]
                        fig = px.bar(
                            x=topic_scores,
                            y=topic_labels,
                            orientation="h",
                            labels={"x": "Accuracy (%)", "y": "Topic"},
                            title="Topic Accuracy Breakdown",
                            color=topic_scores,
                            color_continuous_scale="Reds_r"
                        )
                        fig.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)",
                            plot_bgcolor="rgba(0,0,0,0)",
                            font_color="#e2e8f0",
                            height=260,
                            margin=dict(l=10, r=10, t=35, b=10)
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as pe:
                        st.caption(f"Visual chart preview unavailable ({pe})")
        except Exception as e:
            st.error(f"Error loading Class Analytics: {e}")

    # =============================================================
    # TAB 2: COURSE & LESSON BUILDER
    # =============================================================
    with t_course_builder:
        sub_tab1, sub_tab2, sub_tab3 = st.tabs([
            "📚 Manage Courses",
            "➕ Add New Lesson",
            "🛠️ Edit Existing Lessons"
        ])

        # --- SUB-TAB 1: COURSE MANAGEMENT ---
        with sub_tab1:
            st.subheader("Educational Course Catalog & Publication")
            with get_db() as db:
                all_courses = db.query(Course).all()

            for c in all_courses:
                is_pub = getattr(c, "is_published", True)
                lesson_count = len(c.lessons) if c.lessons else 0
                st.markdown(f"""
                <div class="edu-card" style="padding: 14px 18px; margin-bottom: 10px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                        <div>
                            <span class="stat-badge">{c.category} • {c.difficulty}</span>
                            {'<span class="pill-mastered" style="margin-left: 6px;">Published</span>' if is_pub else '<span class="pill-weak" style="margin-left: 6px;">Draft / Unpublished</span>'}
                            <h3 style="margin: 6px 0 2px 0;">{c.icon} {c.title} (ID #{c.id})</h3>
                            <p style="color: #94a3b8; margin: 0; font-size: 0.9rem;">{c.description}</p>
                        </div>
                        <div style="text-align: right; min-width: 140px;">
                            <div style="font-weight: 700; color: #38bdf8; font-size: 1.2rem;">{lesson_count} Lessons</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.write("---")
            st.subheader("Create a Brand-New Course")
            with st.form("create_new_course_form"):
                cn1, cn2 = st.columns([3, 1])
                with cn1:
                    new_c_title = st.text_input("Course Title:", placeholder="e.g. Distributed Cloud Computing in Python")
                with cn2:
                    new_c_icon = st.text_input("Icon (Emoji):", value="📘")

                new_c_desc = st.text_area("Course Description & Pedagogical Goals:", placeholder="Explain what students will master in this curriculum...", height=70)

                col_c1, col_c2, col_c3 = st.columns(3)
                with col_c1:
                    new_c_cat = st.selectbox("Category / Language:", ["Python", "C", "Java", "Computer Science", "Data Structures", "Engineering"])
                with col_c2:
                    new_c_diff = st.selectbox("Difficulty:", ["Beginner", "Intermediate", "Advanced", "All Levels"])
                with col_c3:
                    new_c_pub = st.checkbox("Publish immediately to student catalog", value=True)

                if st.form_submit_button("Publish New Course to Catalog", type="primary"):
                    if not new_c_title.strip():
                        st.error("Please enter a valid course title.")
                    else:
                        with get_db() as db:
                            created_c = Course(
                                title=new_c_title.strip(),
                                description=new_c_desc.strip(),
                                category=new_c_cat,
                                difficulty=new_c_diff,
                                icon=new_c_icon,
                                created_by=user.get("id", 2),
                                is_published=new_c_pub
                            )
                            db.add(created_c)
                            db.flush()
                            new_id = created_c.id
                        st.success(f"🎉 Course '{new_c_title}' successfully published with ID #{new_id}!")
                        st.rerun()

        # --- SUB-TAB 2: ADD NEW LESSON ---
        with sub_tab2:
            st.subheader("Add a Structured Lesson to an Existing Course")
            with get_db() as db:
                courses_for_lesson = db.query(Course).all()

            if not courses_for_lesson:
                st.warning("No courses available. Please create a course first.")
            else:
                with st.form("add_lesson_full_form"):
                    target_course_idx = st.selectbox(
                        "Target Course:",
                        range(len(courses_for_lesson)),
                        format_func=lambda i: f"{courses_for_lesson[i].icon} {courses_for_lesson[i].title} ({courses_for_lesson[i].category})"
                    )
                    sel_course = courses_for_lesson[target_course_idx]

                    col_lt1, col_lt2 = st.columns([2, 1])
                    with col_lt1:
                        new_l_title = st.text_input("Lesson Title:", placeholder="e.g. Memory Layout & Stack vs Heap")
                    with col_lt2:
                        new_l_diff = st.selectbox("Lesson Difficulty:", ["Beginner", "Intermediate", "Advanced"], index=1)

                    col_mod1, col_mod2 = st.columns([2, 1])
                    with col_mod1:
                        new_l_mod = st.text_input("Module Name:", value="Module 1: Core Systems Fundamentals")
                    with col_mod2:
                        new_l_mod_order = st.number_input("Module Order:", min_value=1, max_value=50, value=1)

                    new_l_desc = st.text_area("Lesson Summary & Concept Overview:", height=70)
                    new_l_content = st.text_area("Detailed Markdown Lesson Content:", placeholder="Provide comprehensive technical explanations, analogies, and formulas...", height=120)
                    new_l_code = st.text_area("Executable Code Example:", placeholder="// Runnable code snippet\npublic class Demo { ... }", height=100)

                    col_ld1, col_ld2 = st.columns(2)
                    with col_ld1:
                        new_l_dur = st.number_input("Duration (minutes):", min_value=5, max_value=120, value=15)
                    with col_ld2:
                        new_l_lang = st.selectbox("Programming Language:", ["Python", "C", "Java", "Pseudocode"], index=0)

                    new_l_objectives = st.text_input("Learning Objectives (comma-separated):", value="Understand memory frames, avoid leaks, write safe code")

                    if st.form_submit_button("Add Lesson to Course", type="primary"):
                        if not new_l_title.strip():
                            st.error("Lesson Title is required.")
                        else:
                            with get_db() as db:
                                curr_count = db.query(Lesson).filter(Lesson.course_id == sel_course.id).count()
                                obj_list = [o.strip() for o in new_l_objectives.split(",") if o.strip()]

                                # Construct rich metadata dictionary
                                rich_metadata = {
                                    "title": new_l_title.strip(),
                                    "module_title": new_l_mod.strip(),
                                    "language": new_l_lang,
                                    "order": curr_count + 1,
                                    "duration_min": new_l_dur,
                                    "objectives": obj_list,
                                    "concept_summary": new_l_desc.strip(),
                                    "beginner_explanation": new_l_desc.strip(),
                                    "detailed_explanation": new_l_content.strip(),
                                    "analogy": "Mental model for understanding this concept.",
                                    "syntax": f"// Syntax for {new_l_title.strip()}",
                                    "code_example": new_l_code.strip(),
                                    "line_by_line": ["Line-by-line explanation of core execution steps."],
                                    "expected_output": "Execution successful!",
                                    "common_mistakes": ["Verify variable types and memory bounds."],
                                    "practical_exercises": [f"Exercise: Write a program applying {new_l_title.strip()}."],
                                    "challenge_question": f"Challenge: Optimize {new_l_title.strip()} for O(1) space complexity.",
                                    "quiz": {
                                        "question": f"What is the primary role of {new_l_title.strip()}?",
                                        "options": ["Enforces predictable program behavior", "Disables memory bounds", "Stops background processes", "None of the above"],
                                        "correct_answer": 0,
                                        "explanation": f"{new_l_title.strip()} structures program logic safely."
                                    },
                                    "points_reward": 50
                                }

                                new_lesson_obj = Lesson(
                                    course_id=sel_course.id,
                                    title=new_l_title.strip(),
                                    description=new_l_desc.strip(),
                                    order=curr_count + 1,
                                    content=new_l_content.strip() or new_l_desc.strip(),
                                    code_example=new_l_code.strip(),
                                    programming_language=new_l_lang,
                                    duration_min=new_l_dur,
                                    key_points_json=json.dumps(obj_list),
                                    module_name=new_l_mod.strip(),
                                    module_order=new_l_mod_order,
                                    difficulty_level=new_l_diff,
                                    lesson_metadata_json=json.dumps(rich_metadata)
                                )
                                db.add(new_lesson_obj)
                                db.flush()
                            st.success(f"🎉 Lesson '{new_l_title}' successfully added to '{sel_course.title}'!")
                            st.rerun()

        # --- SUB-TAB 3: EDIT EXISTING LESSONS ---
        with sub_tab3:
            st.subheader("Edit or Reorganize Existing Lessons")
            with get_db() as db:
                courses_to_edit = db.query(Course).all()

            if courses_to_edit:
                c_edit_idx = st.selectbox(
                    "Choose Course to Inspect:",
                    range(len(courses_to_edit)),
                    format_func=lambda i: f"{courses_to_edit[i].title} ({len(getattr(courses_to_edit[i], 'lessons', []))} lessons)",
                    key="sb_edit_course"
                )
                safe_c_idx = min(len(courses_to_edit) - 1, max(0, c_edit_idx if c_edit_idx is not None else 0))
                inspect_course = courses_to_edit[safe_c_idx]

                with get_db() as db:
                    lessons_list = db.query(Lesson).filter(Lesson.course_id == inspect_course.id).order_by(Lesson.order).all()

                if lessons_list:
                    l_edit_idx = st.selectbox(
                        "Select Lesson to Edit:",
                        range(len(lessons_list)),
                        format_func=lambda i: f"{lessons_list[i].order}. {lessons_list[i].title} [{lessons_list[i].module_name or 'General'}]",
                        key="sb_edit_lesson"
                    )
                    safe_l_idx = min(len(lessons_list) - 1, max(0, l_edit_idx if l_edit_idx is not None else 0))
                    sel_l = lessons_list[safe_l_idx]

                    with st.form("edit_lesson_form"):
                        ed_title = st.text_input("Lesson Title:", value=sel_l.title)
                        ed_mod = st.text_input("Module Name:", value=sel_l.module_name or "Module 1")
                        ed_diff = st.selectbox(
                            "Difficulty:",
                            ["Beginner", "Intermediate", "Advanced"],
                            index=["Beginner", "Intermediate", "Advanced"].index(sel_l.difficulty_level) if sel_l.difficulty_level in ["Beginner", "Intermediate", "Advanced"] else 0
                        )
                        ed_content = st.text_area("Lesson Content:", value=sel_l.content or "", height=100)
                        ed_code = st.text_area("Code Demonstration:", value=sel_l.code_example or "", height=80)
                        dur_val = max(5, min(120, int(sel_l.duration_min or 15)))
                        ed_dur = st.number_input("Duration (minutes):", min_value=5, max_value=120, value=dur_val)

                        if st.form_submit_button("Save Lesson Changes", type="primary"):
                            with get_db() as db:
                                l_to_update = db.query(Lesson).filter(Lesson.id == sel_l.id).first()
                                if l_to_update:
                                    l_to_update.title = ed_title
                                    l_to_update.module_name = ed_mod
                                    l_to_update.difficulty_level = ed_diff
                                    l_to_update.content = ed_content
                                    l_to_update.code_example = ed_code
                                    l_to_update.duration_min = ed_dur
                                    db.flush()
                            st.success(f"Changes to lesson #{sel_l.id} saved successfully!")
                            st.rerun()

    # =============================================================
    # TAB 3: PUBLISH CUSTOM QUIZ
    # =============================================================
    with t_quiz_builder:
        st.subheader("Publish Custom Assessment or Examination")
        qz_tab1, qz_tab2 = st.tabs(["📝 Author New Quiz", "📋 Student Submissions Log"])

        with qz_tab1:
            quiz_mode = st.radio("Authoring Mode:", ["Manual Question Authoring", "AI-Assisted Question Generator"], horizontal=True)

            with get_db() as db:
                available_courses = db.query(Course).all()

            with st.form("publish_quiz_form"):
                col_qz1, col_qz2 = st.columns([2, 1])
                with col_qz1:
                    q_title = st.text_input("Quiz Title:", placeholder="e.g., Mid-Term Diagnostic on Java OOP & Inheritance")
                    q_topic = st.text_input("Topic Area:", placeholder="e.g., Polymorphism and Abstract Classes")
                with col_qz2:
                    q_subj = st.selectbox("Subject:", ["Python", "C", "Java", "Data Structures", "Engineering"])
                    q_diff = st.selectbox("Difficulty:", ["Easy", "Medium", "Hard"])

                col_qt1, col_qt2 = st.columns(2)
                with col_qt1:
                    q_time_limit = st.number_input("Time Limit (minutes):", min_value=5, max_value=180, value=15)
                with col_qt2:
                    q_points_per_q = st.number_input("Points Per Question:", min_value=1, max_value=50, value=10)

                st.write("---")
                if quiz_mode == "Manual Question Authoring":
                    st.markdown("#### Question 1 Details")
                    mq_text = st.text_area("Question Text:", placeholder="e.g. Which keyword prevents a Java class from being extended?")
                    mq_type = st.selectbox("Question Type:", ["mcq", "tf", "fill", "short"])

                    mq_opt_a = st.text_input("Option A:", value="final")
                    mq_opt_b = st.text_input("Option B:", value="abstract")
                    mq_opt_c = st.text_input("Option C:", value="static")
                    mq_opt_d = st.text_input("Option D:", value="synchronized")

                    mq_correct = st.text_input("Correct Answer (Option A, B, C, D or exact text):", value="final")
                    mq_expl = st.text_area("Detailed Pedagogical Explanation:", value="The 'final' keyword prevents inheritance when applied to a class.", height=60)
                else:
                    st.markdown("#### AI Auto-Generation Settings")
                    ai_q_count = st.slider("Number of Questions to Auto-Synthesize:", min_value=3, max_value=15, value=5)

                if st.form_submit_button("Deploy & Publish Assessment to Students", type="primary"):
                    if not q_title.strip() or not q_topic.strip():
                        st.error("Please provide both a Quiz Title and Topic Area.")
                    else:
                        with get_db() as db:
                            new_quiz = Quiz(
                                title=q_title.strip(),
                                topic=q_topic.strip(),
                                subject=q_subj,
                                difficulty=q_diff,
                                time_limit_min=q_time_limit,
                                total_questions=1 if quiz_mode == "Manual Question Authoring" else ai_q_count,
                                created_by=user.get("id", 2)
                            )
                            db.add(new_quiz)
                            db.flush()
                            quiz_id = new_quiz.id

                            if quiz_mode == "Manual Question Authoring":
                                options_list = [mq_opt_a, mq_opt_b, mq_opt_c, mq_opt_d] if mq_type == "mcq" else (["True", "False"] if mq_type == "tf" else [])
                                q_obj = QuizQuestion(
                                    quiz_id=quiz_id,
                                    question_text=mq_text.strip(),
                                    question_type=mq_type,
                                    options_json=json.dumps(options_list),
                                    correct_answer=mq_correct.strip(),
                                    explanation=mq_expl.strip(),
                                    points=q_points_per_q
                                )
                                db.add(q_obj)
                            else:
                                from ai_engine.question_generator import QuestionGenerator
                                qg = QuestionGenerator()
                                q_specs = qg._generate_fallback_questions(q_topic, q_subj, q_diff, ai_q_count)
                                for spec in q_specs:
                                    db.add(QuizQuestion(
                                        quiz_id=quiz_id,
                                        question_text=spec["question_text"],
                                        question_type=spec.get("question_type", "mcq"),
                                        options_json=json.dumps(spec.get("options", [])),
                                        correct_answer=spec["correct_answer"],
                                        explanation=spec.get("explanation", ""),
                                        points=q_points_per_q
                                    ))
                            db.flush()
                        st.success(f"🎉 Assessment '{q_title}' (Quiz #{quiz_id}) successfully published!")
                        st.rerun()

        with qz_tab2:
            st.subheader("Student Submissions & Score Log")
            with get_db() as db:
                submissions = (
                    db.query(QuizResult, User, Quiz)
                    .join(User, QuizResult.user_id == User.id)
                    .join(Quiz, QuizResult.quiz_id == Quiz.id)
                    .order_by(QuizResult.submitted_at.desc())
                    .all()
                )

            if not submissions:
                st.info("No student quiz submissions logged yet.")
            else:
                for res, st_user, qz in submissions:
                    acc_color = "#10b981" if res.accuracy_pct >= 80 else ("#f59e0b" if res.accuracy_pct >= 50 else "#ef4444")
                    st.markdown(f"""
                    <div class="edu-card" style="padding: 12px 18px; margin-bottom: 8px;">
                        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                            <div>
                                <b>{st_user.full_name}</b> ({st_user.username}) — <i>{qz.title}</i>
                                <div style="color: #94a3b8; font-size: 0.85rem;">
                                    Subject: {qz.subject} • Submitted: {res.submitted_at.strftime('%Y-%m-%d %H:%M') if res.submitted_at else 'Recent'} • Time: {res.time_spent_sec}s
                                </div>
                            </div>
                            <div style="text-align: right;">
                                <span style="font-weight: 700; font-size: 1.1rem; color: {acc_color};">
                                    {res.score}/{res.max_score} ({res.accuracy_pct}%)
                                </span>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

    # =============================================================
    # TAB 4: STUDENT ROSTER & INDIVIDUAL PROGRESS
    # =============================================================
    with t_students:
        try:
            st.subheader("Registered Student Roster & Individual Analytics")
            with get_db() as db:
                students = db.query(User).filter(User.role == "student").all()

            if not students:
                st.info("ℹ️ No registered student profiles found in the database yet.")
            else:
                # Student selector for detailed drill-down
                sel_student_idx = st.selectbox(
                    "Select Student Profile for Deep Drill-Down:",
                    range(len(students)),
                    format_func=lambda i: f"👤 {students[i].full_name or students[i].username} (@{students[i].username}) — {students[i].total_points or 0} XP"
                )
                safe_st_idx = min(len(students) - 1, max(0, sel_student_idx if sel_student_idx is not None else 0))
                target_student = students[safe_st_idx]

                with get_db() as db:
                    s_completions = (
                        db.query(LessonCompletion, Lesson, Course)
                        .join(Lesson, LessonCompletion.lesson_id == Lesson.id)
                        .join(Course, Lesson.course_id == Course.id)
                        .filter(LessonCompletion.user_id == target_student.id)
                        .order_by(LessonCompletion.completed_at.desc())
                        .all()
                    )
                    s_results = (
                        db.query(QuizResult, Quiz)
                        .join(Quiz, QuizResult.quiz_id == Quiz.id)
                        .filter(QuizResult.user_id == target_student.id)
                        .order_by(QuizResult.submitted_at.desc())
                        .all()
                    )
                    s_masteries = (
                        db.query(TopicMastery)
                        .filter(TopicMastery.user_id == target_student.id)
                        .all()
                    )
                    s_weak = [m for m in s_masteries if m.status == "weak"]
                    s_strong = [m for m in s_masteries if m.status == "mastered"]

                # Student Summary Header
                st.markdown(f"""
                <div class="edu-card" style="padding: 18px; margin-bottom: 16px;">
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                        <div>
                            <h2 style="margin: 0 0 4px 0;">👤 {target_student.full_name or target_student.username}</h2>
                            <div style="color: #94a3b8; font-size: 0.9rem;">
                                Username: <b>@{target_student.username}</b> | Email: <b>{target_student.email}</b> | Level: <b>{target_student.learning_level}</b>
                            </div>
                            <div style="margin-top: 6px;">
                                <span class="stat-badge">🔥 {target_student.current_streak or 1} Day Streak (Best: {target_student.highest_streak or 1})</span>
                                <span class="pill-mastered" style="margin-left: 6px;">⭐ {target_student.total_points or 0} Total XP</span>
                            </div>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-size: 1.4rem; font-weight: 700; color: #38bdf8;">
                                {len(s_completions)} Lessons Completed
                            </div>
                            <div style="font-size: 0.85rem; color: #94a3b8;">
                                {len(s_results)} Quizzes Taken | {len(s_weak)} Weak Areas
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                sd1, sd2 = st.columns(2)
                with sd1:
                    st.markdown("#### 📖 Completed Lessons History")
                    if not s_completions:
                        st.info("No completed lessons on record.")
                    else:
                        for comp, l, c in s_completions[:8]:
                            st.markdown(f"""
                            <div style="background: #151e2e; border: 1px solid #334155; padding: 10px 14px; border-radius: 6px; margin-bottom: 6px;">
                                <b>{l.order}. {l.title}</b> ({c.category})
                                <div style="font-size: 0.8rem; color: #94a3b8;">Module: {l.module_name or 'General'} • Completed: {comp.completed_at.strftime('%Y-%m-%d %H:%M') if comp.completed_at else 'Recent'}</div>
                            </div>
                            """, unsafe_allow_html=True)

                with sd2:
                    st.markdown("#### 🎯 Diagnostic Quiz History")
                    if not s_results:
                        st.info("No quiz submissions on record.")
                    else:
                        for qres, qz in s_results[:8]:
                            acc_pct = qres.accuracy_pct or 0.0
                            st.markdown(f"""
                            <div style="background: #151e2e; border: 1px solid #334155; padding: 10px 14px; border-radius: 6px; margin-bottom: 6px; display: flex; justify-content: space-between; align-items: center;">
                                <div>
                                    <b>{qz.title}</b>
                                    <div style="font-size: 0.8rem; color: #94a3b8;">{qz.subject} • {qres.submitted_at.strftime('%Y-%m-%d %H:%M') if qres.submitted_at else 'Recent'}</div>
                                </div>
                                <div style="text-align: right; font-weight: 700; color: {'#10b981' if acc_pct >= 80 else '#f59e0b'};">
                                    {qres.score}/{qres.max_score} ({acc_pct}%)
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                # Topic Mastery Breakdown
                st.write("")
                st.markdown("#### 🧠 Knowledge Mastery Radar")
                if not s_masteries:
                    st.info("No topic masteries recorded for this student yet.")
                else:
                    tm_cols = st.columns(3)
                    for idx, tm in enumerate(s_masteries):
                        with tm_cols[idx % 3]:
                            status_col = "#10b981" if tm.status == "mastered" else ("#f59e0b" if tm.status == "improving" else "#ef4444")
                            st.markdown(f"""
                            <div style="background: #0f172a; border-left: 4px solid {status_col}; padding: 10px 14px; border-radius: 6px; margin-bottom: 8px;">
                                <b style="font-size: 0.95rem;">{tm.topic}</b>
                                <div style="font-size: 0.8rem; color: #94a3b8;">{tm.subject} • Score: <b>{tm.mastery_score}%</b> ({tm.status.upper()})</div>
                            </div>
                            """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading Student Roster: {e}")
