"""Run F7 build, independent verification and pytest in sequence."""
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
    run([sys.executable, "build_study.py"])
    run([sys.executable, "verify_study.py"])
    run([sys.executable, "-m", "pytest", "-q", "test_disorder.py"])


if __name__ == "__main__":
    main()
