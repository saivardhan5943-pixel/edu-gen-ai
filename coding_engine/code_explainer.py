"""
EduGenius AI - Intelligent Code Analysis & Line-by-Line Explainer
Provides line-by-line breakdowns, runtime error diagnosis,
automated bug fixes, and asymptotic complexity analysis for Python, C, and Java.
"""

from ai_engine.llm_service import LLMService


class CodeExplainer:
    """Explains, debugs, and optimizes code across Python, C, and Java."""

    def __init__(self):
        self.llm = LLMService()

    def explain_code(self, code: str, language: str = "Python") -> dict:
        """
        Produce a line-by-line pedagogical explanation of student code.
        """
        sys_prompt = (
            f"You are a master computer science professor specializing in {language}. "
            "Analyze the student's code and provide:\n"
            "1. Architectural Overview of what the program accomplishes\n"
            "2. Line-by-line breakdown explaining the logic, memory implications, and mechanics\n"
            "3. Asymptotic Time and Space Complexity ($O(n)$ analysis)\n"
            "4. Best Practice and Code Quality Recommendations"
        )

        prompt = (
            f"Programming Language: {language}\n\n"
            f"SOURCE CODE:\n```{language.lower()}\n{code}\n```\n\n"
            f"Provide the detailed line-by-line pedagogical explanation:"
        )

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.3, max_tokens=1500)
        return {
            "explanation": res["text"],
            "provider": res["provider"],
            "model": res["model"]
        }

    def diagnose_and_fix_error(self, code: str, error_message: str, language: str = "Python") -> dict:
        """
        Diagnose compiler or runtime errors and propose corrected code.
        """
        sys_prompt = (
            f"You are an automated compiler debugger and software repair engine for {language}. "
            "Given the student's source code and error message:\n"
            "1. Identify the Exact Root Cause of the bug (e.g. Off-by-one, NullPointer, IndentationError, Segfault)\n"
            "2. Explain WHY it occurred in simple terms\n"
            "3. Provide the Corrected Code Block\n"
            "4. State preventative best practices."
        )

        prompt = (
            f"Language: {language}\n\n"
            f"CODE WITH ERROR:\n```{language.lower()}\n{code}\n```\n\n"
            f"ERROR LOG:\n{error_message}\n\n"
            f"Provide the diagnosis and bug fix:"
        )

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.2, max_tokens=1200)
        return {
            "diagnosis": res["text"],
            "provider": res["provider"],
            "model": res["model"]
        }
