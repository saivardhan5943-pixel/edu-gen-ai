"""
EduGenius AI - Programming Learning Lab View
Interactive code execution, line-by-line explanation, error diagnostics,
and debugging challenges for Python, C, and Java in safe sandboxes.
"""

import streamlit as st
from utils.helpers import render_page_header
from coding_engine.python_runner import PythonRunner
from coding_engine.c_runner import CRunner
from coding_engine.java_runner import JavaRunner
from coding_engine.code_explainer import CodeExplainer
from auth.authentication import AuthService


# Curated starter challenges & templates
SAMPLE_CODE = {
    "Python": """# Python Demonstration: Binary Search Algorithm
def binary_search(arr, target):
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1

numbers = [11, 22, 33, 44, 55, 66, 77, 88, 99]
target = 55
result = binary_search(numbers, target)
print(f"Target {target} found at array index: {result}")
""",
    "C": """#include <stdio.h>

// C Demonstration: Pointer Memory Architecture
void swap(int *a, int *b) {
    int temp = *a;
    *a = *b;
    *b = temp;
}

int main() {
    int x = 10, y = 20;
    printf("Before swap: x = %d, y = %d\\n", x, y);
    swap(&x, &y);
    printf("After swap:  x = %d, y = %d\\n", x, y);
    return 0;
}
""",
    "Java": """public class Main {
    // Java Demonstration: Object-Oriented Polymorphism
    static abstract class Shape {
        abstract double area();
    }

    static class Circle extends Shape {
        double radius;
        Circle(double r) { this.radius = r; }
        double area() { return Math.PI * radius * radius; }
    }

    public static void main(String[] args) {
        Shape c = new Circle(5.0);
        System.out.printf("Circle Area: %.2f%n", c.area());
    }
}
"""
}


def render_coding_lab_view():
    """Render the Programming Learning Lab."""
    render_page_header("Programming Learning Lab", "Execute, inspect, and auto-explain code across Python, C, and Java.", "💻")

    user_id = st.session_state.get("user", {}).get("id", 1)
    explainer = CodeExplainer()

    # Pre-filled language if redirected from courses
    prefill_lang = st.session_state.pop("code_editor_lang", None)
    prefill_code = st.session_state.pop("code_editor_prefill", None)

    col_lang, col_status = st.columns([2, 1])

    with col_lang:
        languages = ["Python", "C", "Java"]
        initial_lang_idx = languages.index(prefill_lang) if prefill_lang in languages else 0
        lang = st.selectbox("Select Programming Language:", languages, index=initial_lang_idx)

    with col_status:
        st.write("")
        st.write("")
        # Compiler Availability Badges
        if lang == "Python":
            st.markdown('<div class="stat-badge" style="display: block; text-align: center;">🟢 Python 3.13 Runtime Active</div>', unsafe_allow_html=True)
        elif lang == "C":
            c_info = CRunner.get_compiler_info()
            if c_info["installed"]:
                st.markdown(f'<div class="stat-badge" style="display: block; text-align: center;">🟢 {c_info["compiler"].upper()} Active</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="pill-improving" style="display: block; text-align: center;">🟡 GCC Static Check Active</div>', unsafe_allow_html=True)
        else: # Java
            j_info = JavaRunner.get_compiler_info()
            if j_info["installed"]:
                st.markdown('<div class="stat-badge" style="display: block; text-align: center;">🟢 JDK Active</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="pill-improving" style="display: block; text-align: center;">🟡 JDK Static Check Active</div>', unsafe_allow_html=True)

    # Code Editor Area
    initial_code = prefill_code or SAMPLE_CODE[lang]
    code_content = st.text_area(
        f"Source Code Editor ({lang}):",
        value=initial_code,
        height=320,
        help="Type or paste your code here."
    )

    stdin_input = st.text_input("Standard Input (stdin):", placeholder="Optional input passed to program...")

    # Action Buttons
    b_run, b_explain, b_fix = st.columns(3)

    run_clicked = False
    explain_clicked = False
    fix_clicked = False

    with b_run:
        run_clicked = st.button("▶️ Run Program", type="primary", use_container_width=True)
    with b_explain:
        explain_clicked = st.button("📖 Explain Line-by-Line", use_container_width=True)
    with b_fix:
        fix_clicked = st.button("🛠️ Diagnose & Fix Errors", use_container_width=True)

    # 1. RUN EXECUTION
    if run_clicked:
        with st.spinner(f"Executing {lang} code in isolated sandbox..."):
            if lang == "Python":
                res = PythonRunner.run_code(code_content, stdin_data=stdin_input)
            elif lang == "C":
                res = CRunner.run_code(code_content, stdin_data=stdin_input)
            else: # Java
                res = JavaRunner.run_code(code_content, stdin_data=stdin_input)

            st.session_state.latest_code_run_res = res
            AuthService.award_points(user_id, 20, f"Executed {lang} code in lab")

    # Display Execution Output
    if "latest_code_run_res" in st.session_state:
        res = st.session_state.latest_code_run_res
        st.write("")
        st.markdown(f"#### 🖥️ Console Output ({res['status']} • {res['execution_time_ms']}ms)")

        if res["stdout"]:
            st.markdown(f"""
            <div style="background: #020617; border: 1px solid #1e293b; border-radius: 8px; padding: 14px; font-family: monospace; color: #4ade80; white-space: pre-wrap;">
{res['stdout']}
            </div>
            """, unsafe_allow_html=True)

        if res["stderr"]:
            st.markdown(f"""
            <div style="background: #1e1b2e; border: 1px solid #dc2626; border-radius: 8px; padding: 14px; font-family: monospace; color: #f87171; white-space: pre-wrap; margin-top: 8px;">
{res['stderr']}
            </div>
            """, unsafe_allow_html=True)

    # 2. EXPLAIN LINE BY LINE
    if explain_clicked:
        with st.spinner("Analyzing code architecture and asymptotic complexity..."):
            exp_res = explainer.explain_code(code_content, language=lang)
            st.session_state.latest_explanation = exp_res

    if "latest_explanation" in st.session_state:
        st.write("")
        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">AI CODE ANALYSIS</span>
            <h3 style="margin: 8px 0;">Line-by-Line Pedagogical Breakdown</h3>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(st.session_state.latest_explanation["explanation"])

    # 3. DIAGNOSE & AUTO-FIX
    if fix_clicked:
        error_context = ""
        if "latest_code_run_res" in st.session_state:
            error_context = st.session_state.latest_code_run_res.get("stderr", "")

        with st.spinner("Diagnosing bugs and deriving code repair..."):
            diag_res = explainer.diagnose_and_fix_error(code_content, error_context or "General defensive review", language=lang)
            st.session_state.latest_diagnosis = diag_res

    if "latest_diagnosis" in st.session_state:
        st.write("")
        st.markdown(f"""
        <div class="edu-card">
            <span class="stat-badge">ERROR DIAGNOSIS & REPAIR</span>
            <h3 style="margin: 8px 0;">Automated Bug Fix & Recommendation</h3>
        </div>
        """, unsafe_allow_html=True)
        st.markdown(st.session_state.latest_diagnosis["diagnosis"])
