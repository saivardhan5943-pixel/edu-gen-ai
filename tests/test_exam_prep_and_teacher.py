"""
EduGenius AI - Exam Preparation System & Teacher Dashboard Verification Suite
Validates:
1. Teacher dashboard queries, metrics, course creation, and lesson addition with module_name.
2. Exam Preparation Engine:
   - Syllabus parsing
   - Intelligent topic analysis
   - EXACTLY 100 questions per topic
   - EXACTLY 10 assignments per topic
   - EXACTLY 10 questions per assignment
   - Multi-format question synthesis
   - Automated grading and deep educational feedback
   - SQLite persistence and progress preservation
"""

import unittest
import json
from database.database import init_db, get_db
from database.models import (
    User, Course, Lesson, Quiz, QuizQuestion, QuizResult,
    ExamPrepSession, ExamTopic, ExamAssignment, ExamQuestion,
    ExamStudentResponse, TopicMastery, LessonCompletion
)
from ai_engine.exam_prep_engine import ExamPrepEngine


class TestExamPrepAndTeacherDashboard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()

    def test_01_teacher_dashboard_schema_and_queries(self):
        """Verify teacher dashboard queries execute with zero missing-column errors."""
        with get_db() as db:
            # Check lessons query with all fields
            lessons = db.query(Lesson).limit(5).all()
            for l in lessons:
                self.assertIsNotNone(l.id)
                self.assertIsNotNone(l.title)
                # Verify newly migrated columns are accessible
                self.assertTrue(hasattr(l, "module_name"))
                self.assertTrue(hasattr(l, "module_order"))
                self.assertTrue(hasattr(l, "difficulty_level"))
                self.assertTrue(hasattr(l, "lesson_metadata_json"))

            # Check courses query with is_published
            courses = db.query(Course).all()
            for c in courses:
                self.assertTrue(hasattr(c, "is_published"))

            # Verify class-wide analytics calculation
            students = db.query(User).filter(User.role == "student").all()
            self.assertGreater(len(students), 0)

            # Test course creation via teacher role
            test_c = Course(
                title="Advanced Distributed Systems",
                description="Cloud architecture and distributed consensus algorithms.",
                category="Computer Science",
                difficulty="Advanced",
                icon="🌐",
                created_by=2,
                is_published=True
            )
            db.add(test_c)
            db.flush()
            self.assertIsNotNone(test_c.id)

            # Test adding lesson with module_name and all fields
            test_l = Lesson(
                course_id=test_c.id,
                title="Raft Consensus Algorithm",
                description="Leader election and log replication.",
                order=1,
                content="### Raft Consensus\nLeader election and state machine replication.",
                code_example="# Raft node state\nstate = 'LEADER'",
                programming_language="Python",
                duration_min=20,
                key_points_json=json.dumps(["Leader election", "Log replication"]),
                module_name="Module 1: Consensus Protocols",
                module_order=1,
                difficulty_level="Advanced",
                lesson_metadata_json=json.dumps({"objectives": ["Understand Raft"]})
            )
            db.add(test_l)
            db.flush()
            self.assertIsNotNone(test_l.id)

    def test_02_syllabus_parsing_and_topic_extraction(self):
        """Verify syllabus ingestion and structured extraction of units and topics."""
        sample_syl = """
        Unit 1: Linear Structures - Stacks, Queues, Circular Queues, Linked Lists
        Unit 2: Non-Linear Structures - Binary Search Trees, AVL Trees, Graphs, BFS, DFS
        Unit 3: Sorting & Searching - QuickSort, MergeSort, Hash Tables, Binary Search
        Unit 4: Dynamic Programming - 0/1 Knapsack, Longest Common Subsequence, Matrix Chain
        """
        units = ExamPrepEngine.parse_syllabus(sample_syl)
        self.assertGreaterEqual(len(units), 3)

        all_topics = [t["topic_name"] for u in units for t in u["topics"]]
        self.assertGreaterEqual(len(all_topics), 4)

        # Topic analysis verification
        analysis = ExamPrepEngine.analyze_topic("Binary Search Trees", "Computer Science")
        self.assertIn("important_concepts", analysis)
        self.assertIn("formulas", analysis)
        self.assertIn("algorithms", analysis)
        self.assertIn("common_exam_questions", analysis)

    def test_03_exact_100_questions_and_10_assignments_generation(self):
        """
        Verify the mathematical requirements:
        - Exactly 100 questions per topic
        - Exactly 10 assignments per topic
        - Exactly 10 questions per assignment
        - Sequential question numbering from 1 to 100
        """
        with get_db() as db:
            session = ExamPrepSession(
                user_id=1,
                subject="Data Structures in Python",
                exam_name="End-Semester Examination 2026",
                exam_type="University End-Semester",
                target_formats_json=json.dumps([
                    "Multiple Choice Questions (MCQ)",
                    "Coding Questions",
                    "Numerical Problems",
                    "Debugging Questions",
                    "True/False"
                ]),
                difficulty_distribution_json=json.dumps({"easy": 30, "medium": 50, "hard": 20})
            )
            db.add(session)
            db.flush()
            sess_id = session.id

            topic = ExamTopic(
                session_id=sess_id,
                topic_name="Binary Search Trees and AVL Trees",
                subtopics_json=json.dumps(["BST Insertion", "AVL Rotations", "Search Complexity"])
            )
            db.add(topic)
            db.flush()
            topic_id = topic.id

        # Generate the 100 questions
        assignments = ExamPrepEngine.generate_topic_100_questions(
            session_id=sess_id,
            topic_id=topic_id,
            topic_name="Binary Search Trees and AVL Trees",
            subject="Data Structures in Python",
            exam_type="University End-Semester",
            selected_formats=[
                "Multiple Choice Questions (MCQ)",
                "Coding Questions",
                "Numerical Problems",
                "Debugging Questions",
                "True/False"
            ],
            difficulty_dist={"easy": 30, "medium": 50, "hard": 20}
        )

        # 1. Exactly 10 assignments
        self.assertEqual(len(assignments), 10, "Must create exactly 10 assignments.")

        with get_db() as db:
            # 2. Total questions for topic must be exactly 100
            total_questions = db.query(ExamQuestion).filter(ExamQuestion.topic_id == topic_id).count()
            self.assertEqual(total_questions, 100, "Topic must contain exactly 100 questions.")

            # 3. Each assignment must contain exactly 10 questions
            for a_num in range(1, 11):
                assign = db.query(ExamAssignment).filter(ExamAssignment.topic_id == topic_id, ExamAssignment.assignment_number == a_num).first()
                self.assertIsNotNone(assign)
                self.assertEqual(assign.total_questions, 10)
                self.assertEqual(assign.question_start, (a_num - 1) * 10 + 1)
                self.assertEqual(assign.question_end, a_num * 10)

                q_in_assign = db.query(ExamQuestion).filter(ExamQuestion.assignment_id == assign.id).all()
                self.assertEqual(len(q_in_assign), 10, f"Assignment #{a_num} must contain exactly 10 questions.")

            # 4. Question numbers must be 1 to 100
            all_qs = db.query(ExamQuestion).filter(ExamQuestion.topic_id == topic_id).order_by(ExamQuestion.question_number).all()
            q_numbers = [q.question_number for q in all_qs]
            self.assertEqual(q_numbers, list(range(1, 101)), "Questions must be sequentially numbered 1 to 100.")

    def test_04_assignment_evaluation_and_deep_feedback(self):
        """Verify automated grading, step-by-step educational explanations, and database persistence."""
        with get_db() as db:
            topic = db.query(ExamTopic).filter(ExamTopic.topic_name == "Binary Search Trees and AVL Trees").order_by(ExamTopic.id.desc()).first()
            self.assertIsNotNone(topic)
            assignment_1 = db.query(ExamAssignment).filter(ExamAssignment.topic_id == topic.id, ExamAssignment.assignment_number == 1).first()
            self.assertIsNotNone(assignment_1)
            questions = db.query(ExamQuestion).filter(ExamQuestion.assignment_id == assignment_1.id).order_by(ExamQuestion.question_number).all()

        # Simulate student answers: 8 correct, 2 incorrect
        student_answers = {}
        for idx, q in enumerate(questions):
            if idx < 8:
                student_answers[q.id] = q.correct_answer
            else:
                student_answers[q.id] = "Wrong Answer"

        eval_result = ExamPrepEngine.grade_assignment(
            assignment_id=assignment_1.id,
            user_id=1,
            student_answers=student_answers,
            time_spent_sec=180
        )

        self.assertEqual(eval_result["total_questions"], 10)
        self.assertGreaterEqual(eval_result["correct_count"], 7)
        self.assertGreaterEqual(eval_result["accuracy_pct"], 70.0)
        self.assertIn("grade", eval_result)
        self.assertEqual(len(eval_result["question_evaluations"]), 10)

        # Check deep educational feedback on question 1
        q1_eval = eval_result["question_evaluations"][0]
        self.assertTrue(q1_eval["is_correct"])
        self.assertIn("Why the correct answer is correct", q1_eval["feedback_markdown"])
        self.assertIn("Core Concept", q1_eval["feedback_markdown"])

        # Check database persistence
        with get_db() as db:
            updated_a = db.query(ExamAssignment).filter(ExamAssignment.id == assignment_1.id).first()
            self.assertEqual(updated_a.status, "completed")
            self.assertGreater(updated_a.accuracy_pct, 0.0)

            responses = db.query(ExamStudentResponse).filter(ExamStudentResponse.assignment_id == assignment_1.id).all()
            self.assertEqual(len(responses), 10)


if __name__ == "__main__":
    unittest.main()
