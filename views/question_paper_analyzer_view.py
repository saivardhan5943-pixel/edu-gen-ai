"""
EduGenius AI - Previous Question Paper Analyzer View
Upload multiple examination papers (PDF, DOCX, Images) to extract questions,
compute deterministic topic frequencies, detect repeated questions, and generate
personalized revision schedules and full mock exams.
"""

import streamlit as st
import json
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

from utils.helpers import render_page_header
from utils.file_manager import FileManager
from document_engine.document_processor import DocumentProcessor
from ai_engine.question_paper_analyzer import QuestionPaperAnalyzer
from database.database import get_db
from database.models import QuestionPaperAnalysis


SAMPLE_PAPERS = {
    "Python": [
        {
            "filename": "Python_EndSem_2022.txt",
            "text": """University Examination 2022 - Programming in Python
Time: 3 Hours | Max Marks: 70
Part A (Answer all questions - 2 Marks each)
1. What is the difference between mutable and immutable data types in Python? [2 Marks]
2. Define list comprehension with a simple syntax example. [2 Marks]
3. What is the role of the self parameter in Python class methods? [2 Marks]
4. Differentiate between break and continue statements in loops. [2 Marks]
5. How is memory managed in Python? What is the role of garbage collection? [2 Marks]

Part B (Answer any 5 questions - 10 Marks each)
6. Write a Python program to perform Binary Search on a sorted list. Analyze its time complexity. [10 Marks]
7. Explain inheritance in Python with code examples demonstrating Single and Multiple inheritance. [10 Marks]
8. Describe exception handling in Python using try, except, else, and finally blocks with a file read example. [10 Marks]
9. Explain dictionary operations in Python: keys(), values(), items(), and get(). Write a program to count word frequencies. [10 Marks]
10. Write a recursive function to compute the Fibonacci sequence and explain how memoization optimizes it. [10 Marks]
11. Explain Python while and for loops with nested loop patterns. [10 Marks]"""
        },
        {
            "filename": "Python_EndSem_2023.txt",
            "text": """University Examination 2023 - Programming in Python
Time: 3 Hours | Max Marks: 70
Part A (Short Answer - 2 Marks each)
1. Explain list comprehension in Python with an example. [2 Marks]
2. What are Python functions and default argument values? [2 Marks]
3. Differentiate between lists and tuples in Python with examples. [2 Marks]
4. What is the difference between shallow copy and deep copy? [2 Marks]
5. Explain the purpose of __init__ method in Python OOP. [2 Marks]

Part B (Long Answer - 10 Marks each)
6. Explain Object-Oriented Programming principles in Python with class definitions and method overriding. [10 Marks]
7. Write a Python program to implement binary search on a list of integers. [10 Marks]
8. Discuss file handling modes in Python (r, w, a, r+). Write a program to copy text from one file to another. [10 Marks]
9. What are lambda functions? How are map, filter, and reduce used with lambda in Python? [10 Marks]
10. Write a Python program to find whether a number is prime using loops and functions. [10 Marks]
11. Explain dictionary data structure and write a program to invert keys and values. [10 Marks]"""
        },
        {
            "filename": "Python_EndSem_2024.txt",
            "text": """University Examination 2024 - Programming in Python
Time: 3 Hours | Max Marks: 70
Part A (Compulsory - 2 Marks each)
1. What is the difference between a list and a tuple in Python? [2 Marks]
2. Define recursion and explain stack overflow condition. [2 Marks]
3. What is the role of self in class definitions? [2 Marks]
4. Write syntax for file opening using the with statement. [2 Marks]
5. How does a dictionary store key-value pairs internally? [2 Marks]

Part B (10 Marks each)
6. Implement Binary Search algorithm in Python and prove its O(log n) efficiency. [10 Marks]
7. Explain inheritance and polymorphism in Python with real-world class diagrams and code. [10 Marks]
8. Write a Python program to demonstrate exception handling with multiple except blocks. [10 Marks]
9. Explain loops in Python. Write a program to print Pascal's Triangle using nested loops. [10 Marks]
10. Discuss functions, variable scope (local vs global), and closures in Python with examples. [10 Marks]
11. Explain file operations and write a program to count lines, words, and characters in a file. [10 Marks]"""
        }
    ]
}


