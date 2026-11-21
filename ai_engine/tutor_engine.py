"""
EduGenius AI - AI Personal Tutor Engine
Delivers interactive, multi-turn, step-by-step personalized teaching
across Beginner, Intermediate, and Advanced pedagogical modes.
"""

from database.database import get_db
from database.models import TutorConversation
from ai_engine.llm_service import LLMService


class TutorEngine:
    """Conversational pedagogical tutor managing multi-turn student learning dialogue."""

    def __init__(self):
        self.llm = LLMService()

    def get_system_prompt(self, mode: str, topic: str) -> str:
        """Construct pedagogically tailored system prompts based on student mastery level."""
        base_instruction = (
            "You are EduGenius AI, an empathetic, world-class personal academic tutor. "
            f"You are currently conducting an interactive learning session on: '{topic}'.\n\n"
            "Key pedagogical rules:\n"
            "1. Teach interactively step-by-step. Do NOT dump an overwhelming wall of text.\n"
            "2. Always end your response with a thought-provoking follow-up question or micro-challenge to test comprehension.\n"
            "3. Clearly point out common student pitfalls and practical real-world intuition.\n"
        )

        if mode == "Beginner":
            return base_instruction + (
                "BEGINNER MODE RULES:\n"
                "- Explain concepts using everyday real-life analogies (kitchens, cars, libraries, mailboxes).\n"
                "- Avoid heavy jargon; define all new terminology immediately in simple terms.\n"
                "- Encourage the student warmly and reinforce foundational intuition before equations."
            )
        elif mode == "Intermediate":
            return base_instruction + (
                "INTERMEDIATE MODE RULES:\n"
                "- Explain concepts with concrete code snippets, logical diagrams, and practical applications.\n"
                "- Discuss computational complexity (Big-O) and data flow.\n"
                "- Provide clear before-and-after examples demonstrating practical usage."
            )
        else: # Advanced
            return base_instruction + (
                "ADVANCED MODE RULES:\n"
                "- Provide rigorous formal mathematical foundations, algorithmic invariant proofs, and systems architecture.\n"
                "- Discuss low-level machine behavior (cache locality, memory layouts, compiler optimizations, thread safety).\n"
                "- Challenge the student with edge cases, concurrency hazards, and architectural trade-offs."
            )

    def chat(self, user_id: int, session_id: str, message: str, topic: str, mode: str = "Beginner", rag_engine=None) -> dict:
        """
        Process student message, maintain session context, and return tutor response.
        If rag_engine is provided, responses are grounded on the document with exact page citations.
        """
        sources = []
        knowledge_type = "General AI Knowledge"
        follow_ups = []

        if rag_engine is not None:
            rag_res = rag_engine.answer_question(message, pedagogical_mode=mode, allow_general_fallback=True)
            tutor_reply = rag_res["answer"]
            sources = rag_res.get("sources", [])
            knowledge_type = rag_res.get("knowledge_type", "Document Grounded")
            follow_ups = rag_res.get("follow_up_questions", [])
            provider = rag_res.get("provider", "EduGenius RAG Core")
            model = rag_res.get("model", "Hybrid Grounded Engine")
            is_fallback = False
        else:
            # Retrieve recent conversation history for context
            history_context = []
            with get_db() as db:
                past_msgs = (
                    db.query(TutorConversation)
                    .filter(TutorConversation.user_id == user_id, TutorConversation.session_id == session_id)
                    .order_by(TutorConversation.id.desc())
                    .limit(8)
                    .all()
                )
                for m in reversed(past_msgs):
                    history_context.append(f"{m.role.upper()}: {m.message}")

            # Assemble prompt with conversation history
            sys_prompt = self.get_system_prompt(mode, topic)
            convo_history_str = "\n".join(history_context)

            prompt = (
                f"Current Topic: {topic}\n"
                f"Pedagogical Mode: {mode}\n\n"
                f"Recent Dialogue History:\n{convo_history_str}\n\n"
                f"STUDENT: {message}\n\n"
                f"TUTOR:"
            )

            res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.6, max_tokens=1000)
            tutor_reply = res["text"]
            provider = res["provider"]
            model = res["model"]
            is_fallback = res["is_fallback"]

        # Persist student message and tutor response in database
        with get_db() as db:
            db.add(TutorConversation(
                user_id=user_id,
                session_id=session_id,
                role="user",
                message=message,
                topic=topic,
                mode=mode
            ))
            db.add(TutorConversation(
                user_id=user_id,
                session_id=session_id,
                role="assistant",
                message=tutor_reply,
                topic=topic,
                mode=mode
            ))

        return {
            "reply": tutor_reply,
            "sources": sources,
            "knowledge_type": knowledge_type,
            "follow_up_questions": follow_ups,
            "provider": provider,
            "model": model,
            "is_fallback": is_fallback
        }

    def get_session_history(self, user_id: int, session_id: str) -> list[dict]:
        """Fetch all messages from a specific tutor session."""
        with get_db() as db:
            records = (
                db.query(TutorConversation)
                .filter(TutorConversation.user_id == user_id, TutorConversation.session_id == session_id)
                .order_by(TutorConversation.id.asc())
                .all()
            )
            return [
                {
                    "role": r.role,
                    "message": r.message,
                    "created_at": r.created_at.strftime("%H:%M:%S")
                }
                for r in records
            ]

    def clear_session(self, user_id: int, session_id: str):
        """Reset conversation session history."""
        with get_db() as db:
            db.query(TutorConversation).filter(
                TutorConversation.user_id == user_id,
                TutorConversation.session_id == session_id
            ).delete()
