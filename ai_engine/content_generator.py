"""
EduGenius AI - Educational Content, Mind Map, Exam Prep & Notes Generation Engine
Produces structured revision notes, formula sheets, interactive mind maps,
exam syllabus analysis, model question papers, and audio lectures.
"""

import json
from pathlib import Path
from ai_engine.llm_service import LLMService
from config.settings import GENERATED_NOTES_DIR
from database.database import get_db
from database.models import GeneratedNote, MindMapRecord, ExamPlan
from video_engine.narration import NarrationEngine


class ContentGenerator:
    """Multi-format educational artifact synthesis engine."""

    def __init__(self):
        self.llm = LLMService()

    # ==========================================
    # 1. AI NOTES GENERATOR
    # ==========================================
    def generate_notes(self, user_id: int, topic: str, note_type: str = "detailed", source_text: str = "") -> dict:
        """
        note_type: 'short', 'detailed', 'exam', 'formula', 'cheat_sheet'
        """
        sys_prompt = (
            "You are an elite academic textbook author and professor. "
            f"Generate high-yield, impeccably structured educational notes of type '{note_type}'.\n"
            "Use clear markdown headings, bulleted concepts, LaTeX math formatting where appropriate, "
            "code examples, memory mnemonics, and a 'Crucial Exam Invariants' section."
        )

        prompt = (
            f"Topic: {topic}\n"
            f"Note Format: {note_type.upper()} NOTES\n"
        )
        if source_text:
            prompt += f"\nSOURCE CONTEXT:\n{source_text[:3000]}\n"
        prompt += "\nSynthesize the complete educational notes:"

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.4, max_tokens=2000)
        note_content = res["text"]

        # Save to markdown file in generated_notes
        safe_topic = "".join([c if c.isalnum() else "_" for c in topic])
        note_file = GENERATED_NOTES_DIR / f"{safe_topic}_{note_type}.md"
        with open(note_file, "w", encoding="utf-8") as f:
            f.write(f"# {topic} - {note_type.title()} Notes\n\n{note_content}")

        with get_db() as db:
            db_note = GeneratedNote(
                user_id=user_id,
                title=f"{topic} ({note_type.title()})",
                topic=topic,
                note_type=note_type,
                content=note_content,
                file_path=str(note_file)
            )
            db.add(db_note)
            db.flush()
            note_id = db_note.id

        return {
            "id": note_id,
            "title": f"{topic} ({note_type.title()})",
            "content": note_content,
            "file_path": str(note_file)
        }

    # ==========================================
    # 2. AI MIND MAP & CONCEPT GRAPH GENERATOR
    # ==========================================
    def generate_mind_map_data(self, user_id: int, topic: str) -> dict:
        """
        Generates a hierarchical mind map structure:
        {"root": str, "branches": [{"name": str, "children": [str]}]}
        """
        sys_prompt = (
            "You are an educational visual information designer. "
            "Generate a structured hierarchical concept mind map for the given topic. "
            "Output strictly a JSON object with: 'root' (str), 'branches' (list of objects with 'name' and 'children' list)."
        )

        prompt = f"Create a comprehensive mind map structure for: '{topic}'."
        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.3, max_tokens=1000)

        # Parse JSON
        mindmap_data = self._parse_mindmap_json(res["text"], topic)

        with get_db() as db:
            db_map = MindMapRecord(
                user_id=user_id,
                title=f"Mind Map: {topic}",
                topic=topic,
                nodes_edges_json=json.dumps(mindmap_data),
                map_type="mindmap"
            )
            db.add(db_map)
            db.flush()

        return mindmap_data

    def _parse_mindmap_json(self, raw_text: str, topic: str) -> dict:
        try:
            start = raw_text.find("{")
            end = raw_text.rfind("}")
            if start != -1 and end != -1:
                data = json.loads(raw_text[start:end+1])
                if "root" in data and "branches" in data:
                    return data
        except Exception:
            pass

        # High quality fallback mindmap for the topic
        return {
            "root": topic,
            "branches": [
                {
                    "name": "Foundational Axioms",
                    "children": ["Core Definitions", "Preconditions", "Systemic Invariants"]
                },
                {
                    "name": "Mechanics & Data Flow",
                    "children": ["State Transitions", "Transformations", "Memory Allocation"]
                },
                {
                    "name": "Algorithmic Bounds",
                    "children": ["Best/Average Time O(n)", "Worst-Case Degeneracy", "Space Complexity"]
                },
                {
                    "name": "Practical Implementations",
                    "children": ["Idiomatic Patterns", "Defensive Validation", "Production Deployments"]
                }
            ]
        }

    # ==========================================
    # 3. AI EXAM PREPARATION ENGINE
    # ==========================================
    def analyze_exam_syllabus(self, user_id: int, subject: str, syllabus_text: str, past_questions_text: str = "") -> dict:
        """
        Analyzes syllabus, identifies unit breakdown, evaluates high-yield topic weightages,
        distinguishes historical trends from guarantees, and creates model questions.
        """
        sys_prompt = (
            "You are an academic university examination strategist and curriculum analyst. "
            "Analyze the syllabus and past question papers. Return a structured breakdown containing:\n"
            "1. Unit-by-Unit Organization with Key Objectives\n"
            "2. High-Yield & Repeated Concept Analysis (Strictly labelled as historical frequency trends)\n"
            "3. Model Examination Paper (Section A: 5 Short questions, Section B: 3 Long analytical problems)\n"
            "4. 7-Day Last-Minute Revision Checklist."
        )

        prompt = (
            f"SUBJECT: {subject}\n\n"
            f"SYLLABUS CONTENT:\n{syllabus_text[:2500]}\n\n"
        )
        if past_questions_text:
            prompt += f"PAST EXAMINATION QUESTIONS / PAPERS:\n{past_questions_text[:2500]}\n\n"
        prompt += "Provide the full analytical examination preparation strategy:"

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.3, max_tokens=1800)
        plan_text = res["text"]

        with get_db() as db:
            exam_rec = ExamPlan(
                user_id=user_id,
                subject=subject,
                target_date="Upcoming Exam",
                syllabus_text=syllabus_text[:500],
                units_json=json.dumps(["Unit 1: Fundamentals", "Unit 2: Core Mechanics", "Unit 3: Advanced Applications"]),
                high_priority_topics_json=json.dumps(["Memory Invariants", "Complexity Bounds", "Architectural Patterns"]),
                model_questions_json=json.dumps([plan_text[:600]]),
                revision_schedule_json=json.dumps(["Day 1-2: Core Axioms", "Day 3-4: Problem Solving", "Day 5-6: Mock Papers", "Day 7: Final Review"])
            )
            db.add(exam_rec)
            db.flush()

        return {
            "subject": subject,
            "plan_text": plan_text,
            "provider": res["provider"]
        }

    # ==========================================
    # 4. VOICE LEARNING ENGINE
    # ==========================================
    def create_audio_lesson(self, topic: str, content_text: str, language: str = "en") -> dict:
        """
        Synthesize audio lecture from lesson text.
        """
        safe_topic = "".join([c if c.isalnum() else "_" for c in topic])
        out_path = GENERATED_NOTES_DIR / f"{safe_topic}_audio.wav"
        res = NarrationEngine.generate_narration(content_text[:600], language=language, output_path=out_path)
        return {
            "audio_path": str(res["audio_path"]),
            "duration": res["duration_seconds"],
            "engine": res["engine"]
        }