def render_question_paper_analyzer_view():
    """Render the Previous Question Paper Analyzer dashboard."""
    render_page_header(
        "Previous Question Paper Analyzer",
        "Upload past examination papers to discover recurring questions, topic weightage, and high-yield revision plans.",
        "📊"
    )

    user_id = st.session_state.get("user", {}).get("id", 1)
    analyzer = QuestionPaperAnalyzer()

    # Domain Selector & Upload Section
    col_domain, col_sample = st.columns([2, 1])

    with col_domain:
        subject_domain = st.selectbox(
            "Target Subject / Curriculum Domain:",
            ["Python", "C", "Java", "Data Structures & Algorithms"],
            index=0
        )

    with col_sample:
        st.write("")
        st.write("")
        load_sample = st.button("🧪 Load Sample Exam Papers (2022-2024)", use_container_width=True)

    # Multi-file uploader
    uploaded_files = st.file_uploader(
        "Upload Past Question Papers (PDF, DOCX, TXT, Images):",
        type=["pdf", "docx", "doc", "txt", "png", "jpg", "jpeg"],
        accept_multiple_files=True
    )

    if load_sample:
        st.session_state.uploaded_papers_data = SAMPLE_PAPERS.get("Python", [])
        st.success("Loaded 3 Historical Python University Examination Papers (2022, 2023, 2024)!")

    # Ingest uploaded files
    if uploaded_files:
        papers_data = []
        for uf in uploaded_files:
            ok, p, _ = FileManager.save_uploaded_file(uf)
            if ok:
                doc_info = DocumentProcessor.process_file(p)
                papers_data.append({
                    "filename": uf.name,
                    "text": doc_info["full_text"],
                    "page_count": doc_info["page_count"]
                })
        if papers_data:
            st.session_state.uploaded_papers_data = papers_data
            st.success(f"Successfully processed {len(papers_data)} examination paper(s)!")

    # Check if papers are loaded
    if "uploaded_papers_data" not in st.session_state or not st.session_state.uploaded_papers_data:
        st.info("👆 Please upload one or more past question papers above, or click **Load Sample Exam Papers** to explore instant analytics.")
        return

    papers_data = st.session_state.uploaded_papers_data

    # Launch Analysis Button
    if st.button("🚀 Analyze Question Papers & Generate Strategy", type="primary", use_container_width=True):
        with st.spinner(f"Parsing questions, computing topic distributions, and detecting repetition across {len(papers_data)} papers..."):
            analysis = analyzer.analyze_papers(papers_data, subject_domain=subject_domain)
            st.session_state.latest_paper_analysis = analysis

            # Persist to database
            with get_db() as db:
                db_record = QuestionPaperAnalysis(
                    user_id=user_id,
                    subject=subject_domain,
                    paper_filenames_json=json.dumps(analysis["papers_analyzed"]),
                    total_questions=analysis["total_questions"],
                    topic_distribution_json=json.dumps(analysis["topic_distribution"]),
                    repeated_questions_json=json.dumps(analysis["repeated_questions"]),
                    repeated_concepts_json=json.dumps(analysis["repeated_concepts"]),
                    difficulty_distribution_json=json.dumps(analysis["difficulty_distribution"]),
                    question_types_json=json.dumps(analysis["question_types_distribution"]),
                    preparation_plan_json=json.dumps(analysis["preparation_plan"])
                )
                db.add(db_record)
                db.flush()

            st.success("Analysis complete! All statistics computed deterministically from uploaded papers.")

    # Display Analysis Dashboard
    if "latest_paper_analysis" in st.session_state:
        data = st.session_state.latest_paper_analysis

        st.write("---")
        st.subheader("📈 Examination Paper Intelligence Dashboard")

        # KPI Summary Cards
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.metric("Exam Papers Analyzed", data["total_papers"], f"{len(data['papers_analyzed'])} source files")
        with k2:
            st.metric("Total Questions Extracted", data["total_questions"], "Segmented & Classified")
        with k3:
            st.metric("Curricular Topics Mapped", len(data["topic_distribution"]), "Taxonomy Aligned")
        with k4:
            st.metric("Repeated Question Groups", len(data["repeated_questions"]), "High Yield / Pattern Match")

        # Interactive Analysis Tabs
        t_dist, t_rep, t_trend, t_plan, t_mock = st.tabs([
            "📊 Topic & Marks Breakdown",
            "🔁 Repeated Questions & Concepts",
            "📈 Multi-Paper Trends",
            "🗓️ Personalized 7-Day Plan",
            "📝 Mock Exam & Model Questions"
        ])

        # TAB 1: Topic & Marks Breakdown
        with t_dist:
            col_chart1, col_chart2 = st.columns(2)

            # Topic Question Count Bar Chart
            td_df = data["topic_distribution"]
            if td_df:
                fig_bar = px.bar(
                    td_df,
                    x="question_count",
                    y="topic",
                    orientation="h",
                    title="Question Count by Curricular Topic",
                    labels={"question_count": "Number of Questions", "topic": "Topic"},
                    color="question_count",
                    color_continuous_scale="Viridis"
                )
                fig_bar.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=10, r=10, t=40, b=10), height=380)
                col_chart1.plotly_chart(fig_bar, use_container_width=True)

                # Marks Weightage Pie Chart
                fig_pie = px.pie(
                    td_df,
                    names="topic",
                    values="total_marks",
                    title="Estimated Marks Allocation Across Papers (%)",
                    hole=0.4
                )
                fig_pie.update_layout(margin=dict(l=10, r=10, t=40, b=10), height=380)
                col_chart2.plotly_chart(fig_pie, use_container_width=True)

            # Detailed Topic Distribution Table
            st.markdown("#### 📋 Detailed Topic Weightage Table")
            st.dataframe(
                [
                    {
                        "Topic": t["topic"],
                        "Total Questions": t["question_count"],
                        "Total Marks": t["total_marks"],
                        "Question Share (%)": f"{t['question_percentage']}%",
                        "Marks Share (%)": f"{t['marks_percentage']}%",
                        "Preparation Priority": t["priority"]
                    }
                    for t in td_df
                ],
                use_container_width=True
            )

            # Difficulty and Question Type Breakdown
            col_d, col_t = st.columns(2)
            with col_d:
                diff_data = data.get("difficulty_distribution", {})
                fig_diff = px.bar(
                    x=list(diff_data.keys()),
                    y=list(diff_data.values()),
                    title="Question Difficulty Distribution",
                    labels={"x": "Cognitive Level", "y": "Question Count"},
                    color=list(diff_data.keys()),
                    color_discrete_map={"Easy": "#10b981", "Medium": "#f59e0b", "Hard": "#ef4444"}
                )
                fig_diff.update_layout(height=280, showlegend=False)
                st.plotly_chart(fig_diff, use_container_width=True)

            with col_t:
                type_data = data.get("question_types_distribution", {})
                fig_type = px.pie(
                    names=list(type_data.keys()),
                    values=list(type_data.values()),
                    title="Question Format Types",
                    hole=0.3
                )
                fig_type.update_layout(height=280)
                st.plotly_chart(fig_type, use_container_width=True)

        # TAB 2: Repeated Questions & Concepts
        with t_rep:
            st.markdown("#### 🔁 Frequently Repeated Examination Questions")
            rep_qs = data.get("repeated_questions", [])

            if not rep_qs:
                st.info("No direct duplicate questions detected across the uploaded papers. Review topic weightage above.")
            else:
                for idx, rq in enumerate(rep_qs):
                    with st.expander(f"⭐ Repeated {rq['repetition_count']}x — {rq['canonical_question'][:85]}...", expanded=(idx < 2)):
                        st.markdown(f"**Canonical Question:** {rq['canonical_question']}")
                        st.markdown(f"**Appeared In Papers:** `{', '.join(rq['papers_appeared'])}`")
                        st.markdown(f"**Average Marks:** `{rq['marks_average']} Marks`")
                        st.markdown("**Historical Variations Recorded:**")
                        for v in rq["variants"]:
                            st.caption(f"- {v}")

            st.write("---")
            st.markdown("#### 🔑 High-Frequency Technical Concepts & Keywords")
            concepts = data.get("repeated_concepts", [])
            cols_c = st.columns(4)
            for idx, c in enumerate(concepts):
                with cols_c[idx % 4]:
                    st.markdown(f"""
                    <div style="background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.3); border-radius: 8px; padding: 10px; margin-bottom: 8px; text-align: center;">
                        <div style="font-weight: 700; color: #38bdf8;">{c['concept']}</div>
                        <div style="font-size: 0.75rem; color: #94a3b8;">Frequency: {c['frequency']} mentions</div>
                    </div>
                    """, unsafe_allow_html=True)

        # TAB 3: Multi-Paper Trends
        with t_trend:
            st.markdown("#### 📈 Topic Progression Across Examination Papers")
            trends = data.get("paper_trends", [])
            for tr in trends:
                with st.expander(f"{tr['trend_status']} — {tr['topic']}"):
                    st.write(tr["occurrences_per_paper"])

        # TAB 4: Personalized 7-Day Plan
        with t_plan:
            st.markdown("#### 🗓️ Personalized High-Yield Revision Schedule")
            plan_obj = data.get("preparation_plan", {})
            st.markdown(plan_obj.get("dossier_markdown", "No dossier generated."))

        # TAB 5: Mock Exam & Model Questions
        with t_mock:
            st.markdown("#### 📝 Balanced Mock Examination Paper")
            plan_obj = data.get("preparation_plan", {})
            dossier_txt = plan_obj.get("dossier_markdown", "")

            st.download_button(
                "📥 Download Complete Exam Strategy & Mock Paper (.md)",
                data=dossier_txt,
                file_name=f"EduGenius_{subject_domain}_Exam_Prep_Dossier.md",
                mime="text/markdown",
                use_container_width=True
            )
            st.markdown(dossier_txt)
