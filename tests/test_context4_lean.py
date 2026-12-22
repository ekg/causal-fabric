"""Checker for the Round-4 Lean response-collapse / quotient-not-optimal file.

Run from the repository root:
    python3 -m pytest -q tests/test_context4_lean.py

The test builds the `Context4` Lake library with Lean 4.37.1 (no Mathlib),
discovers every `theorem` declared in proofs/lean/Context4.lean, probes each
fully qualified theorem name with `#check`, and verifies the main results do
not depend on `sorryAx`.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
CONTEXT4_LEAN = LEAN_DIR / "Context4.lean"

MAIN_THEOREMS = [
    "ContextualProofs.Context4.minimalCost_unique",
    "ContextualProofs.Context4.collapse_minimalCost_of_sameResponse",
    "ContextualProofs.Context4.collapse_minimalCost_of_machineResponse",
    "ContextualProofs.Context4.collapse_minimalCost_iff_of_machineResponse",
    "ContextualProofs.Context4.responseTable_realizes_self",
    "ContextualProofs.Context4.responseTable_length",
    "ContextualProofs.Context4.observedBehavior_id",
    "ContextualProofs.Context4.realizes_of_responseTable_id",
    "ContextualProofs.Context4.responseTable_id_of_realizes",
    "ContextualProofs.Context4.exact_minimalCost_responseTable_id",
    "ContextualProofs.Context4.quotientAchievable_self",
    "ContextualProofs.Context4.quotientWitness_run_eq",
    "ContextualProofs.Context4.quotientWitness_realizesResponseTable",
    "ContextualProofs.Context4.counterResponse_eq",
    "ContextualProofs.Context4.counterPartialResponse_eq",
    "ContextualProofs.Context4.counterSmall_realizes",
    "ContextualProofs.Context4.counterSmall_partial_realizes",
    "ContextualProofs.Context4.not_realizesResponseTable_zero",
    "ContextualProofs.Context4.counter_minimalCost_one",
    "ContextualProofs.Context4.counterPartial_minimalCost_one",
    "ContextualProofs.Context4.counterQuotient_map_ne",
    "ContextualProofs.Context4.counterQuotient_map_injective",
    "ContextualProofs.Context4.counterQuotient_min_two",
    "ContextualProofs.Context4.counterMachine_minimalQuotientCost_two",
    "ContextualProofs.Context4.counterSmall_minimalQuotientCost_one",
    "ContextualProofs.Context4.sameResponse_different_minimalQuotientCost",
    "ContextualProofs.Context4.quotient_not_optimal",
    "ContextualProofs.Context4.quotient_not_optimal_partialObservation",
    "ContextualProofs.Context4.quotient_not_optimal_with_minimalCost",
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
    """Return fully qualified names of all theorems in Context4.lean."""
    source = _strip_block_comments(CONTEXT4_LEAN.read_text(encoding="utf-8"))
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
def context4_build():
    proc = _run(["lake", "build", "Context4"])
    assert proc.returncode == 0, (
        f"lake build Context4 failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert (LEAN_DIR / ".lake" / "build" / "lib" / "lean" / "Context4.olean").exists()
    return proc


def test_context4_lean_build(context4_build):
    out = (context4_build.stdout + context4_build.stderr).strip()
    print(out)
    assert (
        "Build completed successfully" in context4_build.stdout
        or "Built Context4" in context4_build.stdout
    )


def test_context4_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(CONTEXT4_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_context4_theorem_names_and_no_sorry(context4_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 30, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines = ["import Context4", ""]
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe = tmp_path / "Context4TheoremProbe.lean"
    probe.write_text("\n".join(lines) + "\n", encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = proc.stdout + proc.stderr
    for name in theorem_names:
        assert name in output, f"theorem name not reported by Lean probe: {name}"
    assert "sorryAx" not in output, output

    print("Context4 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
