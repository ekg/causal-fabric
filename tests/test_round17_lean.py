"""Checker for the Round-17 Lean tensor-geometry core.

Run from the repository root:
    python3 -m pytest -q tests/test_round17_lean.py

The test compiles `proofs/lean/Round17.lean` with Lean 4.37.1 core (no
Mathlib), discovers every public `theorem` declared in the file, probes each
fully qualified theorem name with `#check`, verifies that all public results
depend only on `propext`, `Classical.choice`, `Quot.sound` (never `sorryAx`),
and checks the Round-17 claim ledger columns.

The lean17 lane owns only `proofs/lean/Round17.lean`,
`proofs/lean/round17/{claims.tsv,notes.md}` and this test file, so no
`[[lean_lib]] Round17` target is added to `proofs/lean/lakefile.toml`; the
direct compile uses `lake env lean` after `lake build Contextual`.
"""

import csv
import re
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
LEAN_DIR = REPO_ROOT / "proofs" / "lean"
ROUND17_LEAN = LEAN_DIR / "Round17.lean"
LAKEFILE = LEAN_DIR / "lakefile.toml"
CLAIMS = LEAN_DIR / "round17" / "claims.tsv"
NOTES = LEAN_DIR / "round17" / "notes.md"

EXPECTED_THEOREM_COUNT = 43

MAIN_THEOREMS = [
    "ContextualProofs.Round17.scalar_zonotope_support_identity",
    "ContextualProofs.Round17.scalar_oriented_support_identity",
    "ContextualProofs.Round17.vec2_dot_sub",
    "ContextualProofs.Round17.vec2_oriented_edges_sum_zero",
    "ContextualProofs.Round17.vec2_zonotope_support_translate",
    "ContextualProofs.Round17.vec2_oriented_support_eq_diffbody",
    "ContextualProofs.Round17.tri345_sq_dists_int",
    "ContextualProofs.Round17.tri345_half_perimeter",
    "ContextualProofs.Round17.tri345_fourier_integer_certificate",
    "ContextualProofs.Round17.quad_fan_half_perimeter_cleared",
    "ContextualProofs.Round17.pentagon_fan_half_perimeter_cleared",
    "ContextualProofs.Round17.conjecture_F_triangle_forcing",
    "ContextualProofs.Round17.conjecture_F_triangle_equality_iff",
    "ContextualProofs.Round17.tetra_width_and_exposed_values_int",
    "ContextualProofs.Round17.tetra_facet_not_centrally_symmetric_int",
    "ContextualProofs.Round17.profiles_d3_equal",
    "ContextualProofs.Round17.profiles_d2_differ",
    "ContextualProofs.Round17.gram_weight_sum_general",
    "ContextualProofs.Round17.normalized_weight_sum_one",
    "ContextualProofs.Round17.d3_flat_weight_identity",
    "ContextualProofs.Round17.gramA_U2_exact",
    "ContextualProofs.Round17.gramA_Y2_exact",
    "ContextualProofs.Round17.gramA_U3_exact",
    "ContextualProofs.Round17.gramA_Y3_exact",
    "ContextualProofs.Round17.scale_gram_homogeneous",
    "ContextualProofs.Round17.scaleTensor2_comp",
    "ContextualProofs.Round17.scaleTensor2_inv",
    "ContextualProofs.Round17.price_eq_of_mutual_restriction",
    "ContextualProofs.Round17.price_scale_invariant",
    "ContextualProofs.Round17.conditional_price_gap",
    "ContextualProofs.Round17.sliceU3_rank_one_forces_zero",
    "ContextualProofs.Round17.threshold_polynomial_24_25",
    "ContextualProofs.Round17.threshold_difference_factor",
    "ContextualProofs.Round17.threshold_polynomial_ge_25",
    "ContextualProofs.Round17.entropy_polynomial_factor",
    "ContextualProofs.Round17.entropy_U2_certificate",
    "ContextualProofs.Round17.complete_profile_d3_multiplicities",
    "ContextualProofs.Round17.flat_spectrum_multiplicity_identity",
    "ContextualProofs.Round17.code_duality_connectivity_identity",
    "ContextualProofs.Round17.local_filter_vs_orthogonal_certificate",
    "ContextualProofs.Round17.complete_labeled_partitions_four",
    "ContextualProofs.Round17.support_union_min_identity",
    "ContextualProofs.Round17.square_split_support_identity",
]

