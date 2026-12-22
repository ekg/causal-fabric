"""Checker for the Round-15 Lean homeostatic-regulation/requisite-variety core.

Run from the repository root:
    python3 -m pytest -q tests/test_round15_lean.py

The test compiles `proofs/lean/Round15.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-homeostasis lane owns only `proofs/lean/Round15.lean`,
`proofs/lean/round15/` and this test file, so no `[[lean_lib]] Round15` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round15`.

`Round15.lean` also contains private auxiliary lemmas which are checked by the
compiler (no `sorryAx`) but are not part of the public theorem inventory
probed below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND15_LEAN = LEAN_DIR / "Round15.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 44

MAIN_THEOREMS = [
    "ContextualProofs.Round15.factorsThrough_iff_eq_on_fibers",
    "ContextualProofs.Round15.constant_sensor_implies_constant_action",
    "ContextualProofs.Round15.closedUnder_implies_persistent",
    "ContextualProofs.Round15.persistent_all_iff_closedUnder",
    "ContextualProofs.Round15.closedUnder_intersection",
    "ContextualProofs.Round15.fixed_point_implies_persistent",
    "ContextualProofs.Round15.unique_safe_no_distinction_obstruction",
    "ContextualProofs.Round15.endogenous_exogenous_separation",
    "ContextualProofs.Round15.no_endogenous_memoryless_from_target",
    "ContextualProofs.Round15.finInjective_le",
    "ContextualProofs.Round15.finInjective_comp",
    "ContextualProofs.Round15.injective_sensor_of_injective_required",
    "ContextualProofs.Round15.requisite_action_variety",
    "ContextualProofs.Round15.requisite_internal_variety",
    "ContextualProofs.Round15.bool_sensor_obstruction",
    "ContextualProofs.Round15.valid_policy_injective_of_unique_safe",
    "ContextualProofs.Round15.valid_policy_variety_bound",
    "ContextualProofs.Round15.no_universal_action_obstruction",
    "ContextualProofs.Round15.canonical_regulator_exists",
    "ContextualProofs.Round15.sensor_merge_obstruction",
    "ContextualProofs.Round15.memoryless_embeds_memory",
    "ContextualProofs.Round15.unit_memory_is_memoryless",
    "ContextualProofs.Round15.memory_loop_target_closed_implies_persistent",
    "ContextualProofs.Round15.reachable_trans",
    "ContextualProofs.Round15.reachable_iterate",
    "ContextualProofs.Round15.absorbing_recovery_persistent",
    "ContextualProofs.Round15.recoversWithin_implies_reachable",
    "ContextualProofs.Round15.recoversWithin_mono_horizon",
    "ContextualProofs.Round15.damage_repair_horizon_add",
    "ContextualProofs.Round15.excess_no_refusal_obstruction",
    "ContextualProofs.Round15.excess_refusal_persistent",
    "ContextualProofs.Round15.fluctuation_persistent",
    "ContextualProofs.Round15.finite_rank_no_unbounded_growth",
    "ContextualProofs.Round15.closed_target_rank_bound",
    "ContextualProofs.Round15.composition_closed",
    "ContextualProofs.Round15.rule54Table_matches_ecaBit",
    "ContextualProofs.Round15.tableStep_agrees_ecaStep",
    "ContextualProofs.Round15.tableEvolve_agrees_eca",
    "ContextualProofs.Round15.closure_iterate_prefix",
    "ContextualProofs.Round15.closure_iterate_step",
    "ContextualProofs.Round15.closure_fixed_iff_no_new",
    "ContextualProofs.Round15.finite_closure_fixed",
    "ContextualProofs.Round15.maintains_iff_persistent_and_recovery",
    "ContextualProofs.Round15.persistence_not_maintains_countermodel",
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
    """Return fully qualified names of all public theorems in Round15.lean."""
    source = _strip_block_comments(ROUND15_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round15_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round15"', lakefile))


@pytest.fixture(scope="module")
def round15_build():
    if _lakefile_has_round15_target():
        proc = _run(["lake", "build", "Round15"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round15.lean"])
    assert proc.returncode == 0, (
        f"Round15 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND15_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round15_lean_build(round15_build):
    out = (round15_build.stdout + round15_build.stderr).strip()
    print(out)
    if _lakefile_has_round15_target():
        assert (
            "Build completed successfully" in round15_build.stdout
            or "Built Round15" in round15_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round15_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND15_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round15_leanfile_has_no_extra_axioms(round15_build, tmp_path):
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
        ROUND15_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round15TheoremProbe.lean"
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

    print("Round15 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
