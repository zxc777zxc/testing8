import os
import sys
import subprocess
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    reports = root / "reports"
    reports.mkdir(exist_ok=True)

    env = os.environ.copy()
    env["LOG_FILE"] = str(reports / "edge.log")

    cmd = [
        sys.executable, "-m", "pytest",
        "test_demoblaze.py",
        "--browser=edge",
        f"--html={reports / 'report_edge.html'}",
        "--self-contained-html",
    ]

    print("Running EDGE...")
    print("CMD:", " ".join(map(str, cmd)))
    code = subprocess.run(cmd, cwd=str(root), env=env).returncode
    raise SystemExit(code)


if __name__ == "__main__":
    main()
