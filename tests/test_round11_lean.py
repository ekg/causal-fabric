"""Checker for the Round-11 Lean particle/background/simulator core.

Run from the repository root:
    python3 -m pytest -q tests/test_round11_lean.py

The test compiles `proofs/lean/Round11.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-particles lane owns only `proofs/lean/Round11.lean`,
`proofs/lean/round11/` and this test file, so no `[[lean_lib]] Round11` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round11`.

`Round11.lean` also contains private auxiliary lemmas which are checked by the
compiler (no `sorryAx`) but are not part of the public theorem inventory
probed below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND11_LEAN = LEAN_DIR / "Round11.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 35

MAIN_THEOREMS = [
    "ContextualProofs.Round11.ecaStep_rule170",
    "ContextualProofs.Round11.ecaStep_rule90",
    "ContextualProofs.Round11.ecaStep_rule184",
    "ContextualProofs.Round11.ecaStep_shiftState",
    "ContextualProofs.Round11.ecaStep_locallyDetermined1",
    "ContextualProofs.Round11.defectSupport_step_subset",
    "ContextualProofs.Round11.defectSupport_evolve_subset_cone1",
    "ContextualProofs.Round11.parityCross2_locallyDetermined2",
    "ContextualProofs.Round11.defectSupport2_step_subset",
    "ContextualProofs.Round11.defectSupport2_evolve_subset_boxCone",
    "ContextualProofs.Round11.defectSupport_evolve_subset_expandingWindow",
    "ContextualProofs.Round11.ecaStep184_single",
    "ContextualProofs.Round11.ecaStep_rule184_zeroBackground",
    "ContextualProofs.Round11.singleParticle_evolve",
    "ContextualProofs.Round11.singleParticle_movingWindow",
    "ContextualProofs.Round11.evolve_shiftState",
    "ContextualProofs.Round11.Periodic.shiftState_mul",
    "ContextualProofs.Round11.evolve_period_of_dvd",
    "ContextualProofs.Round11.evolve_period_gcd",
    "ContextualProofs.Round11.gcd_period_dvd_of_period",
    "ContextualProofs.Round11.rule170_evolve",
    "ContextualProofs.Round11.rule170_temporal_period",
    "ContextualProofs.Round11.ring3_conserves",
    "ContextualProofs.Round11.ring4_conserves",
    "ContextualProofs.Round11.collide_conserves_charge",
    "ContextualProofs.Round11.collide_particle_number_not_conserved",
    "ContextualProofs.Round11.stepPair_preserves_charge",
    "ContextualProofs.Round11.stepPair_iterate_preserves_charge",
    "ContextualProofs.Round11.evolveState_add",
    "ContextualProofs.Round11.runs_of_step_commute",
    "ContextualProofs.Round11.count4_iterate_invariant",
    "ContextualProofs.Round11.motion_comp_assoc",
    "ContextualProofs.Round11.motion_comp_comm",
    "ContextualProofs.Round11.windowWord_shiftState",
    "ContextualProofs.Round11.defectSupport_shiftState",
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
    """Return fully qualified names of all public theorems in Round11.lean."""
    source = _strip_block_comments(ROUND11_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round11_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round11"', lakefile))


@pytest.fixture(scope="module")
def round11_build():
    if _lakefile_has_round11_target():
        proc = _run(["lake", "build", "Round11"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round11.lean"])
    assert proc.returncode == 0, (
        f"Round11 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND11_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round11_lean_build(round11_build):
    out = (round11_build.stdout + round11_build.stderr).strip()
    print(out)
    if _lakefile_has_round11_target():
        assert (
            "Build completed successfully" in round11_build.stdout
            or "Built Round11" in round11_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round11_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND11_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round11_leanfile_has_no_extra_axioms(round11_build, tmp_path):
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
        ROUND11_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round11TheoremProbe.lean"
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

    print("Round11 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
