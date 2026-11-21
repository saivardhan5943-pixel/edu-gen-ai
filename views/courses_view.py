"""
EduGenius AI - Comprehensive Curriculum & Interactive Courses View
Browse 909 structured lessons across Python (23 modules), C (19 modules), and Java (20 modules).
Full 15-point structured learning experience, expandable module trees, search, filter, quizzes, and AI Tutor.
"""

import streamlit as st
import json
from utils.helpers import render_page_header
from database.database import get_db
from database.models import Course, Lesson, LessonCompletion
from auth.authentication import AuthService
from curriculum.curriculum_service import CurriculumService


def render_courses_view():
    """Render comprehensive multi-language curriculum with 15-point structured lessons."""
    render_page_header(
        "My Courses & Complete Curriculum",
        "Master Python, C, and Java from scratch to advanced systems engineering with 909 structured lessons.",
        "📘"
    )

    user_id = st.session_state.get("user", {}).get("id", 1)

    # 1. Language Selection Pills
    languages = ["Python", "C", "Java"]
    default_lang_idx = 0
    if "curriculum_selected_lang" in st.session_state and st.session_state.curriculum_selected_lang in languages:
        default_lang_idx = languages.index(st.session_state.curriculum_selected_lang)

    col_lang, _ = st.columns([2, 1])
    with col_lang:
        selected_lang = st.radio(
            "Select Programming Curriculum:",
            languages,
            index=default_lang_idx,
            horizontal=True,
            key="radio_curriculum_lang"
        )
    st.session_state.curriculum_selected_lang = selected_lang

    # 2. Fetch Progress & Telemetry for Selected Language
    progress = CurriculumService.get_language_progress(user_id, selected_lang)
    completed_ids = progress["completed_ids"]
    total_lessons = progress["total_lessons"]
    completed_count = progress["completed_count"]
    progress_pct = progress["progress_pct"]

    # Retrieve Course Record
    course = CurriculumService.get_course_for_language(selected_lang)
    course_icon = course.icon if course else "💻"
    course_title = course.title if course else f"{selected_lang} Complete Curriculum"
    course_desc = course.description if course else f"Master {selected_lang} programming from beginner to advanced."

    # 3. Overall Language Mastery Header Card
    st.markdown(f"""
    <div class="edu-card">
        <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;">
            <div>
                <span class="stat-badge">{selected_lang.upper()} • BEGINNER TO ADVANCED</span>
                <h2 style="margin: 8px 0 4px 0;">{course_icon} {course_title}</h2>
                <p style="color: #94a3b8; margin: 0; max-width: 650px;">{course_desc}</p>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.8rem; font-weight: 700; color: #38bdf8;">
                    {completed_count} / {total_lessons}
                </div>
                <div style="font-size: 0.85rem; color: #94a3b8;">Lessons Completed ({progress_pct}%)</div>
                <div style="font-size: 0.85rem; color: #10b981; margin-top: 4px; font-weight: 600;">
                    ⭐ +{completed_count * 50} XP Earned
                </div>
            </div>
        </div>
        <div style="margin-top: 14px; background: #1e293b; height: 10px; border-radius: 5px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, #38bdf8 0%, #10b981 100%); width: {progress_pct}%; height: 100%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # 4. Search and Filter Bar
    st.write("")
    f1, f2, f3 = st.columns([2, 1, 1])
    with f1:
        search_query = st.text_input(
            "🔍 Search Lessons or Concepts",
            placeholder="e.g. Loops, Pointers, Arrays, Polymorphism, Streams...",
            key="curriculum_search_query"
        )
    with f2:
        diff_filter = st.selectbox(
            "Difficulty Level",
            ["All Levels", "Beginner", "Intermediate", "Advanced"],
            key="curriculum_diff_filter"
        )
    with f3:
        status_filter = st.selectbox(
            "Status",
            ["All Lessons", "Incomplete", "Completed"],
            key="curriculum_status_filter"
        )

    # Get All Hierarchical Modules
    modules_data = CurriculumService.get_modules_with_lessons(user_id, selected_lang)
    filtered_modules = CurriculumService.filter_lessons(
        modules_data,
        query=search_query,
        difficulty="All" if diff_filter == "All Levels" else diff_filter,
        status="All" if status_filter == "All Lessons" else status_filter
    )

    if not filtered_modules:
        st.warning(f"No lessons matched your filter criteria in {selected_lang}. Try clearing your search keyword.")
        return

    # Determine Active Selected Lesson
    all_filtered_lessons = []
    for m in filtered_modules:
        for l in m["lessons"]:
            all_filtered_lessons.append(l)

    if not all_filtered_lessons:
        st.info("No lessons found matching criteria.")
        return

    # Keep active lesson in session_state
    session_key = f"active_lesson_id_{selected_lang}"
    if session_key not in st.session_state or not any(l["id"] == st.session_state[session_key] for l in all_filtered_lessons):
        st.session_state[session_key] = all_filtered_lessons[0]["id"]

    current_lesson_id = st.session_state[session_key]

    # Find current lesson index in filtered list for Next/Prev
    current_idx = 0
    for idx, l in enumerate(all_filtered_lessons):
        if l["id"] == current_lesson_id:
            current_idx = idx
            break

    # 5. Two-Column Layout: Left (Curriculum Module Navigator) | Right (Structured 15-Point Lesson)
    col_nav, col_content = st.columns([1, 2])

    # =========================================================
    # LEFT COLUMN: MODULE TREE & EXPANDABLE ACCORDIONS
    # =========================================================
    with col_nav:
        st.markdown(f"### 📚 Modules ({len(filtered_modules)})")
        st.caption(f"Showing {len(all_filtered_lessons)} lessons across {len(filtered_modules)} modules")

        for mod in filtered_modules:
            mod_title = mod["module_title"]
            mod_done = mod["completed_lessons"]
            mod_total = mod["total_lessons"]
            mod_diff = mod["difficulty"]
            is_mod_complete = (mod_done == mod_total and mod_total > 0)

            # Check if current lesson is in this module
            contains_active = any(l["id"] == current_lesson_id for l in mod["lessons"])

            expander_title = f"{'✅ ' if is_mod_complete else ''}{mod_title} ({mod_done}/{mod_total})"

            with st.expander(expander_title, expanded=contains_active):
                st.caption(f"Tier: **{mod_diff}** | Progress: **{mod_done}/{mod_total}** ({mod['progress_pct']}%)")

                for lesson_item in mod["lessons"]:
                    l_id = lesson_item["id"]
                    l_order = lesson_item["order"]
                    l_title = lesson_item["title"]
                    l_done = lesson_item["completed"]
                    is_active = (l_id == current_lesson_id)

                    btn_prefix = "👉 " if is_active else ("✅ " if l_done else "⚪ ")
                    btn_label = f"{btn_prefix}{l_order}. {l_title}"

                    if st.button(btn_label, key=f"sel_l_{l_id}", use_container_width=True):
                        st.session_state[session_key] = l_id
                        st.rerun()

    # =========================================================
    # RIGHT COLUMN: COMPLETE 15-POINT STRUCTURED LESSON EXPERIENCE
    # =========================================================
    with col_content:
        lesson_record = CurriculumService.get_lesson_by_id(current_lesson_id)
        if not lesson_record:
            st.error("Unable to load the requested lesson record.")
            return

        rich_data = CurriculumService.get_lesson_rich_content(lesson_record)
        is_completed = (lesson_record.id in completed_ids)

        # Breadcrumbs
        st.markdown(f"""
        <div style="color: #64748b; font-size: 0.85rem; margin-bottom: 6px;">
            <span>{selected_lang}</span> &gt; <span>{rich_data.get('module_title', lesson_record.module_name)}</span> &gt; <span style="color: #38bdf8;">Lesson {lesson_record.order}</span>
        </div>
        """, unsafe_allow_html=True)

        # Lesson Title & Status Badges
        header_col, nav_btn_col = st.columns([2, 1])
        with header_col:
            st.markdown(f"## 📖 {lesson_record.order}. {rich_data['title']}")
            status_badge = '<span class="pill-mastered" style="padding: 4px 10px;">✅ Completed</span>' if is_completed else '<span class="pill-improving" style="padding: 4px 10px;">⚪ In Progress</span>'
            diff_badge = f'<span class="stat-badge">{rich_data.get("difficulty_level", lesson_record.difficulty_level or "Beginner")}</span>'
            st.markdown(f"{status_badge} &nbsp; {diff_badge} &nbsp; <span style='color: #94a3b8; font-size: 0.85rem;'>⏱️ ~{rich_data.get('duration_min', 15)} mins</span>", unsafe_allow_html=True)

        with nav_btn_col:
            p_col, n_col = st.columns(2)
            with p_col:
                if st.button("⬅️ Prev", key="btn_prev_lesson", disabled=(current_idx == 0), use_container_width=True):
                    st.session_state[session_key] = all_filtered_lessons[current_idx - 1]["id"]
                    st.rerun()
            with n_col:
                if st.button("Next ➡️", key="btn_next_lesson", disabled=(current_idx == len(all_filtered_lessons) - 1), use_container_width=True):
                    st.session_state[session_key] = all_filtered_lessons[current_idx + 1]["id"]
                    st.rerun()

        st.write("")

        # 4 Organized Tabs for the 15 Required Structured Components
        tab1, tab2, tab3, tab4 = st.tabs([
            "📖 1. Concept & Theory",
            "💻 2. Syntax & Code Lab",
            "🛠️ 3. Exercises & Challenge",
            "🎯 4. Diagnostic Quiz"
        ])

        # ---------------------------------------------------------
        # TAB 1: CONCEPT & THEORY (Req 1, 2, 3, 4, 5, 6)
        # ---------------------------------------------------------
        with tab1:
            st.markdown("#### 🎯 Learning Objectives")
            for obj in rich_data.get("objectives", []):
                st.markdown(f"- {obj}")

            st.write("")
            st.markdown("#### 💡 Real-World Analogy")
            st.markdown(f"""
            <div class="edu-card" style="border-left: 4px solid #f59e0b; background: #1a2234; padding: 16px;">
                {rich_data.get('analogy', 'Practical mental model for understanding this concept.')}
            </div>
            """, unsafe_allow_html=True)

            st.write("")
            st.markdown("#### 🌱 Beginner-Friendly Explanation")
            st.markdown(rich_data.get("beginner_explanation", ""))

            st.write("")
            st.markdown("#### 🔬 Detailed Technical Explanation & Architecture")
            st.markdown(rich_data.get("detailed_explanation", ""))

        # ---------------------------------------------------------
        # TAB 2: SYNTAX & CODE DEMONSTRATION (Req 7, 8, 9, 10, 11)
        # ---------------------------------------------------------
        with tab2:
            st.markdown("#### 📝 Formal Syntax Reference")
            st.code(rich_data.get("syntax", ""), language=selected_lang.lower())

            st.write("")
            st.markdown("#### 💻 Code Demonstration")
            st.code(rich_data.get("code_example", ""), language=selected_lang.lower())

            # Line-by-Line Code Breakdown
            st.markdown("#### 🔍 Line-by-Line Code Explanation")
            for line_desc in rich_data.get("line_by_line", []):
                st.markdown(f"- {line_desc}")

            st.write("")
            st.markdown("#### 🖥️ Expected Output")
            st.code(rich_data.get("expected_output", ""), language="text")

            st.write("")
            st.markdown("#### ⚠️ Common Mistakes to Avoid")
            for mistake in rich_data.get("common_mistakes", []):
                st.markdown(f"- {mistake}")

            st.write("")
            # Direct Practice Action Buttons
            act1, act2 = st.columns(2)
            with act1:
                if st.button("🚀 Practice Live in Programming Lab", key=f"btn_lab_transfer_{current_lesson_id}", use_container_width=True):
                    st.session_state.code_editor_prefill = rich_data.get("code_example", "")
                    st.session_state.code_editor_lang = selected_lang
                    st.session_state.current_page = "Programming Learning Lab"
                    st.rerun()
            with act2:
                if st.button("🎬 Generate Video on This Concept", key=f"btn_vid_transfer_{current_lesson_id}", use_container_width=True):
                    st.session_state.video_topic_preset = f"{selected_lang}: {rich_data['title']}"
                    st.session_state.current_page = "AI Video Generator"
                    st.rerun()

        # ---------------------------------------------------------
        # TAB 3: PRACTICAL EXERCISES & CHALLENGE (Req 12, 13)
        # ---------------------------------------------------------
        with tab3:
            st.markdown("#### ✍️ Practical Hands-on Exercises")
            for idx, ex in enumerate(rich_data.get("practical_exercises", []), 1):
                st.markdown(f"""
                <div class="edu-card" style="margin-bottom: 12px; padding: 14px 18px;">
                    {ex}
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            st.markdown("#### 🏆 Architectural Challenge Question")
            st.markdown(f"""
            <div class="edu-card" style="border-left: 4px solid #ec4899; padding: 16px;">
                {rich_data.get('challenge_question', 'Analyze performance under scaling conditions.')}
            </div>
            """, unsafe_allow_html=True)

            with st.expander("💡 View Solution Hints & Architectural Tips"):
                st.info(
                    f"**Hint for {rich_data['title']}:** Consider edge-case validation, memory footprint, "
                    f"and whether an algorithmic approach with $O(n)$ or $O(1)$ space/time complexity is achievable in {selected_lang}."
                )

        # ---------------------------------------------------------
        # TAB 4: LESSON DIAGNOSTIC QUIZ (Req 14)
        # ---------------------------------------------------------
        with tab4:
            quiz_data = rich_data.get("quiz", {})
            st.markdown(f"#### 🎯 Diagnostic Question\n\n**{quiz_data.get('question', '')}**")

            options = quiz_data.get("options", [])
            quiz_key = f"quiz_choice_{current_lesson_id}"

            selected_option = st.radio("Choose the correct answer:", options, key=quiz_key)
            selected_idx = options.index(selected_option) if selected_option in options else -1

            if st.button("Submit Quiz Answer", key=f"btn_quiz_sub_{current_lesson_id}", type="primary"):
                correct_idx = quiz_data.get("correct_answer", 0)
                if selected_idx == correct_idx:
                    st.success("🎉 **Correct! Outstanding Work.**")
                    st.markdown(f"**Explanation:** {quiz_data.get('explanation', '')}")
                    AuthService.award_points(user_id, 10, f"Passed Quiz for Lesson: {rich_data['title']}")
                else:
                    st.error("❌ **Incorrect. Review the explanation below:**")
                    st.markdown(f"**Explanation:** {quiz_data.get('explanation', '')}")
                    st.info("💡 Re-read the Concept Explanation tab before moving to the next lesson.")

        # =========================================================
        # INTERACTIVE AI TUTOR ASSISTANT EMBEDDED FOR THIS LESSON
        # =========================================================
        st.write("")
        st.write("---")
        st.markdown(f"### 🤖 Ask AI Personal Tutor About '{rich_data['title']}'")
        st.caption("Ask questions or get tailored explanations at different pedagogical depths.")

        t_level_col, _ = st.columns([2, 1])
        with t_level_col:
            tutor_level = st.radio(
                "Explanation Depth:",
                ["Beginner 🌱", "Intermediate ⚙️", "Advanced 🔬"],
                horizontal=True,
                key=f"tutor_level_{current_lesson_id}"
            )

        # Quick Prompt Chips
        qc1, qc2, qc3 = st.columns(3)
        prompt_preset = None
        with qc1:
            if st.button("💡 Real-Life Analogy", key=f"qc1_{current_lesson_id}", use_container_width=True):
                prompt_preset = f"Explain {rich_data['title']} using a brand-new everyday analogy."
        with qc2:
            if st.button("🧠 Memory & Internals", key=f"qc2_{current_lesson_id}", use_container_width=True):
                prompt_preset = f"How is memory allocated for {rich_data['title']} in {selected_lang}?"
        with qc3:
            if st.button("🚀 Best Practices", key=f"qc3_{current_lesson_id}", use_container_width=True):
                prompt_preset = f"What are the top production best practices when writing {rich_data['title']}?"

        student_query = st.text_input(
            "Enter your question for this lesson:",
            value=prompt_preset if prompt_preset else "",
            placeholder=f"e.g. Why would I use {rich_data['title']} over alternatives in {selected_lang}?",
            key=f"input_tutor_q_{current_lesson_id}"
        )

        if st.button("Get AI Tutor Answer", key=f"btn_tutor_ask_{current_lesson_id}"):
            clean_level = tutor_level.split()[0]
            answer = CurriculumService.answer_lesson_question(
                language=selected_lang,
                lesson_title=rich_data["title"],
                question=student_query,
                level=clean_level
            )
            st.markdown(f"""
            <div class="edu-card" style="border-left: 4px solid #38bdf8; background: #0f172a; margin-top: 10px;">
                {answer}
            </div>
            """, unsafe_allow_html=True)

        # =========================================================
        # LESSON COMPLETION TRACKING & XP AWARD (Req 15)
        # =========================================================
        st.write("")
        st.write("---")
        if is_completed:
            st.success(f"🎉 **Lesson Completed!** You have mastered '{rich_data['title']}' (+50 XP Earned).")
        else:
            if st.button(f"✅ Mark Lesson as Completed (+50 XP)", key=f"btn_complete_{current_lesson_id}", type="primary"):
                success = CurriculumService.mark_lesson_completed(user_id, current_lesson_id)
                if success:
                    st.balloons()
                    st.success(f"🎉 Congratulations! You completed '{rich_data['title']}' and earned +50 XP!")
                    st.rerun()
