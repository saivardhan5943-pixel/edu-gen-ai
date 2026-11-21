# -*- coding: utf-8 -*-
"""
EduGenius AI - Section IV, V Content Module
"""

SEC_IV_TITLE = "IV. EDUGENIUS AI SYSTEM ARCHITECTURE"
SEC_IV_TEXT = [
    (
        "A. Layered Architectural Topology\n"
        "EduGenius AI is designed around a five-tier decoupled architectural topology engineered to maximize modularity, "
        "computational efficiency, and fault tolerance across diverse deployment environments. Fig. 1 illustrates the "
        "comprehensive system architecture, highlighting the unidirectional data pipelines and bidirectional control interfaces "
        "connecting the presentation, orchestration, core engine, execution, and persistence layers."
    ),
    (
        "1) Presentation Layer (Streamlit UI): The outermost tier provides a responsive, web-based educational dashboard "
        "built entirely in Python using Streamlit. The interface is organized into sixteen dedicated functional modules, "
        "including Course Catalog, Interactive AI Tutor, Study Material RAG Analyzer, Automated Video Studio, Doubt Resolution "
        "Lab, Sandboxed Programming IDE, Dynamic Assessment Arena, Learning Path Navigator, and Progress Analytics. The "
        "interface features dynamic CSS injection for contrast-optimized dark and light pedagogical themes, responsive "
        "asynchronous state management, and interactive Plotly visualization widgets."
    ),
    (
        "2) Multi-Agent Orchestration & Routing Layer: Serving as the system's cognitive nervous system, this layer parses "
        "incoming user requests, inspects session state, and dispatches sub-tasks to specialized domain engines. It enforces "
        "prompt templates, maintains conversational turn history, sanitizes input queries against prompt-injection attacks, "
        "and handles graceful fallback degradation when external APIs or compilers are unavailable."
    ),
    (
        "3) Core Domain Engines: This tier houses the specialized artificial intelligence agents responsible for pedagogical "
        "logic: TutorEngine (multi-tier explanation generation), RAGEngine (document ingestion, sliding-window chunking, "
        "and cosine retrieval), VideoEngine (script authoring and scene decomposition), CodingEngine (AST parsing and complexity "
        "heuristics), DoubtSolverEngine (semantic query matching), QuestionGenerator (MCQ and assessment synthesis), "
        "and RecommendationEngine (mastery-based course ranking)."
    ),
    (
        "4) Execution & Multimedia Subsystem: This runtime layer interfaces directly with system binaries to perform heavy "
        "computational workloads. It manages isolated OS subprocesses for sandboxed Python, C (GCC), and Java (OpenJDK) execution; "
        "drives the offline pyttsx3 Text-to-Speech narration engine; generates vector educational diagrams via Matplotlib and Manim; "
        "and coordinates FFmpeg subprocesses for audiovisual frame concatenation and H.264 video encoding."
    ),
    (
        "5) Data Persistence Layer: The foundational tier comprises an SQLite relational database managed via the SQLAlchemy "
        "Object-Relational Mapping (ORM) framework. It encapsulates 18 normalized relational entities, enforcing referential "
        "integrity, ACID transactions, cryptographic password hashing (SHA-256 with distinct per-user cryptographic salts), "
        "and persistent student progress tracking."
    ),
    (
        "TABLE I summarizes the functional responsibilities, underlying software components, and performance targets "
        "governing each major subsystem within EduGenius AI."
    )
]

