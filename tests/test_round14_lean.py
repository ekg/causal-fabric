"""Checker for the Round-14 Lean organizational-closure/repair/reproduction core.

Run from the repository root:
    python3 -m pytest -q tests/test_round14_lean.py

The test compiles `proofs/lean/Round14.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-org lane owns only `proofs/lean/Round14.lean`,
`proofs/lean/round14/` and this test file, so no `[[lean_lib]] Round14` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round14`.

`Round14.lean` also contains private auxiliary lemmas which are checked by the
compiler (no `sorryAx`) but are not part of the public theorem inventory
probed below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND14_LEAN = LEAN_DIR / "Round14.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 40

MAIN_THEOREMS = [
    "ContextualProofs.Round14.iterateMap_monotone",
    "ContextualProofs.Round14.closure_iterate_prefix",
    "ContextualProofs.Round14.closure_iterate_step",
    "ContextualProofs.Round14.closure_fixed_iff_no_new",
    "ContextualProofs.Round14.cardSet_le_universe",
    "ContextualProofs.Round14.new_species_card_lt",
    "ContextualProofs.Round14.finite_closure_fixed",
    "ContextualProofs.Round14.strict_growth_ge",
    "ContextualProofs.Round14.no_strict_growth_under_cap",
    "ContextualProofs.Round14.algStep2_inflationary",
    "ContextualProofs.Round14.algStep2_monotone",
    "ContextualProofs.Round14.realized_not_algClosed",
    "ContextualProofs.Round14.algClosed_not_realized",
    "ContextualProofs.Round14.algClosed_and_realized_consistent",
    "ContextualProofs.Round14.algClosed_not_equivalent_realized",
    "ContextualProofs.Round14.maintenance_requires_persistence",
    "ContextualProofs.Round14.maintenance_requires_recovery",
    "ContextualProofs.Round14.closedUnder_implies_persistent",
    "ContextualProofs.Round14.persistent_all_iff_closedUnder",
    "ContextualProofs.Round14.closedUnder_iff_iterate",
    "ContextualProofs.Round14.maintains_mono",
    "ContextualProofs.Round14.realized_not_maintains",
    "ContextualProofs.Round14.reachable_trans",
    "ContextualProofs.Round14.reachable_iterate",
    "ContextualProofs.Round14.preservesOutside_iterate",
    "ContextualProofs.Round14.repair_obstruction_outside_region",
    "ContextualProofs.Round14.repair_obstruction_card_exceed",
    "ContextualProofs.Round14.rotateWord_comp",
    "ContextualProofs.Round14.rotateWord_inv",
    "ContextualProofs.Round14.diffSet_rotateWord",
    "ContextualProofs.Round14.damage_free_rotate_invariant",
    "ContextualProofs.Round14.duplicate_has_separated_copies",
    "ContextualProofs.Round14.duplicate_copyCount_ge_two",
    "ContextualProofs.Round14.heredity_comp",
    "ContextualProofs.Round14.heredity_injective_of_injective",
    "ContextualProofs.Round14.viable_lineage_comp",
    "ContextualProofs.Round14.nonviable_obstruction",
    "ContextualProofs.Round14.rule54Table_matches_ecaBit",
    "ContextualProofs.Round14.tableStep_agrees_ecaStep",
    "ContextualProofs.Round14.tableEvolve_agrees_eca",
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
    """Return fully qualified names of all public theorems in Round14.lean."""
    source = _strip_block_comments(ROUND14_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round14_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round14"', lakefile))


@pytest.fixture(scope="module")
def round14_build():
    if _lakefile_has_round14_target():
        proc = _run(["lake", "build", "Round14"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round14.lean"])
    assert proc.returncode == 0, (
        f"Round14 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND14_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round14_lean_build(round14_build):
    out = (round14_build.stdout + round14_build.stderr).strip()
    print(out)
    if _lakefile_has_round14_target():
        assert (
            "Build completed successfully" in round14_build.stdout
            or "Built Round14" in round14_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round14_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND14_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round14_leanfile_has_no_extra_axioms(round14_build, tmp_path):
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
        ROUND14_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round14TheoremProbe.lean"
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

    print("Round14 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
