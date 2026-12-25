"""Round-24 verification-contract bridge executed by the quick pytest suite.

The historical tools/reproduce.sh is preserved byte-identically to the baseline;
these tests ensure `bash tools/reproduce.sh --quick` actually runs the Round-24
lane/manifest, Lean and claim-union checkers and fails if any of them fail.
"""
from __future__ import annotations
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(args):
    r = subprocess.run([sys.executable, *args], cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, (args, r.stdout[-2000:], r.stderr[-2000:])


def test_round24_all_lanes_claims_manifests_and_lean():
    _run(["tools/check_round24_all.py"])
    _run(["tools/verify_round24_manifests.py"])
    _run(["tools/check_round24_lean.py"])
