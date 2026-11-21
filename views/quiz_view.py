"""
EduGenius AI - Quiz and Intelligent Assessment Studio
Generate, take, evaluate, and review multi-format academic quizzes with instant feedback.
"""

import streamlit as st
import json
import time
from utils.helpers import render_page_header
from ai_engine.question_generator import QuestionGenerator
from database.database import get_db
from database.models import Quiz, QuizQuestion, QuizResult
from auth.authentication import AuthService


def render_quiz_view():
    """Render the Quiz and Assessment interface."""
    render_page_header("Quiz & Assessment Studio", "Test your knowledge with auto-graded diagnostic exams, timed tests, and detailed reviews.", "🎯")

    user_id = st.session_state.get("user", {}).get("id", 1)
    q_gen = QuestionGenerator()

    # Mode Tabs: Take Active Quiz, Generate New Quiz, View Assessment History
    t_take, t_gen, t_hist = st.tabs(["✍️ Take Active Quiz", "⚙️ Generate New Assessment", "📊 Past Quiz Results"])

    # ----------------------------------------------------
    # TAB 1: Take Active Quiz
    # ----------------------------------------------------
    with t_take:
        with get_db() as db:
            available_quizzes = db.query(Quiz).order_by(Quiz.id.desc()).all()

        if not available_quizzes:
            st.info("No quizzes found. Switch to the 'Generate New Assessment' tab to create one!")
        else:
            quiz_titles = [f"Quiz #{q.id}: {q.title} ({q.difficulty}) - {q.total_questions} Questions" for q in available_quizzes]
            selected_quiz_idx = st.selectbox("Select Assessment to Attempt:", range(len(available_quizzes)), format_func=lambda i: quiz_titles[i])
            active_quiz = available_quizzes[selected_quiz_idx]

            st.markdown(f"""
            <div class="edu-card">
                <span class="stat-badge">{active_quiz.subject} • {active_quiz.difficulty}</span>
                <h3 style="margin: 8px 0 4px 0;">{active_quiz.title}</h3>
                <p style="color: #94a3b8; margin: 0;">Time Allowed: {active_quiz.time_limit_min} minutes | Total Questions: {active_quiz.total_questions}</p>
            </div>
            """, unsafe_allow_html=True)

            # Quiz Submission Form
            with st.form(key=f"quiz_form_{active_quiz.id}"):
                user_answers = {}

                for idx, q in enumerate(active_quiz.questions, 1):
                    st.markdown(f"**Question {idx}:** {q.question_text}")
                    options = json.loads(q.options_json) if q.options_json else []

                    if q.question_type in ["mcq", "tf"] and options:
                        ans = st.radio(
                            f"Options for Q{idx}:",
                            options,
                            key=f"q_{active_quiz.id}_{q.id}",
                            label_visibility="collapsed"
                        )
                        user_answers[str(q.id)] = ans

                    elif q.question_type == "fill":
                        ans = st.text_input(
                            f"Fill answer for Q{idx}:",
                            key=f"q_{active_quiz.id}_{q.id}",
                            placeholder="Type your answer here..."
                        )
                        user_answers[str(q.id)] = ans

                    else: # short or code question
                        ans = st.text_area(
                            f"Answer for Q{idx}:",
                            key=f"q_{active_quiz.id}_{q.id}",
                            placeholder="Write explanation or code...",
                            height=80
                        )
                        user_answers[str(q.id)] = ans

                    st.write("")

                submitted = st.form_submit_button("🏁 Submit Assessment & Auto-Grade", type="primary")

                if submitted:
                    eval_res = q_gen.evaluate_quiz_submission(
                        user_id=user_id,
                        quiz_id=active_quiz.id,
                        user_answers=user_answers,
                        time_spent_sec=180 # Estimated ~3 mins
                    )

                    AuthService.award_points(user_id, 100 if eval_res["accuracy_pct"] >= 70 else 50, "Completed quiz assessment")
                    st.session_state[f"last_eval_{active_quiz.id}"] = eval_res
                    st.balloons()
                    st.rerun()

            # Display Evaluation Results if available
            eval_key = f"last_eval_{active_quiz.id}"
            if eval_key in st.session_state:
                eval_data = st.session_state[eval_key]
                st.write("---")
                st.markdown(f"""
                <div class="edu-card">
                    <span class="stat-badge">ASSESSMENT RESULTS</span>
                    <h2 style="margin: 8px 0; color: #38bdf8;">Your Score: {eval_data['score']} / {eval_data['max_score']} ({eval_data['accuracy_pct']}%)</h2>
                    <p style="color: #94a3b8;">Detailed question-by-question breakdown with pedagogical explanations:</p>
                </div>
                """, unsafe_allow_html=True)

                for item in eval_data["feedback"]:
                    status_icon = "✅" if item["is_correct"] else "❌"
                    color_box = "rgba(16, 185, 129, 0.1)" if item["is_correct"] else "rgba(239, 68, 68, 0.1)"
                    st.markdown(f"""
                    <div style="background: {color_box}; border-left: 4px solid {'#10b981' if item['is_correct'] else '#ef4444'}; padding: 12px; border-radius: 8px; margin-bottom: 12px;">
                        <div style="font-weight: 600;">{status_icon} {item['question_text']}</div>
                        <div style="font-size: 0.9rem; margin-top: 4px;"><b>Your Answer:</b> {item['user_answer'] or '<i>(Blank)</i>'}</div>
                        <div style="font-size: 0.9rem; color: #38bdf8;"><b>Correct Answer:</b> {item['correct_answer']}</div>
                        <div style="font-size: 0.85rem; color: #cbd5e1; margin-top: 6px;">💡 <b>Explanation:</b> {item['explanation']}</div>
                    </div>
                    """, unsafe_allow_html=True)

    # ----------------------------------------------------
    # TAB 2: Generate New Assessment
    # ----------------------------------------------------
    with t_gen:
        st.subheader("Generate Custom AI Assessment")
        preset_q_topic = st.session_state.pop("quiz_topic_preset", None)

        col_t, col_s = st.columns([2, 1])
        with col_t:
            new_topic = st.text_input(
                "Topic for Quiz:",
                value=preset_q_topic or "Python Data Structures",
                placeholder="e.g., C Pointers, Java Interfaces, Newton's Laws..."
            )
        with col_s:
            subject = st.selectbox("Subject Domain:", ["Python", "C", "Java", "Computer Science", "Mathematics", "Physics"])

        col_diff, col_cnt, col_types = st.columns([1, 1, 2])
        with col_diff:
            diff = st.selectbox("Difficulty Tier:", ["Easy", "Medium", "Hard", "Expert"], index=1)
        with col_cnt:
            count = st.slider("Number of Questions:", min_value=3, max_value=10, value=5)
        with col_types:
            q_types = st.multiselect(
                "Question Types to Include:",
                ["mcq", "tf", "fill", "short"],
                default=["mcq", "tf", "fill"]
            )

        if st.button("⚡ Generate AI Assessment Now", type="primary"):
            with st.spinner("Generating rigorous assessment questions and explanations..."):
                quiz_id = q_gen.generate_quiz(
                    topic=new_topic,
                    subject=subject,
                    question_types=q_types,
                    difficulty=diff,
                    num_questions=count,
                    created_by=user_id
                )
                st.success(f"Quiz #{quiz_id} on '{new_topic}' successfully created! Switch to 'Take Active Quiz' to begin.")
                st.rerun()

    # ----------------------------------------------------
    # TAB 3: Assessment History
    # ----------------------------------------------------
    with t_hist:
        st.subheader("Past Assessment Results")
        with get_db() as db:
            results = (
                db.query(QuizResult)
                .filter(QuizResult.user_id == user_id)
                .order_by(QuizResult.id.desc())
                .all()
            )

        if not results:
            st.info("You haven't completed any assessments yet.")
        else:
            for r in results:
                st.markdown(f"""
                <div class="edu-card" style="padding: 16px; margin-bottom: 10px;">
                    <div style="display: flex; justify-content: space-between;">
                        <div>
                            <b>{r.quiz.title}</b> ({r.quiz.difficulty})
                            <div style="color: #94a3b8; font-size: 0.8rem;">Submitted on {r.submitted_at.strftime('%b %d, %Y - %H:%M')}</div>
                        </div>
                        <div style="text-align: right;">
                            <span class="pill-{'mastered' if r.accuracy_pct >= 80 else ('improving' if r.accuracy_pct >= 50 else 'weak')}">
                                {r.accuracy_pct}% Accuracy
                            </span>
                            <div style="font-size: 0.85rem; color: #94a3b8; margin-top: 4px;">Score: {r.score} / {r.max_score}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
