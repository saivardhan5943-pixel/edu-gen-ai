"""
EduGenius AI - SQLAlchemy Database Models
High integrity schema with comprehensive relational structures.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, Enum
)
from sqlalchemy.orm import declarative_base, relationship, synonym

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    salt = Column(String(64), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(String(20), default="student", nullable=False)  # student, teacher, admin
    learning_level = Column(String(20), default="Beginner")  # Beginner, Intermediate, Advanced
    preferred_language = Column(String(20), default="en")  # en, hi, te
    total_points = Column(Integer, default=0)
    current_streak = Column(Integer, default=1)
    highest_streak = Column(Integer, default=1)
    last_active_date = Column(DateTime, default=datetime.utcnow)
    bio = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    enrollments = relationship("Enrollment", back_populates="user", cascade="all, delete-orphan")
    quiz_results = relationship("QuizResult", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")
    videos = relationship("GeneratedVideo", back_populates="user", cascade="all, delete-orphan")
    achievements = relationship("UserAchievement", back_populates="user", cascade="all, delete-orphan")
    masteries = relationship("TopicMastery", back_populates="user", cascade="all, delete-orphan")
    doubts = relationship("DoubtRecord", back_populates="user", cascade="all, delete-orphan")
    notes = relationship("GeneratedNote", back_populates="user", cascade="all, delete-orphan")


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(150), nullable=False, index=True)
    description = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)  # Python, C, Java, etc.
    difficulty = Column(String(20), default="Beginner")
    icon = Column(String(50), default="📘")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    is_published = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    lessons = relationship("Lesson", back_populates="course", cascade="all, delete-orphan", order_by="Lesson.order", lazy="selectin")
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, default="")
    order = Column(Integer, default=1)
    content = Column(Text, nullable=False)
    code_example = Column(Text, default="")
    programming_language = Column(String(20), default="Python")
    duration_min = Column(Integer, default=15)
    key_points_json = Column(Text, default="[]")
    module_name = Column(String(120), default="General", index=True)
    module_order = Column(Integer, default=1)
    difficulty_level = Column(String(30), default="Beginner")
    lesson_metadata_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow)

    course = relationship("Course", back_populates="lessons")
    completions = relationship("LessonCompletion", back_populates="lesson", cascade="all, delete-orphan")


class Enrollment(Base):
    __tablename__ = "enrollments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False, index=True)
    enrolled_at = Column(DateTime, default=datetime.utcnow)
    progress_pct = Column(Float, default=0.0)
    completed = Column(Boolean, default=False)
    last_accessed_lesson_id = Column(Integer, default=0)

    user = relationship("User", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")


class LessonCompletion(Base):
    __tablename__ = "lesson_completions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False, index=True)
    completed_at = Column(DateTime, default=datetime.utcnow)

    lesson = relationship("Lesson", back_populates="completions")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, pptx, docx, txt, img
    file_size_kb = Column(Float, default=0.0)
    page_count = Column(Integer, default=1)
    extracted_text = Column(Text, default="")
    summary = Column(Text, default="")
    definitions_json = Column(Text, default="[]")
    key_points_json = Column(Text, default="[]")
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="documents")


class GeneratedVideo(Base):
    __tablename__ = "generated_videos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    topic = Column(String(200), nullable=False)
    subject = Column(String(100), default="General")
    language = Column(String(20), default="en")
    duration_type = Column(String(20), default="2min")  # 2min, 5min, 10min
    difficulty = Column(String(20), default="Beginner")
    style = Column(String(50), default="animated_explainer")
    script_text = Column(Text, nullable=False)
    scenes_json = Column(Text, default="[]")
    video_path = Column(String(500), nullable=False)
    thumbnail_path = Column(String(500), default="")
    duration_seconds = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="videos")


class TutorConversation(Base):
    __tablename__ = "tutor_conversations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    session_id = Column(String(64), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user, assistant
    message = Column(Text, nullable=False)
    topic = Column(String(150), default="")
    mode = Column(String(30), default="Beginner")  # Beginner, Intermediate, Advanced
    created_at = Column(DateTime, default=datetime.utcnow)


class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(150), nullable=False, index=True)
    subject = Column(String(100), default="Computer Science")
    difficulty = Column(String(30), default="Medium")
    time_limit_min = Column(Integer, default=10)
    total_questions = Column(Integer, default=5)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    questions = relationship("QuizQuestion", back_populates="quiz", cascade="all, delete-orphan", lazy="selectin")
    results = relationship("QuizResult", back_populates="quiz", cascade="all, delete-orphan", lazy="selectin")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(String(30), default="mcq")  # mcq, tf, fill, short, code
    options_json = Column(Text, default="[]")  # JSON list of strings for MCQ
    correct_answer = Column(Text, nullable=False)
    explanation = Column(Text, default="")
    points = Column(Integer, default=10)

    quiz = relationship("Quiz", back_populates="questions")


class QuizResult(Base):
    __tablename__ = "quiz_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False, index=True)
    score = Column(Float, default=0.0)
    max_score = Column(Float, default=0.0)
    accuracy_pct = Column(Float, default=0.0)
    time_spent_sec = Column(Integer, default=0)
    answers_json = Column(Text, default="{}")
    submitted_at = Column(DateTime, default=datetime.utcnow)
    completed_at = synonym("submitted_at")

    user = relationship("User", back_populates="quiz_results")
    quiz = relationship("Quiz", back_populates="results", lazy="selectin")


class TopicMastery(Base):
    __tablename__ = "topic_mastery"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(100), nullable=False)
    topic = Column(String(150), nullable=False, index=True)
    mastery_score = Column(Float, default=50.0)  # 0 to 100
    attempts_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    status = Column(String(30), default="improving")  # weak, improving, mastered
    last_practiced = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="masteries")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=False)
    icon = Column(String(30), default="🏆")
    category = Column(String(50), default="General")
    points_reward = Column(Integer, default=50)

    user_achievements = relationship("UserAchievement", back_populates="achievement")


class UserAchievement(Base):
    __tablename__ = "user_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey("achievements.id"), nullable=False, index=True)
    earned_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")


class DoubtRecord(Base):
    __tablename__ = "doubt_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(100), default="General")
    topic = Column(String(150), default="")
    question_text = Column(Text, nullable=False)
    image_path = Column(String(500), default="")
    solution_text = Column(Text, nullable=False)
    common_mistakes = Column(Text, default="")
    similar_questions_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="doubts")


class GeneratedNote(Base):
    __tablename__ = "generated_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(150), nullable=False)
    subject = Column(String(100), default="General")
    note_type = Column(String(50), default="detailed")  # short, detailed, exam, formula, cheat_sheet
    content = Column(Text, nullable=False)
    file_path = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notes")


class MindMapRecord(Base):
    __tablename__ = "mind_map_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(150), nullable=False)
    nodes_edges_json = Column(Text, nullable=False)
    map_type = Column(String(50), default="mindmap")  # mindmap, flowchart, concept_map
    created_at = Column(DateTime, default=datetime.utcnow)


class ExamPlan(Base):
    __tablename__ = "exam_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(150), nullable=False)
    target_date = Column(String(50), default="")
    syllabus_text = Column(Text, default="")
    units_json = Column(Text, default="[]")
    high_priority_topics_json = Column(Text, default="[]")
    model_questions_json = Column(Text, default="[]")
    revision_schedule_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)


class QuestionPaperAnalysis(Base):
    __tablename__ = "question_paper_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(150), nullable=False)
    paper_filenames_json = Column(Text, default="[]")
    total_questions = Column(Integer, default=0)
    topic_distribution_json = Column(Text, default="{}")
    repeated_questions_json = Column(Text, default="[]")
    repeated_concepts_json = Column(Text, default="[]")
    difficulty_distribution_json = Column(Text, default="{}")
    question_types_json = Column(Text, default="{}")
    marks_distribution_json = Column(Text, default="{}")
    preparation_plan_json = Column(Text, default="{}")
    created_at = Column(DateTime, default=datetime.utcnow)


class HandwrittenNoteRecord(Base):
    __tablename__ = "handwritten_notes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(100), default="General")
    original_file_path = Column(String(500), nullable=False)
    extracted_text = Column(Text, default="")
    edited_text = Column(Text, default="")
    digital_notes_markdown = Column(Text, default="")
    summary_text = Column(Text, default="")
    key_points_json = Column(Text, default="[]")
    flashcards_json = Column(Text, default="[]")
    questions_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)


class VideoSegmentRevision(Base):
    __tablename__ = "video_segment_revisions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    video_title = Column(String(200), nullable=False)
    source_video_path = Column(String(500), nullable=False)
    segment_video_path = Column(String(500), default="")
    start_time_str = Column(String(20), nullable=False)  # HH:MM:SS or MM:SS
    end_time_str = Column(String(20), nullable=False)
    start_seconds = Column(Float, default=0.0)
    end_seconds = Column(Float, default=0.0)
    duration_seconds = Column(Float, default=0.0)
    transcript_text = Column(Text, default="")
    summary_text = Column(Text, default="")
    key_concepts_json = Column(Text, default="[]")
    revision_notes_markdown = Column(Text, default="")
    definitions_json = Column(Text, default="[]")
    created_at = Column(DateTime, default=datetime.utcnow)


class SegmentQuizRecord(Base):
    __tablename__ = "segment_quizzes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    segment_id = Column(Integer, ForeignKey("video_segment_revisions.id"), nullable=False, index=True)
    topic = Column(String(150), default="")
    difficulty = Column(String(30), default="Medium")
    total_questions = Column(Integer, default=5)
    questions_json = Column(Text, default="[]")
    user_answers_json = Column(Text, default="{}")
    score_pct = Column(Float, default=0.0)
    feedback_markdown = Column(Text, default="")
    weak_areas_json = Column(Text, default="[]")
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class ExamPrepSession(Base):
    __tablename__ = "exam_prep_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    subject = Column(String(100), nullable=False)
    exam_name = Column(String(150), nullable=False)
    exam_type = Column(String(100), default="University End-Semester")
    target_formats_json = Column(Text, default="[]")
    difficulty_distribution_json = Column(Text, default='{"easy": 30, "medium": 50, "hard": 20}')
    syllabus_raw_text = Column(Text, default="")
    syllabus_structured_json = Column(Text, default="[]")
    selected_topics_json = Column(Text, default="[]")
    status = Column(String(50), default="configured")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    topics = relationship("ExamTopic", back_populates="session", cascade="all, delete-orphan", lazy="selectin")


class ExamTopic(Base):
    __tablename__ = "exam_topics"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("exam_prep_sessions.id"), nullable=False, index=True)
    topic_name = Column(String(200), nullable=False)
    subtopics_json = Column(Text, default="[]")
    important_concepts_json = Column(Text, default="[]")
    formulas_algorithms_json = Column(Text, default="[]")
    expected_difficulty = Column(String(50), default="Medium")
    question_count = Column(Integer, default=100)
    assignments_count = Column(Integer, default=10)
    generation_status = Column(String(50), default="completed")
    mastery_score = Column(Float, default=0.0)
    completed_assignments = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("ExamPrepSession", back_populates="topics")
    assignments = relationship("ExamAssignment", back_populates="topic", cascade="all, delete-orphan", lazy="selectin", order_by="ExamAssignment.assignment_number")


class ExamAssignment(Base):
    __tablename__ = "exam_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic_id = Column(Integer, ForeignKey("exam_topics.id"), nullable=False, index=True)
    session_id = Column(Integer, ForeignKey("exam_prep_sessions.id"), nullable=False, index=True)
    assignment_number = Column(Integer, default=1)  # 1 to 10
    title = Column(String(150), default="")         # e.g. "Assignment 1 (Questions 1–10)"
    question_start = Column(Integer, default=1)    # 1, 11, 21, ...
    question_end = Column(Integer, default=10)     # 10, 20, 30, ...
    total_questions = Column(Integer, default=10)
    difficulty = Column(String(30), default="Medium")
    status = Column(String(50), default="not_started")  # not_started, in_progress, completed, retake_available
    score = Column(Float, default=0.0)
    max_score = Column(Float, default=10.0)
    accuracy_pct = Column(Float, default=0.0)
    time_spent_sec = Column(Integer, default=0)
    submitted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    topic = relationship("ExamTopic", back_populates="assignments")
    session = relationship("ExamPrepSession")
    questions = relationship("ExamQuestion", back_populates="assignment", cascade="all, delete-orphan", lazy="selectin", order_by="ExamQuestion.question_number")
    responses = relationship("ExamStudentResponse", back_populates="assignment", cascade="all, delete-orphan", lazy="selectin")


class ExamQuestion(Base):
    __tablename__ = "exam_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assignment_id = Column(Integer, ForeignKey("exam_assignments.id"), nullable=False, index=True)
    topic_id = Column(Integer, ForeignKey("exam_topics.id"), nullable=False, index=True)
    session_id = Column(Integer, ForeignKey("exam_prep_sessions.id"), nullable=False, index=True)
    question_number = Column(Integer, default=1)   # 1 to 100
    question_type = Column(String(50), default="mcq")  # mcq, msq, tf, fill, short, long, numerical, coding, output_prediction, debugging, assertion_reason, match, case_based
    question_text = Column(Text, nullable=False)
    code_snippet = Column(Text, default="")
    options_json = Column(Text, default="[]")
    correct_answer = Column(Text, nullable=False)
    difficulty = Column(String(20), default="Medium")
    points = Column(Float, default=1.0)
    detailed_explanation = Column(Text, default="")
    concept_summary = Column(Text, default="")
    formula_or_theory = Column(Text, default="")
    code_solution = Column(Text, default="")
    complexity_analysis = Column(Text, default="")
    common_mistakes = Column(Text, default="")
    evaluation_rubric = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    assignment = relationship("ExamAssignment", back_populates="questions")
    topic = relationship("ExamTopic")


class ExamStudentResponse(Base):
    __tablename__ = "exam_student_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assignment_id = Column(Integer, ForeignKey("exam_assignments.id"), nullable=False, index=True)
    question_id = Column(Integer, ForeignKey("exam_questions.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    student_answer = Column(Text, default="")
    is_correct = Column(Boolean, default=False)
    is_partially_correct = Column(Boolean, default=False)
    score_awarded = Column(Float, default=0.0)
    feedback_text = Column(Text, default="")
    answered_at = Column(DateTime, default=datetime.utcnow)

    assignment = relationship("ExamAssignment", back_populates="responses")
    question = relationship("ExamQuestion")


