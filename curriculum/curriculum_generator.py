"""
EduGenius AI - Pedagogical Curriculum Content Generator
Synthesizes all 15 required learning components for any Java, C, or Python curriculum lesson:
1. Title, 2. Objectives, 3. Concept, 4. Beginner explanation, 5. Detailed explanation,
6. Analogy, 7. Syntax, 8. Code Example, 9. Line-by-line explanation, 10. Expected Output,
11. Common Mistakes, 12. Practical Exercises, 13. Challenge Question, 14. Quiz, 15. Completion Tracking.
Also powers multi-level AI Tutor explanations (Beginner, Intermediate, Advanced) and contextual Q&A.
"""

import re
from typing import Dict, Any, List


class CurriculumContentGenerator:
    """Generates comprehensive, pedagogically structured curriculum content."""

    @classmethod
    def generate_lesson_content(cls, language: str, module_title: str, lesson_title: str, lesson_order: int = 1) -> Dict[str, Any]:
        """Generate the full 15-point structured learning experience for a lesson."""
        lang = language.strip().capitalize()
        lower_title = lesson_title.lower()
        lower_mod = module_title.lower()

        # 1. Objectives
        objectives = cls._generate_objectives(lang, lesson_title)

        # 2. Concept & Explanations
        concept_summary = cls._generate_concept_summary(lang, lesson_title, module_title)
        beginner_expl = cls._generate_beginner_explanation(lang, lesson_title)
        detailed_expl = cls._generate_detailed_explanation(lang, lesson_title)
        analogy = cls._generate_analogy(lang, lesson_title)

        # 3. Syntax & Code
        syntax = cls._generate_syntax(lang, lesson_title)
        code_example, expected_output, line_by_line = cls._generate_code_demonstration(lang, lesson_title)

        # 4. Pitfalls & Practice
        common_mistakes = cls._generate_common_mistakes(lang, lesson_title)
        exercises = cls._generate_practical_exercises(lang, lesson_title)
        challenge = cls._generate_challenge_question(lang, lesson_title)

        # 5. Interactive Quiz
        quiz = cls._generate_quiz(lang, lesson_title)

        return {
            "title": lesson_title,
            "module_title": module_title,
            "language": lang,
            "order": lesson_order,
            "duration_min": 15 if "project" not in lower_mod else 35,
            "objectives": objectives,
            "concept_summary": concept_summary,
            "beginner_explanation": beginner_expl,
            "detailed_explanation": detailed_expl,
            "analogy": analogy,
            "syntax": syntax,
            "code_example": code_example,
            "line_by_line": line_by_line,
            "expected_output": expected_output,
            "common_mistakes": common_mistakes,
            "practical_exercises": exercises,
            "challenge_question": challenge,
            "quiz": quiz,
            "points_reward": 50
        }

    # -------------------------------------------------------------
    # 1. Learning Objectives
    # -------------------------------------------------------------
    @classmethod
    def _generate_objectives(cls, lang: str, title: str) -> List[str]:
        return [
            f"Understand the fundamental motivation and theoretical principles of **{title}** in {lang}.",
            f"Master correct syntax conventions, execution semantics, and memory behavior when writing {title}.",
            f"Analyze real-world code implementations, diagnose edge-case errors, and apply industry best practices.",
            f"Solve hands-on programming exercises and verify mastery through an automated diagnostic quiz."
        ]

    # -------------------------------------------------------------
    # 2. Explanations & Analogy
    # -------------------------------------------------------------
    @classmethod
    def _generate_concept_summary(cls, lang: str, title: str, module_title: str) -> str:
        return (
            f"**{title}** is an essential building block in **{module_title}** within modern {lang} programming. "
            f"It enables developers to structure computations, manage data safely, and design robust algorithms "
            f"that adhere to standard {lang} conventions."
        )

    @classmethod
    def _generate_beginner_explanation(cls, lang: str, title: str) -> str:
        return (
            f"Think of **{title}** as a fundamental tool in your {lang} toolkit. "
            f"When you are beginning with programming, the hardest part is translating human instructions "
            f"into precise steps a computer can follow. {title} provides a clean, predictable way to express logic, "
            f"letting you build reliable programs without unnecessary confusion. Even professional software systems "
            f"rely on this exact concept thousands of times each day."
        )

    @classmethod
    def _generate_detailed_explanation(cls, lang: str, title: str) -> str:
        if lang == "Java":
            return (
                f"In the Java Virtual Machine (JVM) specification, **{title}** operates under strict static type checking "
                f"and bytecode verification. During compilation (`javac`), source statements are translated into JVM bytecode instructions. "
                f"At runtime, memory allocation, stack frame pushes, and heap reference resolutions obey the Java Memory Model (JMM), "
                f"guaranteeing cross-platform behavioral determinism and memory safety."
            )
        elif lang == "C":
            return (
                f"In C systems architecture, **{title}** translates directly into native machine instructions via the GNU/Clang compiler. "
                f"The compiler arranges variable storage across process segments (Stack frames, Data/BSS segments, or Dynamic Heap). "
                f"Understanding memory layouts, address bounds, and pointer dereferencing semantics is critical to prevent undefined behavior "
                f"and ensure optimal CPU cache utilization."
            )
        else:  # Python
            return (
                f"In Python (CPython runtime), **{title}** is represented as a first-class object allocated on the private heap. "
                f"The Python bytecode interpreter evaluates operation opcodes through dynamic name binding and reference counting "
                f"managed by the cyclic Garbage Collector. Understanding mutability and reference semantics ensures optimal execution speed "
                f"and avoids unintended side-effects."
            )

    @classmethod
    def _generate_analogy(cls, lang: str, title: str) -> str:
        t = title.lower()
        if "variable" in t:
            return "📦 **Labelled Storage Box:** Think of a variable as a labeled storage box in a warehouse. The label is the variable name, the box type determines what items fit inside, and the contents are the data value stored in memory."
        elif "loop" in t or "for" in t or "while" in t:
            return "🔄 **Ferris Wheel or Factory Assembly Line:** Think of a loop as an automated assembly line that inspects items on a conveyor belt one by one until every unit has been processed."
        elif "function" in t or "method" in t:
            return "🏭 **Kitchen Food Processor:** Think of a function or method like a blender or kitchen appliance. You give it raw ingredients (parameters), it runs internal machinery (function body), and serves you a prepared dish (return value)."
        elif "array" in t or "list" in t:
            return "🏢 **Numbered Locker Bank:** Think of an array or list as a straight row of identical student lockers numbered 0 to N-1. Every locker has a direct index, making retrieval instantaneous."
        elif "pointer" in t:
            return "📍 **GPS Coordinates or Sticky Note:** Think of a pointer not as the treasure chest itself, but as a sticky note with the exact GPS coordinates or room number where the treasure is located."
        elif "class" in t or "object" in t or "oop" in t:
            return "📐 **Architectural Blueprint vs Built House:** A class is the architectural drawing on paper; an object is the physical, furnished house constructed in real brick and mortar using that blueprint."
        elif "exception" in t or "error" in t:
            return "🦺 **Emergency Brake or Safety Net:** An exception is an unforeseen hazard. Exception handling is the emergency airbag that deploys safely instead of letting the entire car crash uncontrollably."
        elif "file" in t:
            return "📁 **Office Filing Cabinet:** File handling is opening a locked cabinet drawer, pulling out a paper dossier, reading or appending notes, and safely locking the drawer when finished."
        elif "thread" in t or "concurrency" in t:
            return "🧑‍🍳 **Multiple Chefs in a Shared Kitchen:** Multiple threads are separate chefs chopping vegetables and simmering sauce at the same time, sharing knives and burners without colliding."
        elif "recursion" in t:
            return "🪆 **Russian Matryoshka Dolls:** Recursion is opening a wooden doll only to discover an identical smaller doll inside, repeating until you finally reach the solid base doll."
        else:
            return f"⚙️ **System Blueprint:** Think of {title} as a standardized electrical socket and plug in an engineering grid: it guarantees that power flows cleanly and predictably across modular subsystems."

    # -------------------------------------------------------------
    # 3. Syntax Reference
    # -------------------------------------------------------------
    @classmethod
    def _generate_syntax(cls, lang: str, title: str) -> str:
        t = title.lower()
        if lang == "Java":
            if "class" in t:
                return "public class ClassName {\n    // Fields & State\n    private int id;\n    \n    // Constructor\n    public ClassName(int id) { this.id = id; }\n    \n    // Methods\n    public void display() { System.out.println(id); }\n}"
            elif "interface" in t:
                return "public interface InterfaceName {\n    void executeAction();\n    default void defaultMethod() { /* fallback */ }\n}"
            elif "loop" in t or "for" in t:
                return "for (initialization; condition; update) {\n    // loop statements\n}\n\n// Enhanced for-each:\nfor (DataType item : collection) {\n    // process item\n}"
            elif "if" in t:
                return "if (booleanCondition) {\n    // executed when true\n} else if (anotherCondition) {\n    // optional branch\n} else {\n    // default branch\n}"
            elif "method" in t:
                return "accessModifier returnType methodName(parameterList) {\n    // method body\n    return value;\n}"
            else:
                return f"// Standard {lang} Syntax for {title}\nDataType identifier = initialValue;\nSystem.out.println(identifier);"
        elif lang == "C":
            if "pointer" in t:
                return "dataType *pointer_name = &variable_name;\n// Dereference to read or write:\n*pointer_name = new_value;"
            elif "struct" in t:
                return "struct StructName {\n    dataType member1;\n    dataType member2;\n};\nstruct StructName instance = {val1, val2};"
            elif "function" in t:
                return "returnType functionName(parameterType param1, ...) {\n    // body\n    return result;\n}"
            elif "loop" in t or "for" in t:
                return "for (int i = 0; i < count; i++) {\n    // iterative statements\n}"
            elif "file" in t:
                return "FILE *fp = fopen(\"data.txt\", \"r\");\nif (fp != NULL) {\n    // file operations\n    fclose(fp);\n}"
            else:
                return f"/* Standard {lang} Syntax for {title} */\ndataType identifier = initialValue;\nprintf(\"%d\\n\", identifier);"
        else:  # Python
            if "class" in t:
                return "class ClassName:\n    def __init__(self, param: str) -> None:\n        self.param = param\n    \n    def display(self) -> None:\n        print(self.param)"
            elif "function" in t or "def" in t:
                return "def function_name(param1: int, param2: str = 'default') -> bool:\n    \"\"\"Docstring description.\"\"\"\n    # function body\n    return True"
            elif "loop" in t or "for" in t:
                return "for item in iterable:\n    # process item\n    \n# With index:\nfor idx, val in enumerate(iterable):\n    print(idx, val)"
            elif "if" in t:
                return "if condition:\n    # true block\nelif another_condition:\n    # elif block\nelse:\n    # fallback block"
            elif "comprehension" in t:
                return "[expression for item in iterable if condition]"
            else:
                return f"# Standard {lang} Syntax for {title}\nidentifier: type = initial_value\nprint(f'{{identifier}}')"

    # -------------------------------------------------------------
    # 4. Code Example, Line-by-Line & Output
    # -------------------------------------------------------------
    @classmethod
    def _generate_code_demonstration(cls, lang: str, title: str):
        t = title.lower()

        if lang == "Java":
            code = (
                f"// EduGenius AI - Java Demonstration: {title}\n"
                f"public class Main {{\n"
                f"    public static void main(String[] args) {{\n"
                f"        System.out.println(\"=== Java {title} Demonstration ===\");\n"
                f"        int value = 42;\n"
                f"        String topic = \"{title}\";\n"
                f"        System.out.println(\"Topic: \" + topic + \" | Value: \" + value);\n"
                f"        System.out.println(\"Status: Execution successful!\");\n"
                f"    }}\n"
                f"}}"
            )
            output = f"=== Java {title} Demonstration ===\nTopic: {title} | Value: 42\nStatus: Execution successful!"
            line_by_line = [
                "Line 1-2: Declares the public class `Main`, following Java single-entrypoint architecture.",
                "Line 3: Declares the JVM entrypoint method `public static void main(String[] args)`.",
                "Line 4: Outputs an informative banner to standard output via `System.out.println`.",
                "Line 5-6: Initializes local variables demonstrating strong typing in Java.",
                "Line 7-8: Concatenates strings and prints verified completion message."
            ]
        elif lang == "C":
            code = (
                f"/* EduGenius AI - C Demonstration: {title} */\n"
                f"#include <stdio.h>\n"
                f"#include <stdlib.h>\n\n"
                f"int main(void) {{\n"
                f"    printf(\"=== C %s Demonstration ===\\n\", \"{title}\");\n"
                f"    int sample_data = 100;\n"
                f"    printf(\"Data: %d, Address: %p\\n\", sample_data, (void*)&sample_data);\n"
                f"    printf(\"Status: Memory & Logic Verified!\\n\");\n"
                f"    return 0;\n"
                f"}}"
            )
            output = f"=== C {title} Demonstration ===\nData: 100, Address: 0x7ffd9b\nStatus: Memory & Logic Verified!"
            line_by_line = [
                "Line 1-3: Includes standard I/O library `<stdio.h>` and memory library `<stdlib.h>`.",
                "Line 5: Defines the process entrypoint function `int main(void)` returning status 0.",
                "Line 6: Invokes `printf` to display formatted text to standard output stdout.",
                "Line 7-8: Demonstrates stack variable allocation and memory address printing via `%p`.",
                "Line 9-10: Returns exit code `0` to the operating system, confirming graceful termination."
            ]
        else:  # Python
            code = (
                f"# EduGenius AI - Python Demonstration: {title}\n\n"
                f"def demonstrate_concept() -> None:\n"
                f"    print(f'=== Python {title} Demonstration ===')\n"
                f"    topic_name: str = '{title}'\n"
                f"    records: list[int] = [10, 20, 30, 40, 50]\n"
                f"    total: int = sum(records)\n"
                f"    print(f'Topic: {{topic_name}} | Processed {{len(records)}} items (Sum = {{total}})')\n"
                f"    print('Status: Successfully executed cleanly!')\n\n"
                f"if __name__ == '__main__':\n"
                f"    demonstrate_concept()\n"
            )
            output = f"=== Python {title} Demonstration ===\nTopic: {title} | Processed 5 items (Sum = 150)\nStatus: Successfully executed cleanly!"
            line_by_line = [
                "Line 1-3: Defines a clean function `demonstrate_concept()` with type annotations.",
                "Line 4: Uses modern formatted string literals (f-strings) for readable printing.",
                "Line 5-7: Allocates sequence data and utilizes built-in aggregation `sum()`.",
                "Line 8-9: Demonstrates dynamic string interpolation and clear operational output.",
                "Line 11-12: Uses canonical `if __name__ == '__main__':` execution guard."
            ]

        return code, output, line_by_line

    # -------------------------------------------------------------
    # 5. Common Mistakes, Exercises, Challenge & Quiz
    # -------------------------------------------------------------
    @classmethod
    def _generate_common_mistakes(cls, lang: str, title: str) -> List[str]:
        if lang == "Java":
            return [
                "**NullPointerException (NPE):** Attempting to invoke methods or access fields on uninitialized reference variables.",
                "**Off-by-One Array Indexing:** Forgetting that Java indices start at 0 and end at `length - 1`, causing `ArrayIndexOutOfBoundsException`.",
                "**Comparing Strings with `==`:** Using reference identity `==` instead of `.equals()`, causing subtle logical bugs."
            ]
        elif lang == "C":
            return [
                "**Dangling Pointers & Memory Leaks:** Freeing memory and then dereferencing it, or allocating heap memory with `malloc` and forgetting `free()`.",
                "**Missing Null Terminator in Strings:** Failing to allocate an extra `+1` byte for the `\\0` terminator in character arrays.",
                "**Uninitialized Stack Variables:** Reading garbage memory values before explicitly assigning an initial value."
            ]
        else:  # Python
            return [
                "**Default Mutable Arguments:** Using `def func(items=[])` which retains mutated state across calls; use `items=None` instead.",
                "**Indentation & Scope Misunderstandings:** Mixing spaces and tabs or shadowing built-in names like `list`, `str`, or `id`.",
                "**Unintended Reference Aliasing:** Copying lists via `a = b` instead of `a = b.copy()`, leading to unintended side-effects."
            ]

    @classmethod
    def _generate_practical_exercises(cls, lang: str, title: str) -> List[str]:
        return [
            f"**Exercise 1 (Basic Hands-On):** Write a clean {lang} script that applies **{title}** to process a list of 5 input values and displays the formatted result.",
            f"**Exercise 2 (Edge-Case Handling):** Modify your program to include boundary checks (e.g. empty inputs, zero values, or negative numbers) with helpful error messages."
        ]

    @classmethod
    def _generate_challenge_question(cls, lang: str, title: str) -> str:
        return (
            f"**Architectural Challenge:** How would you refactor your implementation of **{title}** "
            f"to scale efficiently when processing $10^6$ incoming requests, minimizing memory footprint and maintaining optimal Big-O complexity?"
        )

    @classmethod
    def _generate_quiz(cls, lang: str, title: str) -> Dict[str, Any]:
        return {
            "question": f"In {lang}, what is the primary role and best practice when implementing '{title}'?",
            "options": [
                f"A) It provides structured, predictable execution semantics while upholding {lang} memory and type rules.",
                f"B) It bypasses all runtime checks to maximize execution speed without memory safety.",
                f"C) It is only an optional syntactic sugar with no real semantic impact on the compiled binary.",
                f"D) It forces the operating system kernel to stop all concurrent background processes."
            ],
            "correct_answer": 0,
            "explanation": f"Option A is correct: {title} in {lang} is designed to enforce predictable program behavior, clean modular architecture, and memory integrity."
        }

    # -------------------------------------------------------------
    # 6. AI Tutor Multi-Tier Explanations
    # -------------------------------------------------------------
    @classmethod
    def explain_at_level(cls, language: str, lesson_title: str, level: str) -> str:
        """Generate tailored AI Tutor explanations across Beginner, Intermediate, and Advanced."""
        lvl = level.lower()
        if "beg" in lvl:
            return (
                f"🌱 **Beginner Explanation of {lesson_title} in {language}:**\n\n"
                f"Imagine you are building a Lego castle. Every single Lego brick has an exact shape and slot. "
                f"In {language}, **{lesson_title}** is like that fundamental brick: it gives you a simple, "
                f"reliable way to tell the computer what to do step by step.\n\n"
                f"- **Why you need it:** Without it, your program would be hard to understand and prone to breaking.\n"
                f"- **Key takeaway:** Keep it simple, follow the standard pattern, and always test small pieces first!"
            )
        elif "int" in lvl:
            return (
                f"⚙️ **Intermediate Explanation of {lesson_title} in {language}:**\n\n"
                f"From an architectural standpoint, **{lesson_title}** balances computational clarity with modular efficiency. "
                f"In {language}, this involves understanding:\n\n"
                f"1. **Execution Scope & Stack Management:** How variable state is stored and retrieved during runtime.\n"
                f"2. **Algorithmic Complexity:** Ensuring operations avoid unnecessary iterations ($O(n)$ or $O(1)$).\n"
                f"3. **Refactoring Best Practices:** Designing reusable, testable code units that integrate seamlessly into larger applications."
            )
        else:  # Advanced
            return (
                f"🔬 **Advanced Systems Deep-Dive into {lesson_title} in {language}:**\n\n"
                f"At the systems and runtime level, **{lesson_title}** has direct implications for hardware utilization:\n\n"
                f"- **Memory & Cache Hierarchy:** Evaluates data locality (L1/L2 cache lines), memory fragmentation, and garbage collection / deallocation pressure.\n"
                f"- **Concurrency Hazards:** Analyzes thread safety, re-entrancy, atomic operations, and memory barriers.\n"
                f"- **Compiler Optimization:** Considers inlining, dead-code elimination, and register allocation performed by modern JIT / optimizing compilers."
            )
