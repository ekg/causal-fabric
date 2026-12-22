"""Checker for the Round-7 Lean clock-free/interface core certificates.

Run from the repository root:
    python3 -m pytest -q tests/test_round7_lean.py

The test builds the `Round7` Lake library with Lean 4.37.1 (no Mathlib),
discovers every `theorem` declared in proofs/lean/Round7.lean, probes each
fully qualified theorem name with `#check`, and verifies the main results do
not depend on `sorryAx`.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND7_LEAN = LEAN_DIR / "Round7.lean"
ROUND7_OLEAN = LEAN_DIR / ".lake" / "build" / "lib" / "lean" / "Round7.olean"

MAIN_THEOREMS = [
    "ContextualProofs.Round7.ceilLog2_zero",
    "ContextualProofs.Round7.ceilLog2_one",
    "ContextualProofs.Round7.ceilLog2_le_iff",
    "ContextualProofs.Round7.ceilLog2_mono",
    "ContextualProofs.Round7.ceilLog2_mul_le",
    "ContextualProofs.Round7.ceilLog2_two",
    "ContextualProofs.Round7.LayeredSchedule.pos_Q",
    "ContextualProofs.Round7.LayeredSchedule.run_nil",
    "ContextualProofs.Round7.LayeredSchedule.run_cons",
    "ContextualProofs.Round7.unfoldMachine_run",
    "ContextualProofs.Round7.unfoldMachine_realizes",
    "ContextualProofs.Round7.decodePhase_encodePair",
    "ContextualProofs.Round7.decodeLocal_encodePair",
    "ContextualProofs.Round7.phaseMachine_out",
    "ContextualProofs.Round7.phaseMachine_step",
    "ContextualProofs.Round7.phaseMachine_run",
    "ContextualProofs.Round7.phaseMachine_realizes",
    "ContextualProofs.Round7.phaseCarry_achievable",
    "ContextualProofs.Round7.phasedInputs_cons",
    "ContextualProofs.Round7.clockPortMachine_run",
    "ContextualProofs.Round7.clockPortMachine_realizes",
    "ContextualProofs.Round7.freeClockBits_le_phaseCarryBits",
    "ContextualProofs.Round7.phaseCarryBits_le_clockPortBits",
    "ContextualProofs.Round7.chainSchedule_run_from",
    "ContextualProofs.Round7.chainSchedule_run_replicate",
    "ContextualProofs.Round7.stepN_add",
    "ContextualProofs.Round7.stepN_succ_shift",
    "ContextualProofs.Round7.run_replicate_eq_map",
    "ContextualProofs.Round7.chainMachine_stepN",
    "ContextualProofs.Round7.chainMachine_run_replicate",
    "ContextualProofs.Round7.list_unit_eq_replicate",
    "ContextualProofs.Round7.chainMachine_realizes_chainSchedule",
    "ContextualProofs.Round7.chain_lower_bound",
    "ContextualProofs.Round7.chainSchedule_minimalStates",
    "ContextualProofs.Round7.chainSchedule_minimalBits",
    "ContextualProofs.Round7.chainSchedule_freeClockBits",
    "ContextualProofs.Round7.chainSchedule_phaseCarryBits",
    "ContextualProofs.Round7.chainSchedule_clockPortBits",
    "ContextualProofs.Round7.chainSchedule_clockCost_separation",
    "ContextualProofs.Round7.twoPhase_clockCost_separation",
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
    """Return fully qualified names of all theorems in Round7.lean."""
    source = _strip_block_comments(ROUND7_LEAN.read_text(encoding="utf-8"))
    names: list[str] = []
    ns_stack: list[str] = []
    sec_stack: list[str] = []
    for raw in source.splitlines():
        line = raw.strip()
        m = re.match(r"namespace\s+([A-Za-z0-9_'.]+)", line)
        if m:
            ns_stack.append(m.group(1))
            continue
        m = re.match(r"section\s+([A-Za-z0-9_'.]+)?", line)
        if m:
            sec_stack.append(m.group(1) or "")
            continue
        m = re.match(r"end\s+([A-Za-z0-9_'.]+)?", line)
        if m:
            name = m.group(1) or ""
            if sec_stack and sec_stack[-1] == name:
                sec_stack.pop()
                continue
            if not ns_stack or ns_stack[-1] != name:
                raise AssertionError(
                    f"unbalanced end {name!r} with namespaces {ns_stack} "
                    f"and sections {sec_stack}"
                )
            ns_stack.pop()
            continue
        m = re.match(r"theorem\s+([A-Za-z0-9_'.]+)", line)
        if m:
            names.append(".".join(ns_stack + [m.group(1)]))
    assert not ns_stack, f"unclosed namespaces: {ns_stack}"
    assert not sec_stack, f"unclosed sections: {sec_stack}"
    return names


@pytest.fixture(scope="module")
def round7_build():
    proc = _run(["lake", "build", "Round7"])
    assert proc.returncode == 0, (
        f"lake build Round7 failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND7_OLEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round7_lean_build(round7_build):
    out = (round7_build.stdout + round7_build.stderr).strip()
    print(out)
    assert (
        "Build completed successfully" in round7_build.stdout
        or "Built Round7" in round7_build.stdout
    )


def test_round7_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND7_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round7_lakefile_target():
    lakefile = (LEAN_DIR / "lakefile.toml").read_text(encoding="utf-8")
    assert 'name = "Round7"' in lakefile
    assert '"Round7"' in lakefile


def test_round7_theorem_names_and_no_sorry(round7_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 40, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines = ["import Round7", ""]
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe = tmp_path / "Round7TheoremProbe.lean"
    probe.write_text("\n".join(lines) + "\n", encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = _assert_no_sorry_in_probe(proc)
    for name in theorem_names:
        assert name in output, f"theorem name not reported by Lean probe: {name}"

    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for m in re.finditer(r"'([^']+)' depends on axioms: \[(.*?)\]", output, flags=re.S):
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        assert used <= allowed_axioms, (
            f"unexpected axioms for {m.group(1)}: {used - allowed_axioms}"
        )

    print("Round7 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
