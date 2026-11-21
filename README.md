# EduGenius AI – Intelligent Personalized Learning & AI Video Generation Platform

> **A Next-Generation Academic Learning Management System & Automated Educational Video Production Suite.**

EduGenius AI is a comprehensive, production-grade educational platform built natively in **Python 3.11+**, **Streamlit**, **SQLAlchemy**, and **FFmpeg**. It empowers students and educators to master complex concepts through conversational AI tutoring, automated educational video generation, document RAG analysis with exact citations, isolated coding sandboxes for Python, C, and Java, adaptive diagnostic quizzes, gamified learning roadmaps, past question paper intelligence, handwritten notes digitization, and fine-grained video segment revision.

---

## 🌟 Key Platform Highlights

1. **🎬 Automated AI Video Generator & Smart Segment Revision:**
   - Real, working **9-step video synthesis pipeline**:
     $$\text{Topic Input} \longrightarrow \text{LLM Script} \longrightarrow \text{Scene Breakdown} \longrightarrow \text{Visual Diagrams \& Slides} \longrightarrow \text{TTS Narration} \longrightarrow \text{Subtitle (.srt) Gen} \longrightarrow \text{FFmpeg MP4 Assembly}$$
   - Produces genuine, browser-playable **H.264 / AAC MP4** videos with embedded Matplotlib/Pillow diagrams and synchronized narration.
   - **Smart Video Revision:** Extract, slice, and transcribe exact video intervals (`00:05:00` - `00:12:00`) via FFmpeg, synthesize segment-grounded summaries, interactive Q&A, and segment-restricted quizzes.

2. **🤖 Multi-Tier LLM + RAG AI Personal Tutor & Complete Curriculum:**
   - **909 Structured Curriculum Lessons:**
     - **Java:** 20 Modules • 325 Lessons (Fundamentals to Concurrency, JDBC, and JVM Internals).
     - **C Programming:** 19 Modules • 264 Lessons (Compilers, Memory Architecture, Pointers, Structs, Dynamic Memory, and Data Structures).
     - **Python:** 23 Modules • 320 Lessons (Core Syntax to OOP, Asyncio, Algorithms, Testing, Web APIs, and Capstone Projects).
   - **15-Point Structured Learning Experience for Every Lesson:**
     1. Lesson Title, 2. Learning Objectives, 3. Concept Explanation, 4. Beginner-Friendly Analogy, 5. Detailed Technical Architecture, 6. Real-World Analogy, 7. Formal Syntax, 8. Runnable Code Example, 9. Line-by-Line Breakdown, 10. Expected Terminal Output, 11. Common Mistakes & Pitfalls, 12. Practical Exercises, 13. Architectural Challenge, 14. Interactive Diagnostic Quiz, 15. Real-Time Lesson Completion & XP Tracking.
   - **Multi-Tier AI Tutoring:** Explanations dynamically tailored across **Beginner**, **Intermediate**, and **Advanced** modes with direct question-answering grounded in the selected lesson.

3. **📊 Previous Question Paper Analyzer:**
   - Multi-year exam paper ingestion (PDF, DOCX, TXT, scanned images).
   - Deterministic topic frequency mapping, marks distribution, and question classification across Python, C, Java, and Data Structures.
   - Repeated question & concept detection with Jaccard-token similarity.
   - Interactive Plotly analytics, prioritized 7-day revision roadmaps, and balanced mock exam paper generators.

4. **✍️ Handwritten Notes Intelligence:**
   - Ingestion of handwritten notes, lecture scribbles, and scanned PDF documents.
   - Computer Vision pre-processing pipeline (grayscale, contrast boost, adaptive binarization, edge sharpening).
   - Multi-provider OCR engine (Gemini Vision, OpenAI GPT-4o Vision, Tesseract, heuristic OCR).
   - Side-by-side interactive text review and correction editor.
   - Automatic generation of structured Digital Study Packs (Clean Revision Notes, Summaries, Flashcards, Practice MCQs).
   - Direct 1-click indexing into the RAG vector engine and AI Tutor.

