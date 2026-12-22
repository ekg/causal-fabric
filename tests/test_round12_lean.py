"""Checker for the Round-12 Lean finite-closure/canonicalization/simulator core.

Run from the repository root:
    python3 -m pytest -q tests/test_round12_lean.py

The test compiles `proofs/lean/Round12.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-closure lane owns only `proofs/lean/Round12.lean`,
`proofs/lean/round12/` and this test file, so no `[[lean_lib]] Round12` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round12`.

`Round12.lean` also contains private auxiliary lemmas which are checked by the
compiler (no `sorryAx`) but are not part of the public theorem inventory
probed below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND12_LEAN = LEAN_DIR / "Round12.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 33

MAIN_THEOREMS = [
    "ContextualProofs.Round12.closure_iterate_prefix",
    "ContextualProofs.Round12.closure_iterate_step",
    "ContextualProofs.Round12.closure_iterate_operator_monotone",
    "ContextualProofs.Round12.closure_no_new_iff_fixed",
    "ContextualProofs.Round12.cardSet_le_universe",
    "ContextualProofs.Round12.new_species_card_lt",
    "ContextualProofs.Round12.new_species_rounds_card_bound",
    "ContextualProofs.Round12.new_species_rounds_le",
    "ContextualProofs.Round12.finite_closure_fixed",
    "ContextualProofs.Round12.phaseCode_injective",
    "ContextualProofs.Round12.rotatePhase_zero",
    "ContextualProofs.Round12.rotatePhase_comp",
    "ContextualProofs.Round12.rotatePhase_inv",
    "ContextualProofs.Round12.mem_orbitWords_self",
    "ContextualProofs.Round12.canonicalWord_mem_orbit",
    "ContextualProofs.Round12.canonicalWord_min",
    "ContextualProofs.Round12.canonicalWord_rot_invariant",
    "ContextualProofs.Round12.strict_growth_ge",
    "ContextualProofs.Round12.no_strict_growth_under_cap",
    "ContextualProofs.Round12.growth_escapes_width_cap",
    "ContextualProofs.Round12.width_iterate_escapes_cap",
    "ContextualProofs.Round12.rule110Table_matches_ecaBit",
    "ContextualProofs.Round12.tableStep_agrees_ecaStep",
    "ContextualProofs.Round12.tableEvolve_agrees_eca",
    "ContextualProofs.Round12.rule110Evolve_agrees_eca",
    "ContextualProofs.Round12.run_commute",
    "ContextualProofs.Round12.listWeight_append",
    "ContextualProofs.Round12.collisionTable_conserves_weight",
    "ContextualProofs.Round12.collisionTable_not_count_conserved",
    "ContextualProofs.Round12.collisionStep_preserves_weight",
    "ContextualProofs.Round12.collisionStar_preserves_weight",
    "ContextualProofs.Round12.collisionHorizon_preserves_weight",
    "ContextualProofs.Round12.provenanceKey_injective",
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
    """Return fully qualified names of all public theorems in Round12.lean."""
    source = _strip_block_comments(ROUND12_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round12_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round12"', lakefile))


@pytest.fixture(scope="module")
def round12_build():
    if _lakefile_has_round12_target():
        proc = _run(["lake", "build", "Round12"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round12.lean"])
    assert proc.returncode == 0, (
        f"Round12 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND12_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round12_lean_build(round12_build):
    out = (round12_build.stdout + round12_build.stderr).strip()
    print(out)
    if _lakefile_has_round12_target():
        assert (
            "Build completed successfully" in round12_build.stdout
            or "Built Round12" in round12_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round12_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND12_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round12_leanfile_has_no_extra_axioms(round12_build, tmp_path):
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
    probe_source = (
        ROUND12_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round12TheoremProbe.lean"
    probe.write_text(probe_source, encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = _assert_no_sorry_in_probe(proc)
    for name in theorem_names:
        assert name in output, f"theorem name not reported by Lean probe: {name}"

    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    for m in re.finditer(
        r"'([^']+)' depends on axioms: \[(.*?)\]", output, flags=re.S
    ):
        used = {a.strip() for a in m.group(2).split(",") if a.strip()}
        assert used <= allowed_axioms, (
            f"unexpected axioms for {m.group(1)}: {used - allowed_axioms}"
        )

    print("Round12 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
