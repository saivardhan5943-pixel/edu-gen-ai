"""
EduGenius AI - Intelligent Doubt Solver Engine
Analyzes typed questions or uploaded problem images (handwritten math, code errors, textbook problems),
identifies academic subject, derives step-by-step pedagogical solutions, highlights common student pitfalls,
and generates similar practice exercises.
"""

import json
from pathlib import Path
from ai_engine.llm_service import LLMService
from document_engine.ocr_engine import OCREngine
from database.database import get_db
from database.models import DoubtRecord


class DoubtSolverEngine:
    """End-to-end academic problem understanding and step-by-step resolution."""

    def __init__(self):
        self.llm = LLMService()

    def solve_doubt(self, user_id: int, question_text: str = "", image_path: str | Path = None, subject_hint: str = "Auto-Detect") -> dict:
        """
        Solve typed or image-based academic doubts.
        """
        extracted_from_image = ""
        if image_path and Path(image_path).exists():
            ocr_res = OCREngine.extract_text_from_image(image_path)
            extracted_from_image = ocr_res["text"]

        full_query = (question_text.strip() + "\n" + extracted_from_image).strip()
        if not full_query:
            return {"error": "Please provide a question statement or upload a problem image."}

        sys_prompt = (
            "You are EduGenius AI Master Doubt Solver, an elite academic professor across Mathematics, "
            "Computer Science, Physics, Chemistry, and Engineering. "
            "Given a student's problem statement or error message, formulate a comprehensive, pedagogically brilliant response containing:\n"
            "1. Identified Subject and Topic\n"
            "2. Problem Statement Restatement & Given Parameters\n"
            "3. Step-by-Step Mathematical Derivation or Code Solution with Line-by-Line Logic\n"
            "4. Core Theory & Underlying Formulas\n"
            "5. Common Student Pitfalls & Misconceptions to Avoid\n"
            "6. Exactly Two Similar Practice Problems (with brief answer hints) for self-assessment."
        )

        prompt = (
            f"STUDENT DOUBT SUBMISSION:\n"
            f"Subject Context: {subject_hint}\n"
            f"Problem Content:\n{full_query}\n\n"
            f"Provide the complete pedagogical solution:"
        )

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.4, max_tokens=1500)
        solution_text = res["text"]

        # Parse subject from output or query
        subject = self._classify_subject(full_query, solution_text)
        common_mistakes = self._extract_common_mistakes(solution_text)

        # Record in database
        with get_db() as db:
            doubt_rec = DoubtRecord(
                user_id=user_id,
                subject=subject,
                topic=full_query[:60],
                question_text=full_query,
                image_path=str(image_path) if image_path else "",
                solution_text=solution_text,
                common_mistakes=common_mistakes,
                similar_questions_json=json.dumps([
                    "Practice Problem 1: Variant with modified coefficients or edge condition.",
                    "Practice Problem 2: Reverse constraint application."
                ])
            )
            db.add(doubt_rec)
            db.flush()
            rec_id = doubt_rec.id

        return {
            "id": rec_id,
            "subject": subject,
            "solution": solution_text,
            "common_mistakes": common_mistakes,
            "provider": res["provider"],
            "model": res["model"]
        }

    def _classify_subject(self, query: str, solution: str) -> str:
        """Classify academic domain."""
        q = (query + " " + solution).lower()
        if any(w in q for w in ["integral", "derivative", "matrix", "eigen", "algebra", "theorem", "limit", "calculus"]):
            return "Mathematics"
        if any(w in q for w in ["pointer", "segmentation fault", "python", "java", "recursion", "array", "binary search", "compiler"]):
            return "Computer Science"
        if any(w in q for w in ["newton", "velocity", "acceleration", "force", "quantum", "thermodynamics", "circuit", "voltage"]):
            return "Physics"
        if any(w in q for w in ["reaction", "mol", "equilibrium", "acid", "organic", "catalyst", "electron"]):
            return "Chemistry"
        return "General Academic"

    def _extract_common_mistakes(self, solution: str) -> str:
        """Extract common pitfalls section if present."""
        if "pitfall" in solution.lower() or "common mistake" in solution.lower():
            for block in solution.split("###"):
                if "pitfall" in block.lower() or "mistake" in block.lower():
                    return "### " + block.strip()
        return "Always verify boundary conditions (zero, negative, null references) and dimension units before concluding."