5. **🎯 Segment-Based Quiz Studio & Assessments:**
   - Generates multi-type quizzes (MCQ, True/False, Short Answer, Long Answer, Code, Conceptual) strictly grounded on selected video segments.
   - Automated grading, accuracy percentage, weak-area diagnostic radar, and targeted revision recommendations.

6. **🗺️ Personalized Learning Path & Recommendations:**
   - Canonical 14-module curriculum for Python, plus C and Java skill trees.
   - Dynamic recommendation engine that prioritizes remedial reinforcement of weak topics before unlocking sequential modules.

7. **🏆 Gamification & Official Certificates:**
   - Daily study streaks, XP points, tiered rank levels (Levels 1–10).
   - Unlocked academic badges (e.g., *Curious Scholar*, *Quiz Master*, *Code Pioneer*, *AI Director*).
   - Generates verifiable, formatted **Certificates of Completion** with unique verification IDs.

8. **👩‍🏫 Teacher & Administrator Control Center:**
   - Author new courses, modules, and lessons.
   - Publish manual or AI-generated quizzes.
   - Class-wide difficulty heatmaps identifying topics with low student accuracy.
   - Roster monitoring and student performance analytics.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph UI ["User Interface Layer (Streamlit 1.35+)"]
        NAV["Sidebar Navigation (16 Sections)"]
        DASH["Student Dashboard & Analytics"]
        VID_UI["AI Video Generator Studio"]
        TUTOR_UI["AI Personal Tutor Chat"]
        LAB_UI["Python / C / Java Code Lab"]
        DOC_UI["Document RAG Explorer"]
        TEACH_UI["Teacher & Admin Center"]
    end

    subgraph CORE ["Educational Orchestration Engine"]
        LLM["LLM Orchestrator\n(Gemini / Groq / OpenAI / Offline Core)"]
        RAG["RAG Engine (TF-IDF & Page Chunking)"]
        TUT_ENG["Tutor Engine (Beginner/Int/Adv)"]
        Q_GEN["Question Generator & Evaluator"]
        REC_ENG["Adaptive Recommendation Engine"]
    end

    subgraph EXEC ["Execution & Media Engines"]
        V_COMP["Video Composer & Script Generator"]
        FFMPEG["FFmpeg Binary (imageio-ffmpeg)"]
        TTS["Narration Engine (gTTS & Acoustic Synth)"]
        PLOT["Matplotlib & Pillow Diagram Generator"]
        CODE_RUN["Isolated Code Sandboxes (Python, C, Java)"]
    end

    subgraph DATA ["Persistence Layer (SQLite + SQLAlchemy 2.0)"]
        DB[("edugenius.db\nUsers, Courses, Lessons, Quizzes,\nResults, Masteries, Videos, Notes")]
        FS["File Storage\nuploads/, generated_videos/, generated_notes/"]
    end

    UI --> CORE
    CORE --> EXEC
    CORE --> DATA
    EXEC --> FS
    DATA --> UI
