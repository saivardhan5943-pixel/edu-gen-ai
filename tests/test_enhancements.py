"""
EduGenius AI - Comprehensive Unit Tests for Faculty Enhancements:
1. LLM + RAG AI Tutor with Page Provenance
2. Previous Question Paper Analyzer
3. Handwritten Notes Intelligence
4. Smart Video Revision
5. Segment-Based Quiz Generator
"""

import unittest
import os
import shutil
from pathlib import Path
from PIL import Image

from ai_engine.rag_engine import RAGEngine
from ai_engine.tutor_engine import TutorEngine
from ai_engine.question_paper_analyzer import QuestionPaperAnalyzer
from document_engine.handwriting_engine import HandwritingIntelligenceEngine
from video_engine.video_segment_processor import VideoSegmentProcessor
from video_engine.segment_quiz_generator import SegmentQuizGenerator
from database.database import init_db, get_db
from database.models import User, Document


class TestEduGeniusEnhancements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        os.makedirs("uploads/test_artifacts", exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        test_dir = Path("uploads/test_artifacts")
        if test_dir.exists():
            shutil.rmtree(test_dir, ignore_errors=True)

    def test_01_rag_grounding_and_provenance(self):
        """Test RAG engine retrieval, exact page provenance citations, and anti-hallucination guard."""
        chunks = [
            {"chunk_id": 1, "text": "A Binary Search Tree (BST) maintains the invariant that left subtree keys are smaller and right subtree keys are larger than the root node.", "source_page": 4},
            {"chunk_id": 2, "text": "Inorder traversal of a BST visits the nodes in ascending sorted sequence. Time complexity for balanced search is O(log n).", "source_page": 5},
            {"chunk_id": 3, "text": "Memory management in C requires calling free() on every pointer returned by malloc() to prevent memory leaks.", "source_page": 12}
        ]
        rag = RAGEngine(chunks=chunks, doc_name="Algorithms_Textbook.pdf")

        # 1. Test retrieval
        retrieved = rag.retrieve("What is the time complexity of searching in a binary search tree?", top_k=2)
        self.assertGreaterEqual(len(retrieved), 1)
        self.assertIn(retrieved[0]["source_page"], [4, 5])

        # 2. Test grounded answer
        res = rag.answer_question("Explain the BST invariant and its search complexity.")
        self.assertTrue(res["grounded"])
        self.assertIn("Page", res["answer"])
        self.assertGreaterEqual(len(res["sources"]), 1)
        source_pages = [s["page"] for s in res["sources"]]
        self.assertTrue(any(p in [4, 5] for p in source_pages))

        # 3. Test missing concept handling (no hallucination)
        res_missing = rag.answer_question("How does quantum superposition work in Shor's algorithm?", allow_general_fallback=False)
        self.assertFalse(res_missing["grounded"])
        self.assertIn("Not Found", res_missing["answer"])

    def test_02_tutor_engine_rag_integration(self):
        """Test TutorEngine with RAG grounding."""
        tutor = TutorEngine()
        chunks = [
            {"chunk_id": 1, "text": "Python uses reference counting and a generational garbage collector to deallocate unused memory blocks.", "source_page": 9}
        ]
        rag = RAGEngine(chunks=chunks, doc_name="Python_Internals.pdf")

        res = tutor.chat(
            user_id=1,
            session_id="test_tutor_rag",
            message="How does Python deallocate unused memory?",
            topic="Python Memory Management",
            mode="Intermediate",
            rag_engine=rag
        )
        self.assertIn("reply", res)
        self.assertGreaterEqual(len(res["sources"]), 1)
        self.assertEqual(res["sources"][0]["page"], 9)
        self.assertIn("Document", res["knowledge_type"])

    def test_03_question_paper_analyzer(self):
        """Test Question Paper Analyzer extraction, repetition detection, and topic weightage calculation."""
        analyzer = QuestionPaperAnalyzer()
        papers = [
            {
                "filename": "Exam_2022.txt",
                "text": (
                    "Q1. Differentiate between lists and tuples in Python with code examples. [5 Marks]\n"
                    "Q2. Write a Python program to perform Binary Search on a list of numbers. [10 Marks]\n"
                    "Q3. Explain for and while loops with syntax. [5 Marks]"
                ),
                "page_count": 1
            },
            {
                "filename": "Exam_2023.txt",
                "text": (
                    "1. Explain the difference between list and tuple in Python. [5 Marks]\n"
                    "2. Implement Binary Search algorithm in Python and state its time complexity. [10 Marks]\n"
                    "3. Explain class inheritance and method overriding in OOP. [10 Marks]"
                ),
                "page_count": 1
            }
        ]

        analysis = analyzer.analyze_papers(papers, subject_domain="Python")
        self.assertEqual(analysis["total_papers"], 2)
        self.assertGreaterEqual(analysis["total_questions"], 5)
        self.assertGreaterEqual(len(analysis["topic_distribution"]), 2)

        # Verify repeated questions detection
        rep = analysis["repeated_questions"]
        self.assertGreaterEqual(len(rep), 1) # Both Binary Search and List/Tuple appear in both papers
        self.assertGreaterEqual(rep[0]["repetition_count"], 2)

        # Verify deterministic statistics
        total_pct = sum(t["question_percentage"] for t in analysis["topic_distribution"])
        self.assertTrue(98.0 <= total_pct <= 102.0) # Rounded sum ~ 100%

    def test_04_handwriting_engine_and_rag(self):
        """Test handwriting preprocessing, study pack generation, and RAG indexing."""
        engine = HandwritingIntelligenceEngine()

        # Create dummy handwritten image
        img = Image.new("RGB", (400, 200), color=(240, 240, 240))
        test_img_path = Path("uploads/test_artifacts/test_hw.png")
        img.save(test_img_path)

        # Test preprocessing
        orig, enhanced = engine.preprocess_image(test_img_path)
        self.assertEqual(orig.size, (400, 200))
        self.assertEqual(enhanced.size, (400, 200))

        # Test handwriting recognition
        rec_res = engine.recognize_handwriting(test_img_path)
        self.assertIn("text", rec_res)
        self.assertTrue(len(rec_res["text"]) > 20)

        # Test Study Pack Generation
        sample_hw_text = (
            "Lecture: Python Dictionary Operations\n"
            "dict = {'key': 'value'}\n"
            "keys() returns dict_keys. values() returns values.\n"
            "Lookup is O(1) average time complexity using hash buckets."
        )
        pack = engine.generate_study_pack(sample_hw_text, topic_title="Python Dictionaries")
        self.assertIn("study_pack_markdown", pack)
        self.assertGreaterEqual(len(pack["flashcards"]), 1)

        # Test RAG indexing of handwritten notes
        rag = engine.index_into_rag(user_id=1, title="Dict_Notes", text=sample_hw_text)
        self.assertIsInstance(rag, RAGEngine)
        ans = rag.answer_question("What is the lookup complexity of a dictionary?")
        self.assertTrue(ans["grounded"])

    def test_05_video_segment_processor_timing(self):
        """Test timestamp conversions, interval calculation, and segment transcript Q&A."""
        processor = VideoSegmentProcessor()

        # Timestamp conversion tests
        self.assertEqual(processor.timestamp_to_seconds("00:05:00"), 300.0)
        self.assertEqual(processor.timestamp_to_seconds("02:30"), 150.0)
        self.assertEqual(processor.timestamp_to_seconds("45"), 45.0)

        self.assertEqual(processor.seconds_to_timestamp(300.0), "05:00")
        self.assertEqual(processor.seconds_to_timestamp(3665.0), "01:01:05")

        # Test segment transcript analysis
        transcript = (
            "[01:00] In this portion of Python Functions, we examine the LEGB variable scope rule. "
            "Local scope variables override global variables inside the function block. "
            "[02:30] Remember that default argument values are evaluated once when the function is defined, not at each call."
        )
        analysis = processor.analyze_segment(
            transcript=transcript,
            video_title="Python Functions",
            start_ts="01:00",
            end_ts="02:30"
        )
        self.assertFalse(analysis["insufficient_content"])
        self.assertIn("analysis_markdown", analysis)
        self.assertGreaterEqual(len(analysis["concepts"]), 1)

        # Test segment Q&A
        qa = processor.answer_segment_question(
            question="What is the LEGB rule?",
            transcript=transcript,
            video_title="Python Functions",
            start_ts="01:00",
            end_ts="02:30"
        )
        self.assertIn("answer", qa)

    def test_06_segment_quiz_generator_and_evaluation(self):
        """Test Segment-Based Quiz Generator grounded on video interval and automated evaluation."""
        quiz_gen = SegmentQuizGenerator()

        # 1. Test insufficient content detection
        short_transcript = "Welcome to the video."
        res_short = quiz_gen.generate_quiz(
            transcript=short_transcript,
            video_title="Short Clip",
            start_ts="00:00",
            end_ts="00:10"
        )
        self.assertFalse(res_short["success"])
        self.assertTrue(res_short["insufficient_content"])
        self.assertIn("Insufficient Content", res_short["message"])

        # 2. Test valid segment quiz generation
        transcript = (
            "[05:00] In this segment, we discuss pointer arithmetic in C. "
            "Incrementing a pointer (ptr++) increases the address by sizeof(type), not just 1 byte. "
            "[07:00] For an int pointer on a 32-bit architecture, ptr++ adds 4 bytes to the hexadecimal address. "
            "A dangling pointer occurs when memory pointed to is freed but the pointer is not set to NULL."
        )
        res_quiz = quiz_gen.generate_quiz(
            transcript=transcript,
            video_title="C Pointers",
            start_ts="05:00",
            end_ts="07:00",
            count=3
        )
        self.assertTrue(res_quiz["success"])
        self.assertGreaterEqual(len(res_quiz["questions"]), 2)

        # 3. Test automated evaluation
        questions = res_quiz["questions"]
        user_answers = {
            str(questions[0].get("id", 1)): str(questions[0].get("correct_answer", ""))
        }
        eval_res = quiz_gen.evaluate_submission(
            questions=questions,
            user_answers=user_answers,
            segment_interval="05:00 – 07:00"
        )
        self.assertIn("score_percentage", eval_res)
        self.assertGreaterEqual(eval_res["earned_points"], 10)
        self.assertIn("evaluations", eval_res)


if __name__ == "__main__":
    unittest.main()
