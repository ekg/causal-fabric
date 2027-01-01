"""Run F6 study, independent checker and pytest tests in sequence."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(cmd):
    print("$", " ".join(cmd))
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        raise SystemExit(r.returncode)


def main():
    run([sys.executable, "f6_study.py"])
    run([sys.executable, "check_f6.py"])
    run([sys.executable, "-m", "pytest", "-q", "test_f6.py"])


if __name__ == "__main__":
    main()
