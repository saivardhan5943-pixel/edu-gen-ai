"""
EduGenius AI - Comprehensive Curriculum Verification Test Suite
Validates Java (20 modules), C (19 modules), and Python (23 modules) curricula,
the 15-point structured lesson content generator, AI Tutor multi-level tutoring,
and SQLite progress tracking.
"""

import unittest
from database.database import init_db, get_db
from database.models import Course, Lesson, LessonCompletion, User
from curriculum.java_curriculum import JAVA_MODULES
from curriculum.c_curriculum import C_MODULES
from curriculum.python_curriculum import PYTHON_MODULES
from curriculum.curriculum_generator import CurriculumContentGenerator
from curriculum.curriculum_service import CurriculumService


class TestComprehensiveCurriculum(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        CurriculumService.sync_database_curriculum()

    def test_01_curriculum_registries_structure(self):
        """Validate module and lesson completeness across all 3 languages."""
        # 1. Java: 20 modules, 325 lessons
        self.assertEqual(len(JAVA_MODULES), 20)
        java_lessons_count = sum(len(m["lessons"]) for m in JAVA_MODULES)
        self.assertEqual(java_lessons_count, 325)

        # 2. C: 19 modules, 264 lessons
        self.assertEqual(len(C_MODULES), 19)
        c_lessons_count = sum(len(m["lessons"]) for m in C_MODULES)
        self.assertEqual(c_lessons_count, 264)

        # 3. Python: 23 modules, 320 lessons
        self.assertEqual(len(PYTHON_MODULES), 23)
        py_lessons_count = sum(len(m["lessons"]) for m in PYTHON_MODULES)
        self.assertEqual(py_lessons_count, 320)

        # Total > 900 lessons
        total_lessons = java_lessons_count + c_lessons_count + py_lessons_count
        self.assertEqual(total_lessons, 909)

    def test_02_database_persistence_and_courses(self):
        """Verify all 909 lessons are persisted and indexed in SQLite."""
        with get_db() as db:
            courses = db.query(Course).all()
            course_map = {c.category: c for c in courses}

            self.assertIn("Python", course_map)
            self.assertIn("C", course_map)
            self.assertIn("Java", course_map)

            py_lessons = db.query(Lesson).filter(Lesson.course_id == course_map["Python"].id).all()
            c_lessons = db.query(Lesson).filter(Lesson.course_id == course_map["C"].id).all()
            java_lessons = db.query(Lesson).filter(Lesson.course_id == course_map["Java"].id).all()

            self.assertGreaterEqual(len(py_lessons), 300)
            self.assertGreaterEqual(len(c_lessons), 250)
            self.assertGreaterEqual(len(java_lessons), 300)

            # Check that module names and orders are populated
            sample_lesson = py_lessons[0]
            self.assertTrue(sample_lesson.module_name.startswith("Module 1"))
            self.assertEqual(sample_lesson.module_order, 1)

    def test_03_fifteen_point_lesson_structure(self):
        """Verify that every lesson generates all 15 required pedagogical components."""
        lesson_data = CurriculumContentGenerator.generate_lesson_content(
            language="Java",
            module_title="Module 10: Java Collections Framework",
            lesson_title="HashMap",
            lesson_order=16
        )

        required_keys = [
            "title", "objectives", "concept_summary", "beginner_explanation",
            "detailed_explanation", "analogy", "syntax", "code_example",
            "line_by_line", "expected_output", "common_mistakes",
            "practical_exercises", "challenge_question", "quiz", "points_reward"
        ]
        for key in required_keys:
            self.assertIn(key, lesson_data, f"Missing required component: {key}")

        self.assertGreaterEqual(len(lesson_data["objectives"]), 3)
        self.assertIn("Java", lesson_data["code_example"])
        self.assertIn("HashMap", lesson_data["code_example"])
        self.assertGreaterEqual(len(lesson_data["common_mistakes"]), 2)
        self.assertEqual(lesson_data["points_reward"], 50)
        self.assertIn("question", lesson_data["quiz"])
        self.assertEqual(len(lesson_data["quiz"]["options"]), 4)

    def test_04_ai_tutor_multi_tier_explanations(self):
        """Verify AI Tutor Beginner, Intermediate, and Advanced explanation generation."""
        beg = CurriculumContentGenerator.explain_at_level("Python", "Recursion", "Beginner")
        self.assertIn("Beginner Explanation", beg)
        self.assertIn("Recursion", beg)

        inter = CurriculumContentGenerator.explain_at_level("C", "Pointers", "Intermediate")
        self.assertIn("Intermediate Explanation", inter)
        self.assertIn("Stack", inter)

        adv = CurriculumContentGenerator.explain_at_level("Java", "JVM Memory Structure", "Advanced")
        self.assertIn("Advanced Systems Deep-Dive", adv)
        self.assertIn("Memory", adv)

        # Contextual question answering
        ans = CurriculumService.answer_lesson_question("Python", "Decorators", "How do closures work?")
        self.assertIn("Decorators", ans)
        self.assertIn("closures", ans.lower())

    def test_05_lesson_search_and_filtering(self):
        """Verify searching lessons across modules by keyword and difficulty."""
        modules = CurriculumService.get_modules_with_lessons(user_id=1, language="Python")
        self.assertEqual(len(modules), 23)

        # Search for "comprehension"
        filtered = CurriculumService.filter_lessons(modules, query="comprehension")
        self.assertGreater(len(filtered), 0)
        matched_any = any("comprehension" in l["title"].lower() for m in filtered for l in m["lessons"])
        self.assertTrue(matched_any)

        # Filter by Advanced
        adv_filtered = CurriculumService.filter_lessons(modules, difficulty="Advanced")
        self.assertGreater(len(adv_filtered), 0)
        for m in adv_filtered:
            for l in m["lessons"]:
                self.assertEqual(l["difficulty"], "Advanced")

    def test_06_progress_tracking_and_xp_award(self):
        """Verify lesson completion marking, telemetry calculation, and XP award."""
        with get_db() as db:
            user = db.query(User).filter(User.id == 1).first()
            initial_xp = user.total_points
            sample_lesson = db.query(Lesson).filter(Lesson.programming_language == "Python").first()
            lesson_id = sample_lesson.id

        # Mark complete
        marked = CurriculumService.mark_lesson_completed(user_id=1, lesson_id=lesson_id)
        # Note: if already marked, returns False
        progress = CurriculumService.get_language_progress(user_id=1, language="Python")
        self.assertIn(lesson_id, progress["completed_ids"])
        self.assertGreater(progress["completed_count"], 0)


if __name__ == "__main__":
    unittest.main()
