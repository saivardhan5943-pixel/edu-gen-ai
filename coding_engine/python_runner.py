"""
EduGenius AI - Safe Python Code Execution Engine
Runs Python scripts inside isolated scratch directories with strict timeouts.
"""

import sys
import subprocess
import tempfile
import time
from pathlib import Path
from config.settings import CODE_EXECUTION_TIMEOUT


class PythonRunner:
    """Executes Python code in a safe, isolated environment."""

    @staticmethod
    def run_code(code: str, stdin_data: str = "") -> dict:
        """
        Execute Python code safely.
        Returns:
            {
                "success": bool,
                "stdout": str,
                "stderr": str,
                "execution_time_ms": float,
                "status": str
            }
        """
        with tempfile.TemporaryDirectory(prefix="edugenius_py_") as tmp_dir:
            file_path = Path(tmp_dir) / "solution.py"
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(code)

            start_time = time.perf_counter()
            try:
                # Use current python executable
                res = subprocess.run(
                    [sys.executable, str(file_path)],
                    input=stdin_data,
                    capture_output=True,
                    text=True,
                    timeout=CODE_EXECUTION_TIMEOUT,
                    cwd=tmp_dir
                )
                elapsed = (time.perf_counter() - start_time) * 1000

                return {
                    "success": (res.returncode == 0),
                    "stdout": res.stdout,
                    "stderr": res.stderr,
                    "execution_time_ms": round(elapsed, 2),
                    "status": "Success" if res.returncode == 0 else f"Runtime Error (Exit Code {res.returncode})"
                }
            except subprocess.TimeoutExpired:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Execution Timed Out after {CODE_EXECUTION_TIMEOUT} seconds (Infinite loop or high computational complexity).",
                    "execution_time_ms": CODE_EXECUTION_TIMEOUT * 1000,
                    "status": "Timeout Error"
                }
            except Exception as e:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": str(e),
                    "execution_time_ms": 0.0,
                    "status": "Execution Failed"
                }
