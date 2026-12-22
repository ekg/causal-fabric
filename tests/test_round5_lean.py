"""Checker for the Round-5 Lean certificates.

Run from the repository root:
    python3 -m pytest -q tests/test_round5_lean.py

The test builds the `Round5` Lake library with Lean 4.37.1 (no Mathlib),
discovers every `theorem` declared in proofs/lean/Round5.lean, probes each
fully qualified theorem name with `#check`, and verifies the main results do
not depend on `sorryAx`.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND5_LEAN = LEAN_DIR / "Round5.lean"
ROUND5_OLEAN = LEAN_DIR / ".lake" / "build" / "lib" / "lean" / "Round5.olean"

MAIN_THEOREMS = [
    "ContextualProofs.Round5.residualEq_refl",
    "ContextualProofs.Round5.residualEq_symm",
    "ContextualProofs.Round5.residualEq_trans",
    "ContextualProofs.Round5.classReps_subset",
    "ContextualProofs.Round5.classReps_covers",
    "ContextualProofs.Round5.classReps_pairwise_get",
    "ContextualProofs.Round5.classCount_mono_of_imp",
    "ContextualProofs.Round5.residualEq_mono_of_processRefines",
    "ContextualProofs.Round5.classCount_mono_of_processRefines",
    "ContextualProofs.Round5.realization_lower_bound",
    "ContextualProofs.Round5.realizes_mono_of_processRefines",
    "ContextualProofs.Round5.minimalCost_mono_of_processRefines",
    "ContextualProofs.Round5.witness_corr_equiv",
    "ContextualProofs.Round5.witness_not_residualEq_unrestricted",
    "ContextualProofs.Round5.witness_classCount_corr",
    "ContextualProofs.Round5.witness_classCount_unrestricted",
    "ContextualProofs.Round5.witness_classCount_unrestricted_all",
    "ContextualProofs.Round5.witness_minimalCost_all_corr_two",
    "ContextualProofs.Round5.witness_minimalCost_all_unrestricted_three",
    "ContextualProofs.Round5.same_perTime_alphabet",
    "ContextualProofs.Round5.sameAlphabet_different_classCount",
    "ContextualProofs.Round5.sameAlphabet_different_minimalCost",
    "ContextualProofs.Round5.SharedCost.total_mono",
    "ContextualProofs.Round5.shared_le_independent_iff",
    "ContextualProofs.Round5.crossover_threshold_iff",
    "ContextualProofs.Round5.sharedCost_total_le_independent_iff",
    "ContextualProofs.Round5.sharedCost_pays_off_threshold",
    "ContextualProofs.Round5.crossoverThreshold_example",
    "ContextualProofs.Round5.crossover_example_below",
    "ContextualProofs.Round5.crossover_example_at",
    "ContextualProofs.Round5.DupSLP.expand_length",
    "ContextualProofs.Round5.DupSLP.doubling_size",
    "ContextualProofs.Round5.DupSLP.doubling_length",
    "ContextualProofs.Round5.DupSLP.doubling_expand_replicate",
    "ContextualProofs.Round5.DupSLP.doubling_compression_example",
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
    """Return fully qualified names of all theorems in Round5.lean."""
    source = _strip_block_comments(ROUND5_LEAN.read_text(encoding="utf-8"))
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
def round5_build():
    proc = _run(["lake", "build", "Round5"])
    assert proc.returncode == 0, (
        f"lake build Round5 failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND5_OLEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round5_lean_build(round5_build):
    out = (round5_build.stdout + round5_build.stderr).strip()
    print(out)
    assert (
        "Build completed successfully" in round5_build.stdout
        or "Built Round5" in round5_build.stdout
    )


def test_round5_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND5_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round5_lakefile_target():
    lakefile = (LEAN_DIR / "lakefile.toml").read_text(encoding="utf-8")
    assert 'name = "Round5"' in lakefile
    assert '"Round5"' in lakefile


def test_round5_theorem_names_and_no_sorry(round5_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) >= 70, theorem_names
    for required in MAIN_THEOREMS:
        assert required in theorem_names, f"missing required theorem {required}"

    lines = ["import Round5", ""]
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in MAIN_THEOREMS:
        lines.append(f"#print axioms {name}")
    probe = tmp_path / "Round5TheoremProbe.lean"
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

    print("Round5 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
