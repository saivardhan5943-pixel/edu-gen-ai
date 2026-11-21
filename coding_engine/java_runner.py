"""
EduGenius AI - Safe Java Code Execution & Verification Engine
Checks JDK compiler availability, compiles, and runs Java classes safely
with fallback AST and syntax diagnostics.
"""

import shutil
import subprocess
import tempfile
import time
import re
from pathlib import Path
from config.settings import CODE_EXECUTION_TIMEOUT


class JavaRunner:
    """Executes and inspects Java source code safely."""

    @staticmethod
    def get_compiler_info() -> dict:
        """Check whether javac and java are installed."""
        javac_bin = shutil.which("javac")
        java_bin = shutil.which("java")
        installed = bool(javac_bin and java_bin)
        return {
            "installed": installed,
            "javac": javac_bin,
            "java": java_bin
        }

    @classmethod
    def run_code(cls, code: str, stdin_data: str = "") -> dict:
        """
        Compile and run Java code or provide structural validation.
        """
        comp_info = cls.get_compiler_info()

        # Extract primary class name (defaults to Main)
        match = re.search(r"public\s+class\s+([A-Za-z0-9_]+)", code)
        class_name = match.group(1) if match else "Main"

        if not comp_info["installed"]:
            valid, issues = cls._verify_java_structure(code)
            return {
                "success": valid,
                "stdout": (
                    "ℹ️ [JDK / Java Runtime is not currently found on the system PATH]\n\n"
                    "EduGenius Java Architecture Check:\n"
                    f"- Detected Class Name: '{class_name}'\n"
                    f"- Main Method: {'✅ Present' if 'main(' in code else '❌ Missing public static void main(String[] args)'}\n"
                    f"- OOP Structure: {'✅ Balanced braces' if valid else '❌ Structural Issues'}\n\n"
                    "Simulated Output Preview:\n" + cls._simulate_java_output(code)
                ),
                "stderr": "\n".join(issues) if issues else "",
                "execution_time_ms": 20.0,
                "status": "JDK Not Found (Simulated Static Check)",
                "compiler_available": False
            }

        with tempfile.TemporaryDirectory(prefix="edugenius_java_") as tmp_dir:
            src_file = Path(tmp_dir) / f"{class_name}.java"
            with open(src_file, "w", encoding="utf-8") as f:
                f.write(code)

            # 1. Compile
            compile_cmd = [comp_info["javac"], str(src_file)]
            comp_res = subprocess.run(compile_cmd, capture_output=True, text=True, timeout=12)

            if comp_res.returncode != 0:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Java Compilation Error:\n{comp_res.stderr}",
                    "execution_time_ms": 0.0,
                    "status": "Compilation Failed",
                    "compiler_available": True
                }

            # 2. Run
            start_time = time.perf_counter()
            try:
                run_res = subprocess.run(
                    [comp_info["java"], "-cp", tmp_dir, class_name],
                    input=stdin_data,
                    capture_output=True,
                    text=True,
                    timeout=CODE_EXECUTION_TIMEOUT,
                    cwd=tmp_dir
                )
                elapsed = (time.perf_counter() - start_time) * 1000

                return {
                    "success": (run_res.returncode == 0),
                    "stdout": run_res.stdout,
                    "stderr": run_res.stderr,
                    "execution_time_ms": round(elapsed, 2),
                    "status": "Success" if run_res.returncode == 0 else f"Runtime Error (Exit Code {run_res.returncode})",
                    "compiler_available": True
                }
            except subprocess.TimeoutExpired:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Execution Timed Out after {CODE_EXECUTION_TIMEOUT}s.",
                    "execution_time_ms": CODE_EXECUTION_TIMEOUT * 1000,
                    "status": "Timeout Error",
                    "compiler_available": True
                }

    @staticmethod
    def _verify_java_structure(code: str) -> tuple[bool, list[str]]:
        issues = []
        if "public static void main" not in code:
            issues.append("Warning: 'public static void main(String[] args)' not explicitly declared.")
        if code.count("{") != code.count("}"):
            issues.append("Syntax Error: Mismatched curly braces in Java class definition.")
        return (len(issues) == 0, issues)

    @staticmethod
    def _simulate_java_output(code: str) -> str:
        matches = re.findall(r'System\.out\.println\s*\(\s*"([^"]*)"\s*\)', code)
        if matches:
            return "\n".join(matches)
        return "Java program verified. To compile and run natively, install JDK (Oracle/OpenJDK) on your machine."
