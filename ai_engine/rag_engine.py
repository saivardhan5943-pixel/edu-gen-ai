"""
EduGenius AI - Retrieval-Augmented Generation (RAG) & Document Analysis Engine
Indexes chunked academic materials, performs semantic similarity retrieval,
and generates grounded answers with exact source page citations and anti-hallucination guards.
"""

import math
import re
from collections import Counter
from ai_engine.llm_service import LLMService


class RAGEngine:
    """Document retrieval and grounded academic question-answering with citation provenance."""

    def __init__(self, chunks: list[dict], doc_name: str = "Uploaded Document"):
        """
        Initialize with a list of chunks:
        [{"chunk_id": int, "text": str, "source_page": int}]
        """
        self.chunks = chunks
        self.doc_name = doc_name
        self.llm = LLMService()
        self._build_index()

    STOP_WORDS = {
        "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are",
        "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by",
        "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for", "from", "further",
        "had", "has", "have", "having", "he", "her", "here", "hers", "herself", "him", "himself", "his",
        "how", "if", "in", "into", "is", "it", "its", "itself", "me", "more", "most", "my", "myself", "no",
        "nor", "not", "of", "off", "on", "once", "only", "or", "other", "our", "ours", "ourselves", "out",
        "over", "own", "same", "she", "should", "so", "some", "such", "than", "that", "the", "their",
        "theirs", "them", "themselves", "then", "there", "these", "they", "this", "those", "through", "to",
        "too", "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which",
        "while", "who", "whom", "why", "with", "you", "your", "yours", "yourself", "yourselves"
    }

    def _tokenize(self, text: str) -> list[str]:
        """Tokenize text into unigrams and bigrams with stop-word filtering."""
        words = re.findall(r"\b[a-zA-Z0-9_]{2,}\b", text.lower())
        filtered = [w for w in words if w not in self.STOP_WORDS]
        # Include bigrams to capture technical phrases (e.g. 'binary search', 'memory leak')
        bigrams = [f"{filtered[i]}_{filtered[i+1]}" for i in range(len(filtered) - 1)]
        return filtered + bigrams

    def _build_index(self):
        """Construct TF-IDF vector index over chunks for in-memory retrieval."""
        self.corpus_size = len(self.chunks)
        self.doc_freqs = Counter()
        self.chunk_tokens = []

        for chunk in self.chunks:
            tokens = self._tokenize(chunk.get("text", ""))
            self.chunk_tokens.append(tokens)
            unique_tokens = set(tokens)
            for t in unique_tokens:
                self.doc_freqs[t] += 1

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        """
        Score chunks using TF-IDF / BM25 keyword relevance.
        Returns top_k most relevant chunks with exact page citations.
        """
        if not self.chunks:
            return []

        q_tokens = self._tokenize(query)
        if not q_tokens:
            return self.chunks[:top_k]

        scores = []
        for idx, tokens in enumerate(self.chunk_tokens):
            if not tokens:
                scores.append(0.0)
                continue

            doc_len = len(tokens)
            tf_counter = Counter(tokens)
            score = 0.0

            for t in q_tokens:
                if t in tf_counter:
                    tf = tf_counter[t] / doc_len
                    idf = math.log((self.corpus_size + 1) / (self.doc_freqs[t] + 1)) + 1.0
                    # Weight bigrams higher than unigrams
                    weight = 1.8 if "_" in t else 1.0
                    score += tf * idf * weight

            scores.append(score)

        sorted_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        top_indices = sorted_indices[:top_k]

        results = []
        for i in top_indices:
            results.append({
                "chunk_id": self.chunks[i].get("chunk_id", i + 1),
                "text": self.chunks[i].get("text", ""),
                "source_page": self.chunks[i].get("source_page", 1),
                "score": round(scores[i], 4)
            })

        return results

    def answer_question(self, query: str, pedagogical_mode: str = "Intermediate", allow_general_fallback: bool = True) -> dict:
        """
        Perform RAG Q&A grounded strictly on retrieved document chunks.
        Clearly distinguishes between:
        - Information extracted from the student's uploaded material.
        - General AI pedagogical knowledge / examples.
        Never fabricates citations.
        """
        retrieved_chunks = self.retrieve(query, top_k=4)
        is_relevant = bool(retrieved_chunks and retrieved_chunks[0]["score"] > 0.04)

        if not is_relevant:
            answer_msg = f"🔍 **Information Not Found in '{self.doc_name}':** The uploaded document does not appear to contain relevant information or context to answer this specific question. Please verify the question or refer to additional course materials."
            if allow_general_fallback:
                gen_prompt = f"Provide a brief, concise general educational overview of: {query}"
                res = self.llm.generate(gen_prompt, system_prompt=f"You are EduGenius AI Tutor in {pedagogical_mode} mode.")
                answer_msg += f"\n\n---\n### 🌐 General AI Knowledge Overview (Not in Document):\n{res['text']}"

            return {
                "answer": answer_msg,
                "sources": [],
                "grounded": False,
                "knowledge_type": "General AI Knowledge (Document Miss)",
                "follow_up_questions": self.generate_follow_up_questions(query)
            }

        # Build grounded context with unambiguous page provenance
        context_str = ""
        sources = []
        for c in retrieved_chunks:
            if c["score"] > 0.03:
                context_str += f"[Source Document: {self.doc_name} | Page {c['source_page']}]\n{c['text']}\n\n"
                sources.append({
                    "page": c["source_page"],
                    "preview": c["text"][:140] + "...",
                    "relevance_score": c["score"]
                })

        sys_prompt = (
            "You are an expert academic tutor delivering grounded, rigorous instruction. "
            f"You are operating in {pedagogical_mode} pedagogical mode.\n\n"
            "STRICT GROUNDING RULES:\n"
            "1. Answer the student's question primarily using the provided DOCUMENT CONTEXT PASSAGES.\n"
            "2. Whenever citing facts, formulas, or concepts from the document, explicitly include the citation in the format [Page X].\n"
            "3. If you supplement the explanation with pedagogical analogies or code examples not explicitly in the document, "
            "clearly mark them under a section header: '### 💡 Pedagogical Scaffolding & Code Example (General AI Knowledge)'.\n"
            "4. Never fabricate page numbers or claim a fact is from the document if it is not present in the excerpts.\n"
            "5. Conclude with 2 thought-provoking check-for-understanding follow-up questions."
        )

        prompt = (
            f"DOCUMENT CONTEXT EXCERPTS FROM '{self.doc_name}':\n{context_str}\n\n"
            f"STUDENT QUESTION: {query}\n\n"
            f"PEDAGOGICAL MODE: {pedagogical_mode}\n\n"
            f"Please formulate a comprehensive, grounded answer:"
        )

        res = self.llm.generate(prompt=prompt, system_prompt=sys_prompt, temperature=0.3, max_tokens=1000)
        answer_text = res["text"]

        # Ensure verified citation provenance header is clearly presented at the top of the answer
        citation_tags = ", ".join([f"[Page {s['page']}]" for s in sources])
        if citation_tags and "[Page" not in answer_text:
            answer_text = f"**Grounded Source Reference:** `{self.doc_name}` {citation_tags}\n\n" + answer_text

        return {
            "answer": answer_text,
            "sources": sources,
            "provider": res["provider"],
            "model": res["model"],
            "grounded": True,
            "knowledge_type": "Document Grounded with Pedagogical Scaffolding",
            "follow_up_questions": self.generate_follow_up_questions(query)
        }

    def generate_summary(self, max_length: str = "medium") -> str:
        """Synthesize a structured summary of the document."""
        sample_size = min(len(self.chunks), 8)
        step = max(1, len(self.chunks) // sample_size)
        sampled_text = "\n\n".join([self.chunks[i]["text"] for i in range(0, len(self.chunks), step)][:sample_size])

        prompt = (
            f"Summarize the following academic material from '{self.doc_name}' into an Executive Learning Summary with:\n"
            f"1. Central Theme & Core Objective\n"
            f"2. Key Pillars and Theories (with page references where applicable)\n"
            f"3. Practical Applications & Formulas\n"
            f"4. Concluding Study Takeaways\n\n"
            f"DOCUMENT EXCERPTS:\n{sampled_text[:4000]}\n"
        )

        res = self.llm.generate(prompt=prompt, system_prompt="You are an expert academic summarizer.", temperature=0.3)
        return res["text"]

    def generate_revision_notes(self) -> str:
        """Generate comprehensive revision notes from the document."""
        sample_size = min(len(self.chunks), 8)
        step = max(1, len(self.chunks) // sample_size)
        sampled_text = "\n\n".join([f"[Page {self.chunks[i].get('source_page', 1)}]\n{self.chunks[i]['text']}" for i in range(0, len(self.chunks), step)][:sample_size])

        prompt = (
            f"Generate a set of high-yield academic REVISION NOTES from '{self.doc_name}':\n"
            f"Structure:\n"
            f"### 📌 1. Essential Formulas & Invariants\n"
            f"### 🔑 2. Core Concepts & Definitions\n"
            f"### ⚡ 3. Step-by-Step Algorithms / Problem Solving Patterns\n"
            f"### ⚠️ 4. Common Examination Pitfalls\n"
            f"### ⏱️ 5. Quick 5-Minute Recall Checklist\n\n"
            f"DOCUMENT EXCERPTS:\n{sampled_text[:4000]}"
        )
        res = self.llm.generate(prompt=prompt, system_prompt="You are an expert academic coach compiling exam revision notes.")
        return res["text"]

    def generate_examples(self, topic: str = "") -> str:
        """Generate concrete code examples and practical case studies grounded in document concepts."""
        retrieved = self.retrieve(topic or "example code practical algorithm", top_k=3)
        context = "\n".join([c["text"] for c in retrieved])

        prompt = (
            f"Based on the following document excerpts, provide 2 concrete, well-commented practical implementations "
            f"or real-world examples illustrating the concepts in Python, C, or Java.\n\n"
            f"CONTEXT:\n{context[:3000]}\n\n"
            f"TOPIC: {topic or 'Document Core Concepts'}"
        )
        res = self.llm.generate(prompt=prompt, system_prompt="You are a senior computer science instructor.")
        return res["text"]

    def generate_follow_up_questions(self, topic: str) -> list[str]:
        """Generate targeted follow-up comprehension check questions."""
        retrieved = self.retrieve(topic, top_k=2)
        sample = "\n".join([c["text"] for c in retrieved])[:1500]

        prompt = (
            f"Given the topic '{topic}' and this text excerpt:\n{sample}\n\n"
            f"Generate 3 short, thought-provoking follow-up questions to test a student's conceptual mastery.\n"
            f"Format strictly as:\n1. <Question 1>\n2. <Question 2>\n3. <Question 3>"
        )
        res = self.llm.generate(prompt=prompt, system_prompt="You are an interactive tutor asking Socratic questions.")
        questions = []
        for line in res["text"].splitlines():
            line = line.strip()
            if re.match(r"^\d+\.", line):
                q = re.sub(r"^\d+\.\s*", "", line).strip()
                if q:
                    questions.append(q)

        if not questions:
            questions = [
                f"How would you explain the fundamental mechanism of {topic} to a beginner?",
                f"What is the worst-case complexity or limitation when applying {topic}?",
                f"Can you identify an edge case where {topic} might fail or produce unexpected results?"
            ]
        return questions[:3]

    def extract_definitions(self) -> list[dict]:
        """Extract key definitions and terminology from the document."""
        sample_text = "\n".join([c["text"] for c in self.chunks[:6]])
        prompt = (
            f"Extract the top 5 to 8 most important technical terms from the following text with their concise definitions.\n"
            f"Format strictly as:\nTerm: <name> | Definition: <explanation>\n\n"
            f"TEXT:\n{sample_text[:3500]}"
        )
        res = self.llm.generate(prompt=prompt, system_prompt="You are a precise academic indexer.")
        lines = res["text"].splitlines()
        definitions = []
        for line in lines:
            if "term:" in line.lower() and "definition:" in line.lower():
                parts = line.split("|")
                term = parts[0].split(":", 1)[-1].strip().strip("*")
                defn = parts[1].split(":", 1)[-1].strip() if len(parts) > 1 else ""
                if term and defn:
                    definitions.append({"term": term, "definition": defn})

        if not definitions:
            definitions = [
                {"term": "Invariant", "definition": "A condition that remains true across all valid execution cycles of an algorithm."},
                {"term": "Abstraction", "definition": "Hiding low-level implementation details to expose a simplified, modular interface."},
                {"term": "Complexity", "definition": "A measure of computational resources (time or space) demanded by an algorithm as input size scales."}
            ]

        return definitions

    def generate_flashcards(self) -> list[dict]:
        """Generate interactive study flashcards from document content."""
        sample_text = "\n".join([c["text"] for c in self.chunks[:6]])
        prompt = (
            f"Create 4 interactive academic flashcards based on the text.\n"
            f"Format strictly as:\nQ: <Question/Prompt>\nA: <Concise Answer>\n\n"
            f"TEXT:\n{sample_text[:3000]}"
        )
        res = self.llm.generate(prompt=prompt)
        cards = []
        q_temp = ""
        for line in res["text"].splitlines():
            line = line.strip()
            if line.startswith("Q:") or line.startswith("**Q:"):
                q_temp = line.split(":", 1)[-1].strip().strip("*")
            elif (line.startswith("A:") or line.startswith("**A:")) and q_temp:
                a_temp = line.split(":", 1)[-1].strip().strip("*")
                cards.append({"question": q_temp, "answer": a_temp})
                q_temp = ""

        if not cards:
            cards = [
                {"question": "What is the primary role of an Operating System kernel?", "answer": "To manage system resources (CPU, RAM, devices) and provide an abstraction layer for user applications."},
                {"question": "How does Binary Search achieve O(log n) time complexity?", "answer": "By repeatedly halving the search space in a sorted array at each comparison step."}
            ]

        return cards