```

---

## 💾 Database Architecture

The SQLite schema is orchestrated via **SQLAlchemy 2.0** with relational foreign key integrity:

| Table | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `users` | User credentials, roles, gamification | `id, username, email, password_hash, salt, role, total_points, current_streak, learning_level` |
| `courses` | Course definitions | `id, title, description, category, difficulty, icon, created_by` |
| `lessons` | Sequential course modules | `id, course_id, title, order, content, code_example, programming_language, duration_min` |
| `enrollments` | Student course tracking | `id, user_id, course_id, progress_pct, completed, enrolled_at` |
| `lesson_completions` | Proof of lesson study | `id, user_id, lesson_id, completed_at` |
| `documents` | Ingested study materials | `id, user_id, filename, file_path, file_type, page_count, extracted_text` |
| `generated_videos` | Video artifacts & scripts | `id, user_id, topic, language, duration_type, script_text, video_path, thumbnail_path` |
| `tutor_conversations`| Multi-turn chat sessions | `id, user_id, session_id, role, message, topic, mode, created_at` |
| `quizzes` | Assessment definitions | `id, title, topic, subject, difficulty, time_limit_min, total_questions` |
| `quiz_questions` | Individual exam questions | `id, quiz_id, question_text, question_type, options_json, correct_answer, explanation, points` |
| `quiz_results` | Student score submissions | `id, user_id, quiz_id, score, max_score, accuracy_pct, time_spent_sec, answers_json` |
| `topic_mastery` | Adaptive knowledge tracking | `id, user_id, subject, topic, mastery_score, attempts_count, correct_count, status` |
| `achievements` | Badges and gamification rewards | `id, code, title, description, icon, category, points_reward` |
| `user_achievements`| Awarded student badges | `id, user_id, achievement_id, earned_at` |
| `doubt_records` | Resolved student doubts | `id, user_id, subject, topic, question_text, image_path, solution_text, common_mistakes` |
| `generated_notes` | Exported revision materials | `id, user_id, title, topic, note_type, content, file_path` |
| `mind_map_records`| Concept hierarchy trees | `id, user_id, title, topic, nodes_edges_json, map_type` |
| `exam_plans` | Syllabus exam blueprints | `id, user_id, subject, syllabus_text, units_json, model_questions_json` |
| `question_paper_analyses` | Exam paper analysis records | `id, user_id, subject, academic_year, questions_json, topic_distribution_json, repeated_questions_json` |
| `handwritten_notes` | Recognized notes & study packs | `id, user_id, title, original_image_path, enhanced_image_path, recognized_text, study_pack_json` |
| `video_segment_revisions` | Video interval slice records | `id, user_id, video_id, start_time, end_time, segment_clip_path, transcript, summary, concepts_json` |
| `segment_quizzes` | Segment-grounded quiz assessments | `id, user_id, segment_revision_id, difficulty, questions_json, user_answers_json, score, accuracy_pct` |

---

## 🚀 Installation & Local Execution

### Prerequisites
- **Python 3.11** or later (tested and verified on **Python 3.13.15**).
- Windows, macOS, or Linux.
- An internet connection for package installation (system runs 100% offline once installed).

### Step 1: Clone or Navigate to the Project Directory
```powershell
cd c:\Users\Hp\Downloads\semai
```

### Step 2: Create and Activate a Virtual Environment (Recommended)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Required Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables (Optional)
Copy `.env.example` to `.env`:
```powershell
cp .env.example .env
```
*Note: If API keys are omitted, EduGenius AI operates seamlessly in **Smart Educational Heuristic Mode**.*

### Step 5: Run the Application
```powershell
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Automated Testing Instructions

Run the complete 30-test validation suite:
```powershell
python -m unittest discover tests
```
Or run the specialized test suites independently:
```powershell
# Core platform test suite (14 tests)
python -m unittest tests/test_core.py

# Faculty enhancement test suite (6 tests)
python -m unittest tests/test_enhancements.py

# Comprehensive curriculum test suite (6 tests)
python -m unittest tests/test_curriculum.py

# Exam Preparation and Teacher Dashboard test suite (4 tests)
python -m unittest tests/test_exam_prep_and_teacher.py
```
All 30 integration and unit tests validate password cryptography, database seeding, code runners, tutor dialogue, RAG citations, FFmpeg video generation, question paper analysis, OCR image preprocessing, video segment slicing, segment-grounded quizzes, the 909-lesson curriculum engine, and the 100-question exam preparation system.

---

## 👥 Default Demo Credentials

The platform is pre-seeded with 3 verified user accounts for testing:

| Role | Username | Password | Purpose |
| :--- | :--- | :--- | :--- |
| **Student** | `student` | `student123` | Active student profile with 350 XP, 4-day streak, and topic mastery history |
| **Teacher** | `teacher` | `teacher123` | Educator account with course builder and class performance monitoring |
| **Admin** | `admin` | `admin123` | System administrator with full access to usage telemetry and settings |

*(You can also register a new account on the fly or toggle between roles instantly in **Profile and Settings**).*

---

## 🔮 Future Enhancements
- WebAssembly (Wasm) in-browser compilers for zero-server client execution.
- Real-time voice duplex conversational tutoring with WebRTC.
- Canvas LMS and Moodle SCORM export integrations.
- Distributed GPU video generation clusters for 4K 60fps renders.
