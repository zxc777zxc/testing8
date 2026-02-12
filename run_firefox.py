import os
import sys
import subprocess
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    reports = root / "reports"
    reports.mkdir(exist_ok=True)

    env = os.environ.copy()
    env["LOG_FILE"] = str(reports / "firefox.log")

    # важно: для firefox убираем возможный системный headless
    env.pop("MOZ_HEADLESS", None)

    cmd = [
        sys.executable, "-m", "pytest",
        "test_demoblaze.py",
        "--browser=firefox",
        "--driver-start-timeout=25",
        f"--html={reports / 'report_firefox.html'}",
        "--self-contained-html",
    ]

    print("Running FIREFOX...")
    print("CMD:", " ".join(map(str, cmd)))
    code = subprocess.run(cmd, cwd=str(root), env=env).returncode
    raise SystemExit(code)


if __name__ == "__main__":
    main()
