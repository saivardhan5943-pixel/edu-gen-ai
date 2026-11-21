"""
EduGenius AI - Database Session Management & Seed Initialization
Handles SQLite lifecycle, schema migration, and initial educational seed data.
"""

import json
import hashlib
import os
from datetime import datetime
from contextlib import contextmanager
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config.settings import DATABASE_URL
from database.models import (
    Base, User, Course, Lesson, Achievement, Quiz, QuizQuestion, TopicMastery
)

# Engine & Session
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)


@contextmanager
def get_db():
    """Thread-safe context manager for database sessions."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def hash_password(password: str, salt: str = None) -> tuple[str, str]:
    """Secure password hashing using PBKDF2 HMAC-SHA256."""
    if not salt:
        salt = os.urandom(16).hex()
    pwd_bytes = password.encode("utf-8")
    salt_bytes = salt.encode("utf-8")
    pwd_hash = hashlib.pbkdf2_hmac("sha256", pwd_bytes, salt_bytes, 100000).hex()
    return pwd_hash, salt


def verify_password(password: str, password_hash: str, salt: str) -> bool:
    """Verify password against stored hash and salt."""
    test_hash, _ = hash_password(password, salt)
    return test_hash == password_hash


def migrate_db_columns():
    """Ensure new columns exist on legacy tables in SQLite."""
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            # 1. Migrate lessons table
            res = conn.execute(text("PRAGMA table_info(lessons)")).fetchall()
            existing_cols = {row[1] for row in res}
            new_cols = [
                ("module_name", "VARCHAR(120) DEFAULT 'General'"),
                ("module_order", "INTEGER DEFAULT 1"),
                ("difficulty_level", "VARCHAR(30) DEFAULT 'Beginner'"),
                ("lesson_metadata_json", "TEXT DEFAULT '{}'")
            ]
            for col_name, col_def in new_cols:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE lessons ADD COLUMN {col_name} {col_def}"))

            # 2. Migrate courses table (is_published)
            c_res = conn.execute(text("PRAGMA table_info(courses)")).fetchall()
            c_existing = {row[1] for row in c_res}
            if "is_published" not in c_existing:
                conn.execute(text("ALTER TABLE courses ADD COLUMN is_published BOOLEAN DEFAULT 1"))

            conn.commit()
    except Exception:
        pass


def init_db():
    """Create all tables and populate default seed data."""
    Base.metadata.create_all(bind=engine)
    migrate_db_columns()

    with get_db() as db:
        # 1. Seed Default Users if none exist
        if db.query(User).count() == 0:
            student_hash, student_salt = hash_password("student123")
            teacher_hash, teacher_salt = hash_password("teacher123")
            admin_hash, admin_salt = hash_password("admin123")

            users = [
                User(
                    username="student",
                    email="student@edugenius.ai",
                    password_hash=student_hash,
                    salt=student_salt,
                    full_name="Alex Rivera",
                    role="student",
                    learning_level="Intermediate",
                    preferred_language="en",
                    total_points=250,
                    current_streak=4,
                    highest_streak=7,
                    bio="Computer Science undergraduate passionate about AI and Systems Engineering."
                ),
                User(
                    username="teacher",
                    email="teacher@edugenius.ai",
                    password_hash=teacher_hash,
                    salt=teacher_salt,
                    full_name="Dr. Eleanor Vance",
                    role="teacher",
                    learning_level="Advanced",
                    preferred_language="en",
                    total_points=1200,
                    current_streak=15,
                    highest_streak=25,
                    bio="Professor of Computer Science & Educational Curriculum Lead."
                ),
                User(
                    username="admin",
                    email="admin@edugenius.ai",
                    password_hash=admin_hash,
                    salt=admin_salt,
                    full_name="EduGenius Administrator",
                    role="admin",
                    learning_level="Advanced",
                    preferred_language="en",
                    total_points=5000,
                    current_streak=30,
                    highest_streak=50,
                    bio="Platform Administrator."
                )
            ]
            db.add_all(users)
            db.flush()

        # 2. Seed Default Achievements
        if db.query(Achievement).count() == 0:
            badges = [
                Achievement(code="FIRST_LESSON", title="Curious Scholar", description="Completed your first educational lesson.", icon="🌟", category="Learning", points_reward=50),
                Achievement(code="QUIZ_ACE", title="Quiz Master", description="Scored 100% on any practice or assessment quiz.", icon="🎯", category="Assessment", points_reward=100),
                Achievement(code="CODE_WARRIOR", title="Code Pioneer", description="Successfully executed code in the Programming Lab.", icon="💻", category="Programming", points_reward=60),
                Achievement(code="VIDEO_CREATOR", title="AI Director", description="Generated your first educational AI video.", icon="🎬", category="Creation", points_reward=120),
                Achievement(code="STREAK_3", title="Relentless Spark", description="Maintained an active 3-day learning streak.", icon="🔥", category="Consistency", points_reward=80),
                Achievement(code="STREAK_7", title="Unstoppable Flame", description="Maintained a 7-day study streak.", icon="⚡", category="Consistency", points_reward=200),
                Achievement(code="DOUBT_CRUSHER", title="Deep Thinker", description="Submitted and solved a complex doubt in the Doubt Solver.", icon="💡", category="Problem Solving", points_reward=70),
                Achievement(code="DOC_SCHOLAR", title="Research Analyst", description="Analyzed an academic document or textbook with RAG.", icon="📚", category="Research", points_reward=90),
            ]
            db.add_all(badges)
            db.flush()

        # 3. Seed Default Courses conforming to Python, C, Java curriculum
        if db.query(Course).count() == 0:
            # Course 1: Python Masterclass
            py_course = Course(
                title="Python Programming Mastery",
                description="Complete end-to-end Python roadmap from absolute fundamentals to OOP, file I/O, and advanced software design.",
                category="Python",
                difficulty="Beginner to Advanced",
                icon="🐍"
            )
            db.add(py_course)
            db.flush()

            # Required 14 topics for Python
            py_topics = [
                ("Introduction to Python", "Overview of Python, features, interpreted nature, dynamic typing, and setup.", "print('Welcome to Python!')", 10),
                ("Variables and Data Types", "Integers, floats, strings, booleans, type conversion, and memory references.", "x = 42\nname = 'Alice'\nprint(f'{name}: {type(x)}')", 15),
                ("Operators & Expressions", "Arithmetic, comparison, logical, bitwise, assignment, and identity operators.", "a, b = 10, 3\nprint(f'Quotient: {a // b}, Remainder: {a % b}')", 12),
                ("Conditional Statements", "if, elif, else branching logic, ternary expressions, and structural pattern matching.", "score = 85\nif score >= 90: grade = 'A'\nelif score >= 80: grade = 'B'\nelse: grade = 'C'\nprint(grade)", 15),
                ("Loops and Iteration", "while loops, for loops, range(), enumerate(), zip(), break, continue, and pass.", "for i in range(1, 6):\n    print('*' * i)", 18),
                ("Functions and Scope", "Function definitions, parameters, *args, **kwargs, lambda functions, and LEGB scope.", "def fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        yield a\n        a, b = b, a + b\nprint(list(fibonacci(7)))", 20),
                ("Lists and Tuples", "Sequence types, mutable vs immutable, indexing, slicing, comprehensions, and methods.", "squares = [x**2 for x in range(10) if x % 2 == 0]\nprint(squares)", 20),
                ("Dictionaries and Sets", "Hash tables in Python, key-value mappings, set theory, uniqueness, and dict comprehensions.", "inventory = {'apple': 10, 'orange': 5}\nprint(inventory.get('apple', 0))", 18),
                ("Object-Oriented Programming", "Classes, objects, constructors (__init__), encapsulation, inheritance, and polymorphism.", "class Student:\n    def __init__(self, name):\n        self.name = name\ns = Student('Alex Rivera')\nprint(s.name)", 25),
                ("Exception Handling", "try, except, else, finally blocks, custom exceptions, and robust defensive programming.", "try:\n    res = 10 / 2\nexcept ZeroDivisionError:\n    res = 0\nfinally:\n    print(f'Result: {res}')", 15),
                ("File Handling", "Reading, writing, appending files, context managers ('with' open), and path handling.", "with open('demo.txt', 'w') as f:\n    f.write('EduGenius AI Notes')\nprint('Saved!')", 15),
                ("Modules and Packages", "Import system, __name__ == '__main__', sys.path, and standard library utilities.", "import math\nprint(f'Pi: {math.pi:.4f}')", 15),
                ("Advanced Python", "Decorators, generators, iterators, dunder methods, type hinting, and collections.", "def log_call(func):\n    def wrapper(*args):\n        return func(*args)\n    return wrapper", 22),
                ("Practical Projects", "Building real-world CLI tools, algorithmic solvers, and data analysis pipelines.", "# Final Project: Smart Student Grade Analyzer\ndef analyze_grades(scores):\n    return sum(scores) / len(scores)\nprint(analyze_grades([95, 88, 92]))", 30)
            ]

            for order, (title, desc, code, dur) in enumerate(py_topics, 1):
                db.add(Lesson(
                    course_id=py_course.id,
                    title=title,
                    description=desc,
                    order=order,
                    content=f"### {title}\n\n{desc}\n\nMastering this topic establishes core algorithmic and software design competencies in modern Python.",
                    code_example=code,
                    programming_language="Python",
                    duration_min=dur,
                    key_points_json=json.dumps(["Core syntax mechanics", "Memory and computational cost", "Industry standard best practices"])
                ))

            # Course 2: C Programming Essentials
            c_course = Course(
                title="C Programming & Memory Architecture",
                description="Low-level systems programming, pointers, manual memory allocation, structs, and computer architecture fundamentals.",
                category="C",
                difficulty="Intermediate",
                icon="⚙️"
            )
            db.add(c_course)
            db.flush()

            c_topics = [
                ("Structure of a C Program", "Compilers, preprocessor directives, header files, and the main() entrypoint.", "#include <stdio.h>\n\nint main() {\n    printf(\"Hello, EduGenius C Lab!\\n\");\n    return 0;\n}", 15),
                ("Data Types & Memory Sizes", "Primitive types (int, float, char, double), signed vs unsigned, sizeof operator.", "#include <stdio.h>\n\nint main() {\n    printf(\"Size of int: %zu bytes\\n\", sizeof(int));\n    return 0;\n}", 15),
                ("Pointers & Memory Addresses", "Address-of operator (&), dereference operator (*), pointer arithmetic, and null pointers.", "#include <stdio.h>\n\nint main() {\n    int val = 100;\n    int *ptr = &val;\n    printf(\"Address: %p, Value: %d\\n\", ptr, *ptr);\n    return 0;\n}", 25),
                ("Arrays & Pointer Duality", "1D and 2D arrays, decay into pointers, and string manipulation using char arrays.", "#include <stdio.h>\n\nint main() {\n    int arr[3] = {10, 20, 30};\n    printf(\"First: %d, Second: %d\\n\", *arr, *(arr + 1));\n    return 0;\n}", 20),
                ("Dynamic Memory Allocation", "malloc, calloc, realloc, and free. Preventing memory leaks and dangling pointers.", "#include <stdio.h>\n#include <stdlib.h>\n\nint main() {\n    int *arr = (int*)malloc(5 * sizeof(int));\n    if (!arr) return 1;\n    arr[0] = 42;\n    printf(\"Allocated val: %d\\n\", arr[0]);\n    free(arr);\n    return 0;\n}", 30),
                ("Structures and Unions", "User-defined types, typedef, arrow operator (->), memory alignment and padding.", "#include <stdio.h>\n\nstruct Student {\n    char name[30];\n    int age;\n};\n\nint main() {\n    struct Student s = {\"Alex\", 20};\n    printf(\"%s: %d\\n\", s.name, s.age);\n    return 0;\n}", 25)
            ]

            for order, (title, desc, code, dur) in enumerate(c_topics, 1):
                db.add(Lesson(
                    course_id=c_course.id,
                    title=title,
                    description=desc,
                    order=order,
                    content=f"### {title}\n\n{desc}\n\nUnderstand direct hardware and memory interactions in C.",
                    code_example=code,
                    programming_language="C",
                    duration_min=dur,
                    key_points_json=json.dumps(["Direct pointer manipulation", "Stack vs Heap memory", "Preventing buffer overflows"])
                ))

            # Course 3: Java Object-Oriented Engineering
            java_course = Course(
                title="Java Software Engineering & OOP",
                description="Enterprise-grade Java programming, JVM bytecode, strong typing, Collections framework, and Design Patterns.",
                category="Java",
                difficulty="Intermediate",
                icon="☕"
            )
            db.add(java_course)
            db.flush()

            java_topics = [
                ("JVM Architecture & First Program", "JDK, JRE, JVM, compilation to bytecode, and the Main class.", "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello from EduGenius Java Lab!\");\n    }\n}", 15),
                ("Classes, Objects & Constructors", "Object state and behavior, constructor overloading, and the 'this' keyword.", "public class Main {\n    static class Counter {\n        private int count = 0;\n        public void inc() { count++; }\n        public int get() { return count; }\n    }\n    public static void main(String[] args) {\n        Counter c = new Counter();\n        c.inc();\n        System.out.println(\"Count: \" + c.get());\n    }\n}", 20),
                ("Inheritance & Polymorphism", "Extending classes, abstract classes, method overriding (@Override), and dynamic binding.", "public class Main {\n    static abstract class Animal { abstract void speak(); }\n    static class Dog extends Animal { void speak() { System.out.println(\"Woof!\"); } }\n    public static void main(String[] args) {\n        Animal a = new Dog();\n        a.speak();\n    }\n}", 25),
                ("Interfaces & Modern Java", "Multiple inheritance via interfaces, default methods, and clean contract-based APIs.", "public class Main {\n    interface Playable { void play(); }\n    public static void main(String[] args) {\n        Playable p = () -> System.out.println(\"Playing media...\");\n        p.play();\n    }\n}", 20),
                ("Java Collections Framework", "ArrayList, LinkedList, HashMap, HashSet, Iterators, and Generic type parameters.", "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        List<String> list = new ArrayList<>();\n        list.add(\"Data Structures\");\n        list.add(\"Algorithms\");\n        System.out.println(list);\n    }\n}", 25)
            ]

            for order, (title, desc, code, dur) in enumerate(java_topics, 1):
                db.add(Lesson(
                    course_id=java_course.id,
                    title=title,
                    description=desc,
                    order=order,
                    content=f"### {title}\n\n{desc}\n\nBuild structured, robust enterprise software using Java.",
                    code_example=code,
                    programming_language="Java",
                    duration_min=dur,
                    key_points_json=json.dumps(["JVM memory model", "OOP Pillars", "Type safety & Generics"])
                ))

        # 4. Seed Starter Quizzes
        if db.query(Quiz).count() == 0:
            quiz_py = Quiz(
                title="Python Core Mastery Diagnostic",
                topic="Python Fundamentals",
                subject="Python",
                difficulty="Medium",
                time_limit_min=10,
                total_questions=5
            )
            db.add(quiz_py)
            db.flush()

            questions = [
                QuizQuestion(
                    quiz_id=quiz_py.id,
                    question_text="Which of the following data structures in Python is immutable?",
                    question_type="mcq",
                    options_json=json.dumps(["List", "Dictionary", "Tuple", "Set"]),
                    correct_answer="Tuple",
                    explanation="Tuples are immutable sequence types in Python; their contents cannot be modified in-place after creation.",
                    points=10
                ),
                QuizQuestion(
                    quiz_id=quiz_py.id,
                    question_text="What is the time complexity of looking up a key in a standard Python dictionary on average?",
                    question_type="mcq",
                    options_json=json.dumps(["O(1)", "O(log n)", "O(n)", "O(n^2)"]),
                    correct_answer="O(1)",
                    explanation="Python dictionaries are implemented as high-performance hash tables, providing O(1) average-time complexity for lookups, insertions, and deletions.",
                    points=10
                ),
                QuizQuestion(
                    quiz_id=quiz_py.id,
                    question_text="In Python, variable assignment creates a new memory copy of an object by default.",
                    question_type="tf",
                    options_json=json.dumps(["True", "False"]),
                    correct_answer="False",
                    explanation="In Python, assignment binds a name to an existing object reference, rather than copying the underlying memory.",
                    points=10
                ),
                QuizQuestion(
                    quiz_id=quiz_py.id,
                    question_text="What keyword is used in Python to create an anonymous inline function?",
                    question_type="fill",
                    options_json=json.dumps([]),
                    correct_answer="lambda",
                    explanation="The 'lambda' keyword creates anonymous, single-expression function objects.",
                    points=10
                ),
                QuizQuestion(
                    quiz_id=quiz_py.id,
                    question_text="What does PEP 8 define in the Python ecosystem?",
                    question_type="mcq",
                    options_json=json.dumps(["The style guide for Python code", "The core compiler bytecode specification", "The package index protocol", "The garbage collector algorithm"]),
                    correct_answer="The style guide for Python code",
                    explanation="PEP 8 is the official Style Guide for Python Code, detailing conventions for indentation, naming, and structure.",
                    points=10
                )
            ]
            db.add_all(questions)
            db.flush()

        # 5. Seed Starter Topic Mastery for default student (Alex Rivera, id 1)
        if db.query(TopicMastery).count() == 0:
            masteries = [
                TopicMastery(user_id=1, subject="Python", topic="Variables and Data Types", mastery_score=88.0, attempts_count=12, correct_count=11, status="mastered"),
                TopicMastery(user_id=1, subject="Python", topic="Conditional Statements", mastery_score=82.0, attempts_count=10, correct_count=8, status="mastered"),
                TopicMastery(user_id=1, subject="Python", topic="Loops and Iteration", mastery_score=75.0, attempts_count=8, correct_count=6, status="improving"),
                TopicMastery(user_id=1, subject="Python", topic="Functions and Scope", mastery_score=68.0, attempts_count=7, correct_count=5, status="improving"),
                TopicMastery(user_id=1, subject="Python", topic="Object-Oriented Programming", mastery_score=45.0, attempts_count=6, correct_count=3, status="weak"),
                TopicMastery(user_id=1, subject="C", topic="Pointers & Memory Addresses", mastery_score=38.0, attempts_count=5, correct_count=2, status="weak"),
                TopicMastery(user_id=1, subject="Java", topic="Classes, Objects & Constructors", mastery_score=70.0, attempts_count=6, correct_count=4, status="improving"),
            ]
            db.add_all(masteries)
            db.flush()

        # 6. Ensure comprehensive 909-lesson curriculum is synchronized
        if db.query(Lesson).count() < 100:
            try:
                from curriculum.curriculum_service import CurriculumService
                CurriculumService.sync_database_curriculum()
            except Exception:
                pass
