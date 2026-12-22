"""Checker for the Round-3 Lean contextual-complexity formalization.

Run from the repository root:
    python3 -m pytest -q tests/test_contextual_lean.py

The test builds the `Contextual` Lake library with Lean 4.37.1 (no Mathlib),
discovers every `theorem` declared in proofs/lean/Contextual.lean, and probes
each fully qualified theorem name with `#check`.  It also prints the theorem
list and verifies the key results do not depend on `sorryAx`.
"""

import re
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
CONTEXTUAL_LEAN = LEAN_DIR / "Contextual.lean"

MAIN_THEOREMS = [
    "ContextualProofs.Context.residualEq_iff_words",
    "ContextualProofs.Context.realization_lower_bound",
    "ContextualProofs.Context.quotientMachine_realizes",
    "ContextualProofs.Context.classCount_mono_of_behaviorRefines",
    "ContextualProofs.Context.classCount_mono_of_refines",
    "ContextualProofs.Context.classQuotient_refinement_map",
    "ContextualProofs.Context.contextual_minimum_state_count",
    "ContextualProofs.fin_injective_le",
    "ContextualProofs.rankLE_comp_left",
    "ContextualProofs.rankLE_comp_right",
    "ContextualProofs.contextual_rank_lower_bound",
    "ContextualProofs.contextual_rank_attained",
    "ContextualProofs.contextual_min_factorization_iff",
    "ContextualProofs.contextual_min_rank_attained",
    "ContextualProofs.rankLE_zero_iff",
    "ContextualProofs.exMinimum",
    "ContextualProofs.exMat11_min_rank_one",
]


def _run(cmd, cwd=LEAN_DIR, timeout=300):
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def _strip_block_comments(text: str) -> str:
    return re.sub(r"/-.*?-/", "", text, flags=re.S)


def _declared_theorem_names() -> list[str]:
    """Return fully qualified names of all theorems in Contextual.lean."""
    source = _strip_block_comments(CONTEXTUAL_LEAN.read_text(encoding="utf-8"))
    names: list[str] = []
    stack: list[str] = []
    for raw in source.splitlines():
        line = raw.strip()
        m = re.match(r"namespace\s+([A-Za-z0-9_'.]+)", line)
        if m:
            stack.append(m.group(1))
            continue
        m = re.match(r"end\s+([A-Za-z0-9_'.]+)", line)
        if m:
            if not stack or stack[-1] != m.group(1):
                raise AssertionError(
                    f"unbalanced namespace end {m.group(1)!r} with stack {stack}"
                )
            stack.pop()
            continue
        m = re.match(r"theorem\s+([A-Za-z0-9_'.]+)", line)
        if m:
            names.append(".".join(stack + [m.group(1)]))
    assert not stack, f"unclosed namespaces: {stack}"
    return names


@pytest.fixture(scope="module")
def contextual_build():
    proc = _run(["lake", "build", "Contextual"])
    assert proc.returncode == 0, (
        f"lake build Contextual failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert (LEAN_DIR / ".lake" / "build" / "lib" / "lean" / "Contextual.olean").exists()
    return proc


def test_contextual_lean_build(contextual_build):
    out = (contextual_build.stdout + contextual_build.stderr).strip()
    print(out)
    assert "Build completed successfully" in contextual_build.stdout or "Built Contextual" in contextual_build.stdout


def test_contextual_theorem_names_and_no_sorry(contextual_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 30, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines = ["import Contextual", ""]
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe = tmp_path / "ContextualTheoremProbe.lean"
    probe.write_text("\n".join(lines) + "\n", encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = proc.stdout + proc.stderr
    for name in theorem_names:
        assert name in output, f"theorem name not reported by Lean probe: {name}"
    assert "sorryAx" not in output, output

    print("Contextual theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
