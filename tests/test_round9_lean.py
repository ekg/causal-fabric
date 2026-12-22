"""Checker for the Round-9 Lean boundary-transducer / quotient / frame core.

Run from the repository root:
    python3 -m pytest -q tests/test_round9_lean.py

The test compiles `proofs/lean/Round9.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` and `Round7` dependencies, discovers
every `theorem` declared in the file, probes each fully qualified theorem name
with `#check`, and verifies that all main results do not depend on `sorryAx`.

The lean-renorm lane owns only `proofs/lean/Round9.lean`,
`proofs/lean/round9/` and this test file, so no `[[lean_lib]] Round9` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round9`.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND9_LEAN = LEAN_DIR / "Round9.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 30

MAIN_THEOREMS = [
    "ContextualProofs.Round9.behEq_refl",
    "ContextualProofs.Round9.behEq_symm",
    "ContextualProofs.Round9.behEq_trans",
    "ContextualProofs.Round9.behEq_equivalence",
    "ContextualProofs.Round9.behEq_out",
    "ContextualProofs.Round9.behEq_step",
    "ContextualProofs.Round9.residualEq_iff_words",
    "ContextualProofs.Round9.exists_state_of_mem_classes",
    "ContextualProofs.Round9.classRep_mem_behavior",
    "ContextualProofs.Round9.exists_class_index",
    "ContextualProofs.Round9.classOf_spec",
    "ContextualProofs.Round9.classCount_le_stateCount",
    "ContextualProofs.Round9.quotient_step_exists",
    "ContextualProofs.Round9.quotientMachine_run_classOf",
    "ContextualProofs.Round9.quotientMachine_realizes",
    "ContextualProofs.Round9.realization_lower_bound",
    "ContextualProofs.Round9.realization_quotient_surjection",
    "ContextualProofs.Round9.behavioral_quotient_minimal",
    "ContextualProofs.Round9.quotient_replacement_invariance",
    "ContextualProofs.Round9.quotient_classCount_behaviorMap",
    "ContextualProofs.Round9.product_run_zip",
    "ContextualProofs.Round9.cascade_run",
    "ContextualProofs.Round9.product_component_class_exists",
    "ContextualProofs.Round9.product_classCount_le_mul",
    "ContextualProofs.Round9.composition_bits_subadditive",
    "ContextualProofs.Round9.run_append",
    "ContextualProofs.Round9.timeShift_behavior_horizon",
    "ContextualProofs.Round9.timeBlocking_outputStack",
    "ContextualProofs.Round9.constantMachine_run",
    "ContextualProofs.Round9.identifiability_negative",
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
    """Return fully qualified names of all theorems in Round9.lean."""
    source = _strip_block_comments(ROUND9_LEAN.read_text(encoding="utf-8"))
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
        m = re.match(r"theorem\s+([A-Za-z0-9_'.?]+)", line)
        if m:
            names.append(".".join(ns_stack + [m.group(1)]))
    assert not ns_stack, f"unclosed namespaces: {ns_stack}"
    assert not sec_stack, f"unclosed sections: {sec_stack}"
    return names


def _lakefile_has_round9_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round9"', lakefile))


@pytest.fixture(scope="module")
def round9_build():
    if _lakefile_has_round9_target():
        proc = _run(["lake", "build", "Round9"])
    else:
        deps = _run(["lake", "build", "Round7"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round9.lean"])
    assert proc.returncode == 0, (
        f"Round9 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND9_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round9_lean_build(round9_build):
    out = (round9_build.stdout + round9_build.stderr).strip()
    print(out)
    if _lakefile_has_round9_target():
        assert (
            "Build completed successfully" in round9_build.stdout
            or "Built Round9" in round9_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round9_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND9_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source
    assert "import Round7" in source


def test_round9_leanfile_has_no_extra_axioms(round9_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) == EXPECTED_THEOREM_COUNT, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"
    assert set(theorem_names) == set(MAIN_THEOREMS)

    lines: list[str] = []
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe_source = ROUND9_LEAN.read_text(encoding="utf-8") + "\n\n" + "\n".join(lines) + "\n"
    probe = tmp_path / "Round9TheoremProbe.lean"
    probe.write_text(probe_source, encoding="utf-8")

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

    print("Round9 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
