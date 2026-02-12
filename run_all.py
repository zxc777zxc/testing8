import sys
import subprocess


def run(script_name: str) -> int:
    return subprocess.run([sys.executable, script_name]).returncode


def main():
    code1 = run("run_edge.py")
    code2 = run("run_firefox.py")
    raise SystemExit(1 if (code1 != 0 or code2 != 0) else 0)


if __name__ == "__main__":
    main()
