"""
EduGenius AI - Previous Question Paper Analyzer Engine
Analyzes uploaded examination papers (PDF, DOCX, Images) to extract questions,
compute deterministic topic frequencies, detect repeated questions, analyze difficulty,
and synthesize personalized preparation plans, revision schedules, and mock exams.
All statistics are calculated deterministically from the uploaded papers.
"""

import re
import math
from collections import Counter, defaultdict
from ai_engine.llm_service import LLMService


class QuestionPaperAnalyzer:
    """Rigorous analytical engine for processing historical examination papers."""

    # Curricular topic taxonomy mapping across supported domains
    TOPIC_TAXONOMY = {
        "Python": {
            "Loops & Iteration": ["loop", "while", "for", "range", "break", "continue", "nested loop"],
            "Functions & Scope": ["function", "def", "lambda", "return", "argument", "parameter", "recursion", "scope", "global"],
            "Lists & Tuples": ["list", "tuple", "append", "slice", "indexing", "mutable", "immutable", "comprehension"],
            "Dictionaries & Sets": ["dictionary", "dict", "key", "value", "set", "hash", "keys()", "values()"],
            "Object-Oriented Programming": ["class", "object", "inheritance", "polymorphism", "encapsulation", "__init__", "self", "method"],
            "File Handling & Exceptions": ["file", "open", "read", "write", "try", "except", "finally", "with", "exception"],
            "Modules & Libraries": ["import", "module", "package", "math", "random", "os", "sys"],
            "Strings & RegEx": ["string", "str", "substring", "regex", "format", "replace", "split"],
            "Data Structures (Stack/Queue)": ["stack", "queue", "linked list", "push", "pop", "enqueue", "dequeue"]
        },
        "C": {
            "Pointers & Memory": ["pointer", "address", "dereference", "*ptr", "malloc", "calloc", "free", "realloc", "null"],
            "Arrays & Strings": ["array", "string", "strcpy", "strlen", "strcmp", "strcat", "multidimensional"],
            "Functions & Recursion": ["function", "prototype", "call by value", "call by reference", "recursion", "stack frame"],
            "Structures & Unions": ["struct", "union", "typedef", "member", "structure pointer", "arrow operator"],
            "Control Structures": ["if", "else", "switch", "case", "for", "while", "do-while", "break"],
            "File I/O": ["fopen", "fclose", "fread", "fwrite", "fprintf", "fscanf", "fseek", "eof"],
            "Preprocessors & Macros": ["#define", "#include", "macro", "conditional compilation", "#ifdef"]
        },
        "Java": {
            "OOP & Classes": ["class", "object", "constructor", "new", "this", "static", "inheritance", "extends", "super"],
            "Polymorphism & Interfaces": ["interface", "implements", "abstract class", "override", "overload", "dynamic dispatch"],
            "Exception Handling": ["try", "catch", "finally", "throw", "throws", "custom exception", "checked exception"],
            "Collections Framework": ["arraylist", "hashmap", "hashset", "linkedlist", "iterator", "collection", "list", "map"],
            "Multithreading & Concurrency": ["thread", "runnable", "synchronized", "deadlock", "wait", "notify", "volatile"],
            "Generics & Streams": ["generic", "type parameter", "stream", "lambda", "filter", "map"],
            "Java I/O & Serialization": ["fileinputstream", "bufferedreader", "serializable", "scanner", "inputstream"]
        },
        "Data Structures & Algorithms": {
            "Linear Structures": ["array", "linked list", "doubly linked", "circular linked", "stack", "queue", "deque"],
            "Trees & Binary Search Trees": ["binary tree", "bst", "avl", "inorder", "preorder", "postorder", "height", "leaf"],
            "Graphs & Traversals": ["graph", "bfs", "dfs", "adjacency matrix", "dijkstra", "spanning tree", "topological"],
            "Sorting & Searching": ["quicksort", "mergesort", "binary search", "linear search", "bubblesort", "heapsort"],
            "Hashing & Hash Tables": ["hash table", "hash function", "collision", "chaining", "probing", "load factor"],
            "Dynamic Programming": ["dynamic programming", "memoization", "tabulation", "knapsack", "lcs", "fibonacci"],
            "Asymptotic Complexity": ["big-o", "time complexity", "space complexity", "omega", "theta", "recurrence"]
        }
    }

    def __init__(self):
        self.llm = LLMService()

    def extract_questions(self, text: str, paper_name: str = "Paper") -> list[dict]:
        """
        Segment text into individual questions with detected marks, keywords, and preliminary classification.
        """
        lines = text.splitlines()
        questions = []
        current_q = []
        q_num = 1

        # Patterns for question headers: Q1, Q.1, 1., 1), Question 1, etc.
        q_pattern = re.compile(r"^(?:(?:Q(?:uestion)?\.?\s*(\d+[a-z]?))|(\d{1,2})[\.\)]|([a-z]\))\s+)(.*)", re.IGNORECASE)
        # Patterns for marks: [5 Marks], (10M), [2], (5 Marks), etc.
        marks_pattern = re.compile(r"\[(\d{1,2})\s*(?:marks?|m)?\]|\((\d{1,2})\s*(?:marks?|m)\)|(\d{1,2})\s*marks?\b", re.IGNORECASE)

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            match = q_pattern.match(line_str)
            if match and len(line_str) > 5:
                # If there's an existing question accumulated, save it
                if current_q:
                    q_full = " ".join(current_q).strip()
                    if len(q_full) > 15:
                        questions.append(self._parse_single_question(q_full, q_num, paper_name))
                        q_num += 1
                    current_q = []
                current_q.append(line_str)
            else:
                if current_q:
                    current_q.append(line_str)
                elif len(line_str) > 20 and any(w in line_str.lower() for w in ["what", "explain", "write", "define", "differentiate", "calculate", "prove"]):
                    current_q.append(line_str)

        if current_q:
            q_full = " ".join(current_q).strip()
            if len(q_full) > 15:
                questions.append(self._parse_single_question(q_full, q_num, paper_name))

        # Fallback if strict regex found too few questions: split by sentences/lines with question keywords
        if len(questions) < 3:
            raw_splits = re.split(r"\n(?=\d+[\.\)])|\n(?=Q\d+)", text)
            for idx, chunk in enumerate(raw_splits):
                chunk_str = chunk.strip()
                if len(chunk_str) > 20:
                    questions.append(self._parse_single_question(chunk_str, idx + 1, paper_name))

        return questions

    def _parse_single_question(self, text: str, default_num: int, paper_name: str) -> dict:
        """Parse marks, question type, and taxonomy tags for a single question."""
        # Detect marks
        marks_match = re.search(r"\[(\d{1,2})\s*(?:marks?|m)?\]|\((\d{1,2})\s*(?:marks?|m)\)|(\d{1,2})\s*marks?\b", text, re.IGNORECASE)
        marks = 5 # default reasonable marks
        if marks_match:
            for g in marks_match.groups():
                if g and g.isdigit():
                    marks = int(g)
                    break

        t_lower = text.lower()

        # Classify difficulty based on cognitive action verbs
        if any(w in t_lower for w in ["define", "state", "list", "mention", "name", "what is", "which of", "true or false"]):
            difficulty = "Easy"
        elif any(w in t_lower for w in ["prove", "derive", "design", "implement", "construct", "optimize", "analyze", "evaluate"]):
            difficulty = "Hard"
        else:
            difficulty = "Medium"

        # Classify question type
        if any(w in t_lower for w in ["write a program", "code", "implement", "function to", "algorithm", "pseudo-code"]):
            q_type = "Programming & Coding"
        elif any(w in t_lower for w in ["derive", "prove", "solve", "evaluate mathematically"]):
            q_type = "Derivation & Mathematical"
        elif any(w in t_lower for w in ["differentiate", "compare", "distinguish", "tabular"]):
            q_type = "Comparative Analysis"
        elif marks <= 3 or any(w in t_lower for w in ["define", "state", "what is"]):
            q_type = "Short Answer / Conceptual"
        else:
            q_type = "Long Answer / Descriptive"

        return {
            "question_number": default_num,
            "text": text,
            "paper_name": paper_name,
            "marks": marks,
            "difficulty": difficulty,
            "question_type": q_type
        }

    def match_topic(self, text: str, subject_domain: str = "Python") -> str:
        """Deterministically map question text to the most relevant curricular topic."""
        t_lower = text.lower()
        taxonomy = self.TOPIC_TAXONOMY.get(subject_domain, self.TOPIC_TAXONOMY["Python"])

        best_topic = "General Programming Principles"
        max_matches = 0

        for topic, keywords in taxonomy.items():
            matches = sum(1 for kw in keywords if kw in t_lower)
            if matches > max_matches:
                max_matches = matches
                best_topic = topic

        # Fallback heuristic if 0 matches
        if max_matches == 0:
            if any(w in t_lower for w in ["tree", "node", "root", "bst"]):
                return "Trees & Hierarchical Structures"
            if any(w in t_lower for w in ["memory", "pointer", "address"]):
                return "Memory Management & Pointers"
            if any(w in t_lower for w in ["class", "object", "method"]):
                return "Object-Oriented Programming"
            if any(w in t_lower for w in ["loop", "iteration", "recursion"]):
                return "Loops & Control Flow"

        return best_topic

    def detect_repeated_questions(self, all_questions: list[dict]) -> list[dict]:
        """
        Detect exact and near-duplicate repeated questions across uploaded question papers
        using token overlap and lexical Jaccard similarity.
        """
        def get_stem_tokens(txt: str):
            clean = re.sub(r"[^\w\s]", " ", txt.lower())
            stop = {"what", "explain", "write", "define", "discuss", "with", "example", "examples", "marks", "state", "differentiate", "difference", "between", "how", "and", "the", "for"}
            words = [w.rstrip("s") for w in clean.split() if len(w) > 2 and w not in stop]
            return set(words)

        repeated_groups = []
        visited = set()

        for i in range(len(all_questions)):
            if i in visited:
                continue
            qi = all_questions[i]
            tokens_i = get_stem_tokens(qi["text"])
            if not tokens_i:
                continue

            matches = [qi]
            for j in range(i + 1, len(all_questions)):
                if j in visited:
                    continue
                qj = all_questions[j]
                tokens_j = get_stem_tokens(qj["text"])

                # Jaccard similarity between token sets
                intersection = tokens_i.intersection(tokens_j)
                union = tokens_i.union(tokens_j)
                sim = len(intersection) / len(union) if union else 0.0
                overlap_ratio = len(intersection) / min(len(tokens_i), len(tokens_j)) if tokens_i and tokens_j else 0.0

                # Match if significant Jaccard similarity or high overlap ratio on key tokens
                if sim >= 0.28 or overlap_ratio >= 0.40 or len(intersection) >= 3:
                    matches.append(qj)
                    visited.add(j)

            if len(matches) > 1:
                visited.add(i)
                papers_appeared = list(set([m["paper_name"] for m in matches]))
                repeated_groups.append({
                    "canonical_question": qi["text"],
                    "repetition_count": len(matches),
                    "papers_appeared": papers_appeared,
                    "marks_average": round(sum(m["marks"] for m in matches) / len(matches), 1),
                    "variants": [m["text"] for m in matches]
                })

        # Sort by repetition count descending
        repeated_groups.sort(key=lambda x: x["repetition_count"], reverse=True)
        return repeated_groups

    def analyze_papers(self, papers_data: list[dict], subject_domain: str = "Python") -> dict:
        """
        Full analytical pipeline for multiple question papers:
        papers_data: list of {"filename": str, "text": str, "page_count": int}
        """
        all_questions = []
        paper_names = []

        for p in papers_data:
            fname = p.get("filename", "Paper")
            paper_names.append(fname)
            qs = self.extract_questions(p.get("text", ""), paper_name=fname)
            for q in qs:
                q["topic"] = self.match_topic(q["text"], subject_domain)
            all_questions.extend(qs)

        # 1. Deterministic Topic Frequency & Marks Distribution
        topic_counts = Counter()
        topic_marks = Counter()
        difficulty_counts = Counter()
        type_counts = Counter()
        topic_paper_map = defaultdict(lambda: defaultdict(int))

        for q in all_questions:
            t = q["topic"]
            m = q["marks"]
            topic_counts[t] += 1
            topic_marks[t] += m
            difficulty_counts[q["difficulty"]] += 1
            type_counts[q["question_type"]] += 1
            topic_paper_map[t][q["paper_name"]] += 1

        total_q = len(all_questions) or 1
        total_m = sum(topic_marks.values()) or 1

        # 2. Topic Distribution Table Data
        topic_distribution = []
        for topic, count in topic_counts.most_common():
            marks_total = topic_marks[topic]
            pct_questions = round((count / total_q) * 100, 1)
            pct_marks = round((marks_total / total_m) * 100, 1)
            topic_distribution.append({
                "topic": topic,
                "question_count": count,
                "total_marks": marks_total,
                "question_percentage": pct_questions,
                "marks_percentage": pct_marks,
                "priority": "🔥 High Yield" if pct_marks >= 20 or count >= 3 else ("⚖️ Medium" if pct_marks >= 10 else "📘 Standard")
            })

        # 3. Repeated Questions
        repeated_questions = self.detect_repeated_questions(all_questions)

        # 4. Multi-Paper Topic Progression Trends
        paper_trends = []
        for topic in topic_counts.keys():
            trend_counts = [topic_paper_map[topic][p_name] for p_name in paper_names]
            # Check trend direction
            if len(trend_counts) >= 2:
                if trend_counts[-1] > trend_counts[0]:
                    direction = "📈 Increasing Frequency"
                elif trend_counts[-1] == trend_counts[0] and trend_counts[-1] > 0:
                    direction = "🔄 Consistently High"
                else:
                    direction = "📉 Decreasing / Variable"
            else:
                direction = "📌 Recorded in Exam"

            paper_trends.append({
                "topic": topic,
                "occurrences_per_paper": dict(topic_paper_map[topic]),
                "trend_status": direction
            })

        # 5. Extract Most Repeated Concepts / Technical Keywords
        all_words = []
        for q in all_questions:
            clean = re.sub(r"[^\w\s]", " ", q["text"].lower())
            words = [w for w in clean.split() if len(w) > 4 and w not in ["explain", "describe", "write", "following", "between", "difference", "program", "using", "question"]]
            all_words.extend(words)
        concept_counter = Counter(all_words)
        top_repeated_concepts = [{"concept": c.capitalize(), "frequency": count} for c, count in concept_counter.most_common(12)]

        # 6. Synthesize Personalized Preparation Plan & Mock Exam using LLM
        prep_plan = self._generate_preparation_plan(
            subject_domain=subject_domain,
            topic_distribution=topic_distribution,
            repeated_questions=repeated_questions,
            all_questions=all_questions
        )

        return {
            "subject": subject_domain,
            "papers_analyzed": paper_names,
            "total_papers": len(paper_names),
            "total_questions": len(all_questions),
            "all_questions": all_questions,
            "topic_distribution": topic_distribution,
            "repeated_questions": repeated_questions,
            "repeated_concepts": top_repeated_concepts,
            "difficulty_distribution": dict(difficulty_counts),
            "question_types_distribution": dict(type_counts),
            "paper_trends": paper_trends,
            "preparation_plan": prep_plan
        }

    def _generate_preparation_plan(self, subject_domain: str, topic_distribution: list[dict], repeated_questions: list[dict], all_questions: list[dict]) -> dict:
        """Synthesize high-yield revision schedules, practice questions, and mock examination."""
        high_yield_topics = [t["topic"] for t in topic_distribution if "High" in t["priority"]] or [t["topic"] for t in topic_distribution[:3]]

        prompt = (
            f"Act as a chief university examiner in {subject_domain}.\n"
            f"Based on historical question paper analysis:\n"
            f"- High-Yield Topics: {', '.join(high_yield_topics)}\n"
            f"- Repeated Questions Sample: {[r['canonical_question'][:100] for r in repeated_questions[:4]]}\n\n"
            f"Create a 3-part structured Examination Strategy Dossier:\n"
            f"1. DAY-BY-DAY 7-DAY REVISION SCHEDULE (Prioritized by weightage & repetition)\n"
            f"2. TOP 5 PREDICTED HIGH-PROBABILITY EXAM QUESTIONS (With brief model answer hints)\n"
            f"3. 50-MARK BALANCED MOCK EXAMINATION:\n"
            f"   - Part A: 5 Short Answer Questions (2 Marks each = 10 Marks)\n"
            f"   - Part B: 4 Long / Implementation Questions (10 Marks each = 40 Marks, with OR choice)\n"
        )

        res = self.llm.generate(prompt=prompt, system_prompt="You are an expert university academic strategist.", temperature=0.3)
        return {
            "high_yield_topics": high_yield_topics,
            "dossier_markdown": res["text"]
        }
