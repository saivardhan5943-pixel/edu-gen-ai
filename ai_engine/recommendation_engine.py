"""
EduGenius AI - Personalized Learning Path & Recommendation Engine
Tracks student knowledge states, identifies strong vs weak concepts,
and dynamically computes the optimal next learning step across Python, C, and Java roadmaps.
"""

from database.database import get_db
from database.models import TopicMastery, Lesson, Course, Enrollment, LessonCompletion


class RecommendationEngine:
    """Computes personalized learning pathways and next-step recommendations."""

    # Official Standard Python Curriculum (Section 9)
    PYTHON_ROADMAP = [
        "Introduction to Python",
        "Variables and Data Types",
        "Operators & Expressions",
        "Conditional Statements",
        "Loops and Iteration",
        "Functions and Scope",
        "Lists and Tuples",
        "Dictionaries and Sets",
        "Object-Oriented Programming",
        "Exception Handling",
        "File Handling",
        "Modules and Packages",
        "Advanced Python",
        "Practical Projects"
    ]

    C_ROADMAP = [
        "Structure of a C Program",
        "Data Types & Memory Sizes",
        "Pointers & Memory Addresses",
        "Arrays & Pointer Duality",
        "Dynamic Memory Allocation",
        "Structures and Unions"
    ]

    JAVA_ROADMAP = [
        "JVM Architecture & First Program",
        "Classes, Objects & Constructors",
        "Inheritance & Polymorphism",
        "Interfaces & Modern Java",
        "Java Collections Framework"
    ]

    @classmethod
    def get_roadmap_for_subject(cls, subject: str, comprehensive: bool = False) -> list[str]:
        if comprehensive:
            try:
                from curriculum.curriculum_service import CurriculumService
                mods = CurriculumService.get_modules_definition(subject)
                return [m["module_title"] for m in mods]
            except Exception:
                pass
        s = subject.lower()
        if "c" == s or "c programming" in s:
            return cls.C_ROADMAP
        if "java" in s:
            return cls.JAVA_ROADMAP
        return cls.PYTHON_ROADMAP

    @classmethod
    def analyze_student_state(cls, user_id: int, subject: str = "Python", comprehensive: bool = False) -> dict:
        """
        Synthesize student mastery state, weak topics, completed topics,
        and recommend the highest-impact next topic.
        """
        roadmap = cls.get_roadmap_for_subject(subject, comprehensive=comprehensive)

        with get_db() as db:
            # Query TopicMastery for this user and subject
            masteries = (
                db.query(TopicMastery)
                .filter(TopicMastery.user_id == user_id, TopicMastery.subject.ilike(f"%{subject}%"))
                .all()
            )
            mastery_dict = {m.topic.strip().lower(): m for m in masteries}

            # Query completed lessons
            completions = (
                db.query(LessonCompletion)
                .join(Lesson, LessonCompletion.lesson_id == Lesson.id)
                .join(Course, Lesson.course_id == Course.id)
                .filter(LessonCompletion.user_id == user_id, Course.category.ilike(f"%{subject}%"))
                .all()
            )
            completed_lesson_ids = {c.lesson_id for c in completions}

            strong_topics = []
            weak_topics = []
            improving_topics = []
            roadmap_status = []
            first_unmastered_topic = None

            for order_idx, topic_name in enumerate(roadmap, 1):
                m = mastery_dict.get(topic_name.strip().lower())
                if m:
                    score = m.mastery_score
                    status = m.status # 'mastered', 'improving', 'weak'
                    if status == "mastered":
                        strong_topics.append({"topic": topic_name, "score": score})
                    elif status == "weak":
                        weak_topics.append({"topic": topic_name, "score": score})
                    else:
                        improving_topics.append({"topic": topic_name, "score": score})
                else:
                    score = 0.0
                    status = "not_started"

                if status != "mastered" and first_unmastered_topic is None:
                    first_unmastered_topic = topic_name

                roadmap_status.append({
                    "order": order_idx,
                    "topic": topic_name,
                    "score": score,
                    "status": status
                })

            # Recommendation Logic:
            # 1. If there are weak topics, recommend targeted revision and doubt resolution
            # 2. Otherwise recommend the first unmastered sequential topic
            if weak_topics:
                primary_weak = min(weak_topics, key=lambda x: x["score"])
                recommendation = {
                    "action": "Revise & Reinforce",
                    "topic": primary_weak["topic"],
                    "reason": f"Your diagnostic accuracy on '{primary_weak['topic']}' is currently {primary_weak['score']}%. Revisit the core lesson and complete an interactive tutor session to convert this to strength.",
                    "type": "remedial"
                }
            elif first_unmastered_topic:
                recommendation = {
                    "action": "Next Scheduled Topic",
                    "topic": first_unmastered_topic,
                    "reason": f"You have solidified previous prerequisites. Ready to advance to '{first_unmastered_topic}'.",
                    "type": "next_lesson"
                }
            else:
                recommendation = {
                    "action": "Capstone Project & Certification",
                    "topic": "Practical Projects",
                    "reason": f"Outstanding! You have mastered all topics in the {subject} curriculum. Time to build real-world practical capstones.",
                    "type": "capstone"
                }

            total_topics = len(roadmap)
            completed_count = len(strong_topics)
            progress_pct = round((completed_count / max(1, total_topics)) * 100, 1)

            return {
                "subject": subject,
                "progress_pct": progress_pct,
                "completed_count": completed_count,
                "total_topics": total_topics,
                "strong_topics": strong_topics,
                "weak_topics": weak_topics,
                "improving_topics": improving_topics,
                "roadmap_status": roadmap_status,
                "recommendation": recommendation
            }
