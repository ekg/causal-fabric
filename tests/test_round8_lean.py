"""Checker for the Round-8 Lean partial-observation / feedback core.

Run from the repository root:
    python3 -m pytest -q tests/test_round8_lean.py

The test compiles `proofs/lean/Round8.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` and `Round7` dependencies, discovers
every `theorem` declared in the file, probes each fully qualified theorem name
with `#check`, and verifies the main results do not depend on `sorryAx`.

Lane C3 owns only `proofs/lean/Round8.lean`, `proofs/lean/round8/` and this
test file, so no `[[lean_lib]] Round8` target is added to
`proofs/lean/lakefile.toml`; the direct compile uses `lake env lean`.  If a
later integration step adds the Lake target, the helper prefers
`lake build Round8`.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND8_LEAN = LEAN_DIR / "Round8.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

MAIN_THEOREMS = [
    "ContextualProofs.Round8.ObsMachine.run_length",
    "ContextualProofs.Round8.specMatches_getElem?",
    "ContextualProofs.Round8.specCompatible_refl",
    "ContextualProofs.Round8.specCompatible_symm",
    "ContextualProofs.Round8.specCompatible_of_common_specMatches",
    "ContextualProofs.Round8.specMatches_eq_of_allSpecified",
    "ContextualProofs.Round8.closedLoop_length",
    "ContextualProofs.Round8.closedLoopAux_constStrategy",
    "ContextualProofs.Round8.closedLoop_constStrategy_eq_run",
    "ContextualProofs.Round8.closedLoopAux_eq_of_obsEqBounded",
    "ContextualProofs.Round8.obsEqLen_of_feedbackEq",
    "ContextualProofs.Round8.feedback_residual_invariance",
    "ContextualProofs.Round8.obsEqAll_iff_feedbackAll",
    "ContextualProofs.Round8.obsResidualEq_iff_words",
    "ContextualProofs.Round8.feedback_window_iff_obsResidualEq",
    "ContextualProofs.Round8.specRealizes_of_obsRealizes",
    "ContextualProofs.Round8.obsRealizes_of_specRealizes_of_total",
    "ContextualProofs.Round8.totalObserved_specRealizes_iff_obsRealizes",
    "ContextualProofs.Round8.obs_quotient_step_exists",
    "ContextualProofs.Round8.obsQuotientMachine_realizes",
    "ContextualProofs.Round8.obs_realization_lower_bound",
    "ContextualProofs.Round8.obs_contextual_minimum_state_count",
    "ContextualProofs.Round8.obsQuotientMachine_specRealizes",
    "ContextualProofs.Round8.totalObserved_minimum_state_count",
    "ContextualProofs.Round8.interfaceBits_mono",
    "ContextualProofs.Round8.interfaceBits_one",
    "ContextualProofs.Round8.interfaceBits_two",
    "ContextualProofs.Round8.oneStepContext_suffixClosed",
    "ContextualProofs.Round8.twoStates_transitionClosed_hidden",
    "ContextualProofs.Round8.hiddenWitness_classCount",
    "ContextualProofs.Round8.hiddenWitness_specRealizes",
    "ContextualProofs.Round8.hiddenWitness_quotient_gap",
    "ContextualProofs.Round8.hiddenWitness_bitGap",
    "ContextualProofs.Round8.not_specCompatible_singletons",
    "ContextualProofs.Round8.incompatible_need_two",
    "ContextualProofs.Round8.conflictWitness_classCount",
    "ContextualProofs.Round8.conflictWitness_conflict",
    "ContextualProofs.Round8.conflictWitness_no_oneState",
    "ContextualProofs.Round8.conflictWitness_specRealizes_two",
    "ContextualProofs.Round8.conflictWitness_exactMin",
    "ContextualProofs.Round8.compatChain_not_transitive",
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
    """Return fully qualified names of all theorems in Round8.lean."""
    source = _strip_block_comments(ROUND8_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round8_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round8"', lakefile))


@pytest.fixture(scope="module")
def round8_build():
    if _lakefile_has_round8_target():
        proc = _run(["lake", "build", "Round8"])
    else:
        deps = _run(["lake", "build", "Round7"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round8.lean"])
    assert proc.returncode == 0, (
        f"Round8 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND8_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round8_lean_build(round8_build):
    out = (round8_build.stdout + round8_build.stderr).strip()
    print(out)
    if _lakefile_has_round8_target():
        assert (
            "Build completed successfully" in round8_build.stdout
            or "Built Round8" in round8_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round8_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND8_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source
    assert "import Round7" in source


def test_round8_leanfile_has_no_extra_axioms(round8_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 40, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines: list[str] = []
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe_source = ROUND8_LEAN.read_text(encoding="utf-8") + "\n\n" + "\n".join(lines) + "\n"
    probe = tmp_path / "Round8TheoremProbe.lean"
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

    print("Round8 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
