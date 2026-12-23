"""Checker for the Round-16 Lean tensor-geometry core.

Run from the repository root:
    python3 -m pytest -q tests/test_round16_lean.py

The test compiles `proofs/lean/Round16.lean` with Lean 4.37.1 core (no
Mathlib) after building its `Contextual` dependency, discovers every public
`theorem` declared in the file, probes each fully qualified theorem name with
`#check`, and verifies that all public results do not depend on `sorryAx`.

The lean-tensor-geometry lane owns only `proofs/lean/Round16.lean`,
`proofs/lean/round16/` and this test file, so no `[[lean_lib]] Round16` target
is added to `proofs/lean/lakefile.toml`; the direct compile uses
`lake env lean`.  If a later integration step adds the Lake target, the helper
prefers `lake build Round16`.

`Round16.lean` also contains private auxiliary lemmas which are checked by the
compiler (no `sorryAx`) but are not part of the public theorem inventory probed
below.
"""

import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND16_LEAN = LEAN_DIR / "Round16.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"

EXPECTED_THEOREM_COUNT = 45

MAIN_THEOREMS = [
    "ContextualProofs.Round16.spectral_antisymm",
    "ContextualProofs.Round16.spectral_tensor_mono",
    "ContextualProofs.Round16.spectral_tensor_power_value",
    "ContextualProofs.Round16.spectral_tensor_power_restrict",
    "ContextualProofs.Round16.spectral_tensor_power_mono",
    "ContextualProofs.Round16.spectral_diag_restrict_le_nat",
    "ContextualProofs.Round16.spectral_diag_directSum_value",
    "ContextualProofs.Round16.spectral_le_diag",
    "ContextualProofs.Round16.spectral_diag_le",
    "ContextualProofs.Round16.spectral_ordinary_sum_bound",
    "ContextualProofs.Round16.spectral_diag_power_bound",
    "ContextualProofs.Round16.schmidt_null_shift",
    "ContextualProofs.Round16.euclid_price_schmidt_identity",
    "ContextualProofs.Round16.euclid_price_blind_null_direction",
    "ContextualProofs.Round16.pair_triple_price_schmidt_identity",
    "ContextualProofs.Round16.general_null_direction_price_change",
    "ContextualProofs.Round16.euclid_blindness_iff_triple_rate",
    "ContextualProofs.Round16.calibration_pair_equal_schmidt",
    "ContextualProofs.Round16.calibration_pair_equal_euclid_price_general",
    "ContextualProofs.Round16.calibration_pair_tripod_prices",
    "ContextualProofs.Round16.tripod_price_schmidt_form",
    "ContextualProofs.Round16.euclid_flat_price_schmidt_form",
    "ContextualProofs.Round16.local_ranks_insufficient_for_triple_bit",
    "ContextualProofs.Round16.dstar_unit_tripod",
    "ContextualProofs.Round16.unit_tripod_euclid_defect",
    "ContextualProofs.Round16.dstar_symmetric",
    "ContextualProofs.Round16.dstar_homogeneous",
    "ContextualProofs.Round16.dstar_le_arm_sum",
    "ContextualProofs.Round16.harmonic3_le_of_le",
    "ContextualProofs.Round16.dstar_ge_two_largest",
    "ContextualProofs.Round16.omega_lower_from_tripod_bound",
    "ContextualProofs.Round16.omega_lower_from_euclid_bound",
    "ContextualProofs.Round16.tripod_boundary_exponent_ratios",
    "ContextualProofs.Round16.four_party_rectangle_price_separation",
    "ContextualProofs.Round16.no_symmetric_linear_pair_formula_four_points",
    "ContextualProofs.Round16.cardSet_valuation_identity",
    "ContextualProofs.Round16.cardSet_mono",
    "ContextualProofs.Round16.cut_integral_direct_sum_obstruction",
    "ContextualProofs.Round16.rule90_linear_xor",
    "ContextualProofs.Round16.rule102_linear_xor",
    "ContextualProofs.Round16.rule170_linear_xor",
    "ContextualProofs.Round16.rule90_squared",
    "ContextualProofs.Round16.rule90_fourth",
    "ContextualProofs.Round16.rule170_iterate",
    "ContextualProofs.Round16.matId2_min_rank_two",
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
    """Return fully qualified names of all public theorems in Round16.lean."""
    source = _strip_block_comments(ROUND16_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round16_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round16"', lakefile))


@pytest.fixture(scope="module")
def round16_build():
    if _lakefile_has_round16_target():
        proc = _run(["lake", "build", "Round16"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round16.lean"])
    assert proc.returncode == 0, (
        f"Round16 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND16_LEAN.exists()
    return proc


def _assert_no_sorry_in_probe(proc):
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
    return output


def test_round16_lean_build(round16_build):
    out = (round16_build.stdout + round16_build.stderr).strip()
    print(out)
    if _lakefile_has_round16_target():
        assert (
            "Build completed successfully" in round16_build.stdout
            or "Built Round16" in round16_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round16_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND16_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round16_leanfile_has_no_extra_axioms(round16_build, tmp_path):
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
        ROUND16_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round16TheoremProbe.lean"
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

    print("Round16 theorem names:")
    for name in theorem_names:
        print(f"  {name}")
    print("Main theorem axiom reports:")
    for line in proc.stdout.splitlines():
        if "axioms" in line.lower() or "sorryAx" in line:
            print(f"  {line}")