CLAIM_COLUMNS = [
    "id",
    "claim",
    "status",
    "evidence",
    "source",
    "assumptions",
    "strongest_objection",
    "owner",
    "round",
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
    """Return fully qualified names of all public theorems in Round17.lean."""
    source = _strip_block_comments(ROUND17_LEAN.read_text(encoding="utf-8"))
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


def _lakefile_has_round17_target() -> bool:
    lakefile = LAKEFILE.read_text(encoding="utf-8")
    return bool(re.search(r'name\s*=\s*"Round17"', lakefile))


@pytest.fixture(scope="module")
def round17_build():
    if _lakefile_has_round17_target():
        proc = _run(["lake", "build", "Round17"])
    else:
        deps = _run(["lake", "build", "Contextual"])
        assert deps.returncode == 0, (
            f"dependency build failed:\nSTDOUT:\n{deps.stdout}\nSTDERR:\n{deps.stderr}"
        )
        proc = _run(["lake", "env", "lean", "Round17.lean"])
    assert proc.returncode == 0, (
        f"Round17 build failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    combined = (proc.stdout + proc.stderr).lower()
    assert "error" not in combined, combined
    assert ROUND17_LEAN.exists()
    return proc


def test_round17_lean_build(round17_build):
    out = (round17_build.stdout + round17_build.stderr).strip()
    print(out)
    if _lakefile_has_round17_target():
        assert (
            "Build completed successfully" in round17_build.stdout
            or "Built Round17" in round17_build.stdout
        )
    else:
        assert "error" not in out.lower()


def test_round17_imports_no_mathlib_or_sorry():
    source = _strip_block_comments(ROUND17_LEAN.read_text(encoding="utf-8"))
    assert "import Mathlib" not in source
    assert "import Std" not in source
    assert "sorry" not in source
    assert "admit" not in source
    assert "import Contextual" in source


def test_round17_theorem_inventory_and_axioms(round17_build, tmp_path):
    theorem_names = _declared_theorem_names()
    assert len(theorem_names) == EXPECTED_THEOREM_COUNT, theorem_names
    assert set(theorem_names) == set(MAIN_THEOREMS)

    lines: list[str] = []
    for name in theorem_names:
        lines.append(f"#check @{name}")
    lines.append("")
    for name in theorem_names:
        lines.append(f"#print axioms {name}")
    probe_source = (
        ROUND17_LEAN.read_text(encoding="utf-8")
        + "\n\n"
        + "\n".join(lines)
        + "\n"
    )
    probe = tmp_path / "Round17TheoremProbe.lean"
    probe.write_text(probe_source, encoding="utf-8")

    proc = _run(["lake", "env", "lean", str(probe)])
    assert proc.returncode == 0, (
        f"theorem probe failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    output = proc.stdout + proc.stderr
    assert "sorryAx" not in output, output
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


def test_round17_claims_ledger_schema():
    assert CLAIMS.exists()
    assert NOTES.exists()
    with CLAIMS.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == CLAIM_COLUMNS, reader.fieldnames
        rows = list(reader)
    assert rows, "claims.tsv is empty"
    ids = [row["id"].strip() for row in rows]
    assert len(ids) == len(set(ids)), ids
    for row in rows:
        assert row["id"].strip()
        assert row["claim"].strip()
        assert row["status"].strip() in {
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        }
        assert row["evidence"].strip()
        assert row["source"].strip()
        assert row["assumptions"].strip()
        assert row["strongest_objection"].strip()
        assert row["owner"].strip() == "round17-lean"
        assert row["round"].strip() == "17"
    all_evidence = "\n".join(row["evidence"] for row in rows)
    for name in MAIN_THEOREMS:
        short = name.split(".")[-1]
        assert short in all_evidence, f"theorem {short} missing from claims.tsv evidence"