SEC_V_TITLE = "V. DETAILED SUBSYSTEM METHODOLOGY AND IMPLEMENTATION"
SEC_V_TEXT = [
    (
        "A. Multi-Tiered Conversational AI Tutor\n"
        "The core conversational tutor is designed to provide adaptive pedagogical scaffolding tailored to the student's "
        "conceptual readiness. Traditional conversational chatbots maintain a single, uncalibrated tone that either overwhelms "
        "novices with jargon or frustrates advanced students with superficial oversimplifications. EduGenius AI formalizes "
        "a multi-tier conversational state model governed by dialogue state vector $\\mathbf{S}_t$:"
    ),
    (
        "\\begin{equation}\n"
        "\\mathbf{S}_t = \\left\\langle q_t, \\; \\mathcal{H}_{t-k:t-1}, \\; \\mathcal{T}_u, \\; \\mathcal{C}_{\\text{active}} \\right\\rangle\n"
        "\\end{equation}"
    ),
    (
        "Where $q_t$ represents the current student query, $\\mathcal{H}_{t-k:t-1}$ denotes the conversational history buffer "
        "retaining the previous $k$ dialogue turns (default $k=6$), $\\mathcal{T}_u \\in \\{\\text{Beginner}, \\text{Intermediate}, "
        "\\text{Advanced}\\}$ is the active pedagogical mode, and $\\mathcal{C}_{\\text{active}}$ designates the active course "
        "and lesson metadata context. When a student query arrives, the system injects strict prompt constraints specific to "
        "the selected pedagogical tier, as detailed in TABLE III."
    ),
    (
        "Algorithm 1 details the operational execution loop of the Conversational Tutor Engine. The system first checks "
        "whether active course context exists; if so, lesson objectives are prepended to the system prompt. The prompt directs "
        "the underlying LLM service to produce a structured JSON or markdown payload containing: (i) the primary explanation, "
        "(ii) a real-world concrete analogy, (iii) common conceptual pitfalls to avoid, and (iv) two metacognitive check-for-understanding "
        "follow-up questions. This structured decomposition prevents rambling prose and enforces active cognitive engagement."
    ),
    (
        "B. Retrieval-Augmented Generation (RAG) and Page Provenance Engine\n"
        "The Study Material Analyzer enables students to upload dense academic artifacts—including textbook chapters, research papers, "
        "and lecture slide decks—in PDF, PPTX, or plain text formats. To guarantee strict adherence to academic rigor and prevent "
        "factual hallucinations, the RAG engine implements a five-stage processing pipeline:"
    ),
    (
        "1) Document Ingestion and Text Extraction: For PDF documents, PyMuPDF (fitz) is employed to extract raw text on a "
        "per-page basis, preserving page boundaries and stripping non-printable binary artifacts. For presentation slides, "
        "python-pptx parses slide hierarchies, extracting title placeholders, body bullet shapes, and speaker notes. Each extracted "
        "unit is bound to a document metadata header containing document ID, original filename, total pages, and timestamp."
    ),
    (
        "2) Semantic Sliding-Window Chunking: Extracted text is segmented using a character-level sliding-window chunker with "
        "window length $W_c = 500$ characters and stride overlap $O_c = 50$ characters. Overlap ensures that syntactic phrases "
        "and mathematical equations spanning window boundaries are not bisected. Crucially, each chunk retains an immutable "
        "provenance tag recording its exact source page $p_i$:"
    ),
    (
        "\\begin{equation}\n"
        "\\text{Chunk}_i = \\left( \\text{text}_i, \\; p_i, \\; \\text{doc\\_id} \\right) \\quad \\text{where} \\quad |\\text{text}_i| \\le W_c\n"
        "\\end{equation}"
    ),
    (
        "3) Vector Representation and Cosine Indexing: To maintain high computational efficiency without mandating heavy GPU "
        "dependencies, the RAG engine utilizes a Term Frequency-Inverse Document Frequency (TF-IDF) sparse vectorizer paired with "
        "sublinear term frequency scaling and English stop-word filtering. Given a query $q$ and corpus of chunks $\\{\\text{Chunk}_1, "
        "\\dots, \\text{Chunk}_M\\}$, query vector $\\mathbf{v}_q$ and document chunk vectors $\\mathbf{v}_i$ are constructed in "
        "$\\mathbb{R}^V$, where $V$ is vocabulary size. Relevance is computed via cosine similarity:"
    ),
    (
        "\\begin{equation}\n"
        "\\text{Sim}(q, \\text{Chunk}_i) = \\frac{\\mathbf{v}_q \\cdot \\mathbf{v}_i}{\\|\\mathbf{v}_q\\|_2 \\; \\|\\mathbf{v}_i\\|_2} = \\frac{\\sum_{w \\in q \\cap i} \\text{tf-idf}(w, q) \\cdot \\text{tf-idf}(w, i)}{\\sqrt{\\sum_{w} \\text{tf-idf}(w, q)^2} \\sqrt{\\sum_{w} \\text{tf-idf}(w, i)^2}}\n"
        "\\end{equation}"
    ),
    (
        "4) Top-$K$ Retrieval and Grounded Prompt Construction: The engine ranks all chunks and selects the top-$K$ excerpts "
        "(default $K=3$) satisfying $\\text{Sim}(q, \\text{Chunk}_i) \\ge \\theta_{\\min}$ (default $\\theta_{\\min} = 0.05$). "
        "The retrieved passages are assembled into a grounded prompt context where each excerpt is explicitly labeled with its "
        "page provenance: '[Page $p_i$] text...'. The prompt enforces a strict negative constraint: 'You must answer the student's "
        "question using ONLY the provided excerpts. Every factual claim must be followed by its exact page citation. If the answer "
        "cannot be found in the text, state clearly that the document does not contain this information.' Algorithm 2 outlines "
        "this complete provenance-grounded pipeline."
    ),
    (
        "C. Automated Multimodal Educational Video Synthesis Pipeline\n"
        "In accordance with Mayer's Cognitive Theory of Multimedia Learning [20], EduGenius AI introduces an automated, multi-agent "
        "educational video generation pipeline. Rather than generating synthetic pixel hallucinations via black-box diffusion models, "
        "the pipeline employs a four-agent programmatic synthesis workflow depicted in Fig. 3:"
    ),
    (
        "1) Script Generator Agent: Receives the user's educational topic and desired target duration (e.g., 2–4 minutes). It invokes "
        "the LLM service to decompose the topic into a structured sequence of $N$ pedagogical scenes (typically $N \\in [3, 5]$). "
        "For each scene $\\sigma_j$, the agent outputs: (a) scene title, (b) visual diagram prompt and layout directives, and "
        "(c) verbatim spoken narration script optimized for acoustic delivery."
    ),
    (
        "2) Scene Visualizer Agent: Transforms the visual directives into high-resolution graphics (1280x720 or 1920x1080 frame buffers). "
        "The agent dynamically executes Matplotlib and Manim rendering routines to synthesize conceptual diagrams, data flowcharts, "
        "mathematical coordinate plots, and key summary cards. Clear typographic hierarchy, high-contrast dark backgrounds (#0E1117), "
        "and distinct color-coded semantic nodes are programmatically enforced to optimize visual legibility."
    ),
    (
        "3) Acoustic Narration Engine: Converts the narration text of each scene $\\sigma_j$ into a clean WAV audio stream using the "
        "offline pyttsx3 text-to-speech engine. The engine configures speech rate (default 160 words per minute) and voice pitch, "
        "generating individual audio files $\\mathcal{A}_j$. The duration $\\Delta t_j = \\text{dur}(\\mathcal{A}_j)$ is extracted via "
        "audio stream inspection to establish the exact temporal master clock for that scene."
    ),
    (
        "4) FFmpeg Video Composer: The composer binds visual frame $\\mathcal{V}_j$ and acoustic file $\\mathcal{A}_j$. It invokes FFmpeg "
        "via a controlled subprocess, utilizing the `loop` filter on image inputs, padding silent audio margins by 0.5 seconds to "
        "prevent abrupt phoneme clipping, and muxing streams via the H.264 video codec and AAC audio codec:"
    ),
    (
        "\\begin{equation}\n"
        "\\text{FFmpeg Command:} \\;\\; \\texttt{ffmpeg -y -loop 1 -i scene\\_j.png -i scene\\_j.wav -c:v libx264 -tune stillimage -c:a aac -b:a 192k -pix\\_fmt yuv420p -shortest out\\_j.mp4}\n"
        "\\end{equation}"
    ),
    (
        "Finally, the individual scene videos $\\{\\text{out}_1, \\dots, \\text{out}_N\\}$ are concatenated into a cohesive master MP4 "
        "video via FFmpeg's `concat` demuxer protocol. If FFmpeg is temporarily uninstalled, the composer features an automated fallback "
        "to moviepy and animated GIF synthesis, ensuring zero fatal crashes. Algorithm 3 formalizes this multi-agent video synthesis pipeline."
    ),
    (
        "D. Sandboxed Multi-Language Programming Lab (Python, C, Java)\n"
        "To provide constructivist programming education without compromising host server security, EduGenius AI implements a secure, "
        "isolated multi-language execution laboratory supporting Python 3.13, C (GCC), and Java (OpenJDK). The engine enforces a "
        "four-layer defense-in-depth sandbox model:"
    ),
    (
        "1) Ephemeral Workspace Isolation: When a student submits source code, the engine generates an isolated temporary directory "
        "using Python's `tempfile.TemporaryDirectory()`. Source files are written with language-specific naming conventions (`solution.py`, "
        "`solution.c`, `Main.java`). Upon execution completion or exception handling, the entire directory is deleted via an unconditional "
        "`shutil.rmtree()` hook inside a `finally` block, leaving zero persistent disk artifacts."
    ),
    (
        "2) Subprocess Spawning with Detached Process Groups: Code is never evaluated in-process via hazardous primitives such as "
        "`eval()` or `exec()`. Instead, `subprocess.Popen` is invoked with dedicated OS execution flags (`start_new_session=True` on POSIX, "
        "`CREATE_NEW_PROCESS_GROUP` on Windows). This ensures that child processes cannot inherit parent server socket handles or signal "
        "handlers."
    ),
    (
        "3) Strict CPU Execution Timeouts: Subprocess execution is bound to a strict wall-clock timeout $T_{\\max} = 5.0\\,\\text{seconds}$. "
        "If a student's code contains an infinite loop (e.g., `while(1) {}` or unbounded recursion), `subprocess.TimeoutExpired` is raised, "
        "triggering an immediate process tree termination sequence (`process.kill()` followed by exit status harvesting). The system "
        "captures this state and returns a friendly educational diagnostic: 'Execution Timed Out: Maximum allowed runtime (5.0s) exceeded. "
        "Please check your loop termination conditions.'"
    ),
    (
        "4) Multi-Compiler Compilation and Error Trapping: For C programs, the engine invokes `gcc -O2 -Wall solution.c -o solution.exe` "
        "with a 5-second compilation timeout. If compilation fails, the stderr stream is parsed to extract line-numbered compiler syntax "
        "errors. For Java, `javac Main.java` compiles bytecode, followed by `java -Xmx256m Main` with memory caps. If gcc or javac are not "
        "installed on the host machine, the engine intercepts the `FileNotFoundError` and returns an actionable notice without crashing."
    ),
    (
        "5) Static AST and Heuristic Code Explainer: In addition to dynamic execution, the CodingEngine incorporates a static code "
        "analyzer. For Python, it parses the code into an Abstract Syntax Tree (AST) using Python's native `ast` module, extracting function "
        "signatures, recursive calls, loop nesting depth, and variable assignments. For C and Java, regular-expression tokenizers analyze "
        "control flow. The explainer synthesizes an intuitive breakdown explaining what the code accomplishes, its theoretical time complexity "
        "$\\mathcal{O}(f(n))$, space complexity, and specific code quality recommendations."
    ),
    (
        "E. Intelligent Doubt Solver and Knowledge Mind Map Synthesis\n"
        "The AI Doubt Solver module allows students to submit open-ended conceptual questions or error traces. The engine performs semantic "
        "matching against known domain patterns, breaking solutions into four structured phases: (1) Core Concept Identification, "
        "(2) Step-by-Step Resolution, (3) Common Misconceptions, and (4) Verification Practice Problem. Concurrently, the Mind Map Generator "
        "synthesizes hierarchical knowledge graphs from any topic. It prompts the LLM to output a clean Mermaid.js diagram (`graph TD`), "
        "which Streamlit renders as an interactive, collapsible topological graph, enabling visual learners to grasp ontological relationships "
        "between parent and child concepts."
    ),
    (
        "F. Dynamic Assessment Generation and Personalized Learning Path Adaptation\n"
        "To provide continuous formative assessment, the QuestionGenerator dynamically generates multiple-choice quizzes from course "
        "topics. Each question is synthesized with: question stem, four distinct options, correct option index, and detailed explanation "
        "for why distractors are incorrect. When a student completes an assessment, the QuizAttempt record stores total score, completion "
        "time, and question-level responses. Student mastery is tracked using an Exponential Moving Average (EMA) update rule:"
    ),
    (
        "\\begin{equation}\n"
        "M_{u, c}^{(t)} = \\alpha \\cdot S_{u, c}^{(t)} + (1 - \\alpha) \\cdot M_{u, c}^{(t-1)}\n"
        "\\end{equation}"
    ),
    (
        "Where $S_{u, c}^{(t)} \\in [0, 1]$ is the normalized score on the latest attempt, and $\\alpha = 0.3$ is the learning update rate. "
        "The RecommendationEngine utilizes these mastery scores to compute a deficiency index $\\delta_{u, c} = 1.0 - M_{u, c}$. Concepts "
        "exhibiting highest deficiency are prioritized in the student's dynamic learning path, surfacing prerequisite lessons and remedial "
        "practice questions."
    )
]

print("Sections IV, V defined successfully!")
