"""Checker for the Round-10 Lean QCA / causality / relativity / amplitude core.

Run from the repository root:
    python3 -m pytest -q tests/test_round10_lean.py

The test compiles `proofs/lean/Round10.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-qca lane owns only `proofs/lean/Round10.lean`,
`proofs/lean/round10/` and this test file, so no `[[lean_lib]] Round10` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round10`.

`Round10.lean` also contains private auxiliary lemmas (algebra and Boolean
helpers) which are checked by the compiler but are not part of the public
theorem inventory probed below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND10_LEAN = LEAN_DIR / "Round10.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 35

MAIN_THEOREMS = [
    "ContextualProofs.Round10.stepSupport1_subset_cone",
    "ContextualProofs.Round10.evolveSupport1_subset_cone",
    "ContextualProofs.Round10.stepSupport2_subset_cone2",
    "ContextualProofs.Round10.evolveSupport2_subset_cone2",
    "ContextualProofs.Round10.evolveSupport1_bounded",
    "ContextualProofs.Round10.causalInfluences_refl",
    "ContextualProofs.Round10.causalInfluences_trans",
    "ContextualProofs.Round10.causalInfluences_preorder",
    "ContextualProofs.Round10.causalInfluences_zero_iff",
    "ContextualProofs.Round10.boost_one",
    "ContextualProofs.Round10.boost_comp",
    "ContextualProofs.Round10.boost_inv_left",
    "ContextualProofs.Round10.boost_inv_right",
    "ContextualProofs.Round10.boost_injective",
    "ContextualProofs.Round10.boost_preserves_interval",
    "ContextualProofs.Round10.boost_preserves_null",
    "ContextualProofs.Round10.boost_preserves_timelike",
    "ContextualProofs.Round10.boost_preserves_spacelike",
    "ContextualProofs.Round10.boost_pos_preserves_future",
    "ContextualProofs.Round10.integral_lorentz_offdiag_zero",
    "ContextualProofs.Round10.integral_lorentz_diagonal",
    "ContextualProofs.Round10.linCA_xor",
    "ContextualProofs.Round10.linCA_square",
    "ContextualProofs.Round10.symplectic2_alternating",
    "ContextualProofs.Round10.transvection2_preserves_form",
    "ContextualProofs.Round10.transvection2_involutive",
    "ContextualProofs.Round10.orthogonal_preserves_inner",
    "ContextualProofs.Round10.orthogonal_preserves_normSq",
    "ContextualProofs.Round10.bornWeight_nonneg",
    "ContextualProofs.Round10.bornWeight_sum_eq_normSq",
    "ContextualProofs.Round10.bornWeight_normalized",
    "ContextualProofs.Round10.gaussPhase2_preserves_normSq",
    "ContextualProofs.Round10.localUnitary_marginalB_invariant",
    "ContextualProofs.Round10.localUnitary_totalNormB_invariant",
    "ContextualProofs.Round10.localUnitaryB_marginalA_invariant",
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
    """Return fully qualified names of all public theorems in Round10.lean."""
    source = _strip_block_comments(ROUND10_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round10_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round10"', lakefile))


@pytest.fixture(scope="module")
def round10_build():
    if _lakefile_has_round10_target():
        proc = _run(["lake", "build", "Round10"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round10.lean"])
    assert proc.returncode == 0, (
        f"Round10 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND10_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round10_lean_build(round10_build):
    out = (round10_build.stdout + round10_build.stderr).strip()
    print(out)
    if _lakefile_has_round10_target():
        assert (
            "Build completed successfully" in round10_build.stdout
            or "Built Round10" in round10_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round10_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND10_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round10_leanfile_has_no_extra_axioms(round10_build, tmp_path):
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
    probe_source = ROUND10_LEAN.read_text(encoding="utf-8") + "\n\n" + "\n".join(lines) + "\n"
    probe = tmp_path / "Round10TheoremProbe.lean"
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

    print("Round10 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
