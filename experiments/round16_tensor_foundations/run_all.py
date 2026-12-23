"""Deterministic driver for Round-16 Stage-A lane A1 (``tensor_foundations``).

Run from the repository root::

    python3 -m experiments.round16_tensor_foundations.run_all

Writes ``experiments/round16_tensor_foundations/data/results.json`` and
``experiments/round16_tensor_foundations/manifest.json``.  All arithmetic is
exact rational / integer / GF(2) / squarefree-radical arithmetic plus SHA-256
over deterministic ASCII JSON.  No RNG, wall clock, floating point or
sibling-lane imports.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List

from . import core

LANE = "round16_tensor_foundations"
OWNER = "round16-tensor-foundations"
ROUND = 16
COMMAND = "python3 -m experiments.round16_tensor_foundations.run_all"
TEST_COMMAND = "python3 -m pytest -q tests/test_round16_tensor_foundations.py"

LANE_DIR = Path(__file__).resolve().parent
REPO_ROOT = LANE_DIR.parents[1]
RESULTS_PATH = LANE_DIR / "data" / "results.json"
MANIFEST_PATH = LANE_DIR / "manifest.json"

OWNED_SOURCE_FILES = [
    "experiments/round16_tensor_foundations/__init__.py",
    "experiments/round16_tensor_foundations/core.py",
    "experiments/round16_tensor_foundations/run_all.py",
    "experiments/round16_tensor_foundations/notes.md",
    "experiments/round16_tensor_foundations/claims.tsv",
    "tests/test_round16_tensor_foundations.py",
]

CAPS: Dict[str, Any] = {
    "normal_form_count_grid": "e_ab,e_bc,e_ca,g in {0,1,2,3} (256 counts)",
    "distance_triples": ["(2,2,2)", "(3,4,5)", "(2,3,5)", "(1/2,3/5,7/10)"],
    "planar_polygons": 5,
    "edge_breakpoint_pairs": 7,
    "calibration_scales_t": [1, 2, 3, 4, 5, 6],
    "tensor_local_dimension_caps": {
        "diag4": 4,
        "matmul2": 4,
        "rule_ring_n": 3,
        "rule_steps": 1,
        "rule_group_size": 1,
    },
    "matroid_code_cases": 4,
    "matroid_cuts_tested": 60,
    "little_cw_d_tested": [3, 4, 5, 25],
    "little_cw_threshold_search_d_max": 100,
    "product_formula_examples": 5,
    "primary_source_provenance_entries": len(core.PRIMARY_SOURCE_PROVENANCE),
    "open_problems": len(core.OPEN_PROBLEMS),
}


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _item(name: str, passed: bool, detail: str) -> Dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def build_checks(sections: Dict[str, Any]) -> List[Dict[str, Any]]:
    planar = sections["planar_mean_width"]
    pricing = sections["pricing_and_normal_forms"]
    tensor = sections["tensor_and_spectral_sanity"]
    matroid = sections["graph_matroid_flattening"]
    arith = sections["arithmetic_and_adelic_checks"]

    items = [
        _item(
            "planar.all_polygon_mean_width_identities",
            planar["all_polygon_mean_width_identities"],
            "half-perimeter equals exact Cauchy edge projection integral on 5 rational polygons",
        ),
        _item(
            "planar.breakpoint_antiderivative_identity",
            planar["breakpoint_antiderivative_identity"],
            "exact squarefree-radical identity (a^2+b^2)/r = r at 7 edge vectors",
        ),
        _item(
            "planar.translation_invariance",
            planar["translation_invariance"],
            "W(S+7,-5)=W(S) on 3-4-5 triangle",
        ),
        _item(
            "planar.dilation_equivariance",
            planar["dilation_equivariance"],
            "W(2S)=2W(S) on 3-4-5 triangle",
        ),
        _item(
            "planar.monotonicity_under_inclusion",
            planar["monotonicity_under_inclusion"],
            "triangle hull contained in rectangle hull gives W_small<=W_large",
        ),
        _item(
            "planar.submodularity_intersecting",
            planar["submodularity_intersecting"],
            "W(A)+W(B)>=W(AuB)+W(AiB) on overlapping finite point sets",
        ),
        _item(
            "pricing.euclidean_identity_exhaustive",
            pricing["euclidean_identity_all"],
            "256 normal-form counts x 4 distance triples exact identity",
        ),
        _item(
            "pricing.general_pair_triple_s_form",
            pricing["general_price_s_form_all"],
            "p*sum(e)+c*g=(p/2)*sum(s)+(c-3p/2)*g exact on 256 counts",
        ),
        _item(
            "pricing.null_direction",
            pricing["null_direction"]["preserves_schmidt_ranks"]
            and pricing["null_direction"]["preserves_euclidean_price_all_distances"]
            and pricing["null_direction"]["matches"],
            "null direction (+u,+u,+u;-2u) preserves s and Euclidean price, shifts tripod by 2u/3",
        ),
        _item(
            "pricing.tripod_D_star_111",
            pricing["tripod"]["D_star_111_expected_8_over_3"],
            "D_*(1,1,1)=8/3 exact",
        ),
        _item(
            "pricing.tripod_defect_111",
            pricing["tripod"]["defect_111_expected_1_over_3"],
            "Euclidean leaf half perimeter 3 minus D_*=8/3 gives defect 1/3",
        ),
        _item(
            "pricing.tripod_identities",
            pricing["tripod"]["all_identities"],
            "D_*=sum(a)-h, decoder chain, and strict inequality below Euclidean leaf width on 3 rational triples",
        ),
        _item(
            "pricing.tripod_homogeneous",
            pricing["tripod"]["D_star_homogeneous"],
            "D_*(t a)=t D_*(a) on 3 rational triples",
        ),
        _item(
            "pricing.contact_ratio_9_over_4",
            pricing["tripod"]["contact_ratio_expected_9_over_4"],
            "6/(8/3)=9/4 exact",
        ),
        _item(
            "pricing.calibration_prices_t1_to_t6",
            pricing["calibration_all_expected"],
            "Rule 90 tripod 16t/3, Rule 102 tripod 6t, Euclidean 6t both",
        ),
        _item(
            "tensor.strassen_and_diag_decompositions",
            tensor["strassen"]["rank7_decomposition_matches_matmul2"]
            and tensor["strassen"]["diag4_decomposition_matches"],
            "explicit 7-term Strassen and 4-term diagonal decompositions reconstruct exact tensors",
        ),
        _item(
            "tensor.matmul2_diag4_flattening_ranks",
            tensor["strassen"]["matmul2_flattening_ranks"] == [4, 4, 4]
            and tensor["strassen"]["diag4_flattening_ranks"] == [4, 4, 4],
            "all party flattenings of <2,2,2> and diag_4 have rank 4",
        ),
        _item(
            "tensor.rule102_maps_to_matmul2",
            tensor["rule_normal_forms"]["rule102_maps_to_matmul2"],
            "cellwise (x,y)->(x,x^y) maps Rule 102 graph tensor to <2,2,2>",
        ),
        _item(
            "tensor.rule90_maps_to_4_diag4",
            tensor["rule_normal_forms"]["rule90_maps_to_4_diag4"],
            "cellwise Hadamard plus sign maps Rule 90 graph tensor to 4*diag_4",
        ),
        _item(
            "tensor.rule_flat_spectra_quarter",
            tensor["rule_normal_forms"]["rule90_all_flat_quarter"]
            and tensor["rule_normal_forms"]["rule102_all_flat_quarter"],
            "both rules have party flattening Gram 2*I_4, flat normalized squared spectrum 1/4",
        ),
        _item(
            "tensor.explicit_restrictions_exact",
            tensor["restriction_and_prices"]["pair_tensor_to_ghz_exact"]
            and tensor["restriction_and_prices"]["ghz_to_epr_exact"],
            "EPR_AB tensor EPR_AC -> GHZ and GHZ -> EPR_AB restrictions verified as exact arrays",
        ),
        _item(
            "tensor.flattening_rank_monotone",
            tensor["restriction_and_prices"]["flattening_rank_monotone"],
            "party flattening ranks do not increase under three explicit local restrictions",
        ),
        _item(
            "tensor.price_monotonicity_explicit_restrictions",
            tensor["restriction_and_prices"]["price_monotonicity_explicit_restrictions"],
            "Euclidean and tripod prices decrease along the explicit restrictions",
        ),
        _item(
            "tensor.spectral_point_axioms_flattening_rank",
            tensor["all_spectral_point_axioms"],
            "normalization, restriction monotonicity, tensor-product multiplicativity, direct-sum additivity",
        ),
        _item(
            "matroid.linear_flattening_connectivity_identity",
            matroid["all_identity_checks"],
            f"log2 flattening rank = dim proj_U C + dim proj_V C - k on {matroid['cuts_tested']} cuts / 4 codes",
        ),
        _item(
            "arithmetic.unit_triangle_mean_width",
            arith["unit_equilateral_half_perimeter"] == "3/2",
            "unit equilateral triangle normalized mean width 3/2",
        ),
        _item(
            "arithmetic.little_cw_cut_ranks_equal_d",
            arith["all_cut_ranks_equal_d"],
            "U(d) and diag_d both have all three party flattening ranks d for d=3,4,5,25",
        ),
        _item(
            "arithmetic.little_cw_decomposition",
            arith["little_cw_decomposition_terms_match"],
            "U(d) equals explicit 3(d-1)-term decomposition for d=2,3,4,5",
        ),
        _item(
            "arithmetic.little_cw_threshold_d25",
            arith["first_separating_d_strict_price"] == 25,
            "27(d-1)^2 < d^3 first holds at d=25",
        ),
        _item(
            "adelic.product_formula_examples",
            arith["product_formula_all_zero"],
            "formal finite/archimedean log-prime coefficients sum to zero for 5 rationals",
        ),
        _item(
            "adelic.local_diag_loss_examples",
            arith["local_diag_loss_all_match"],
            "loss log(2/(1+p^{-m lambda})) exact for 3 local examples",
        ),
    ]
    return items


def build_results() -> Dict[str, Any]:
    planar = core.planar_mean_width_checks()
    pricing = core.pricing_checks()
    tensor = core.tensor_checks()
    matroid = core.matroid_flattening_checks()
    arith = core.arithmetic_checks()

    sections: Dict[str, Any] = {
        "planar_mean_width": planar,
        "pricing_and_normal_forms": pricing,
        "tensor_and_spectral_sanity": tensor,
        "graph_matroid_flattening": matroid,
        "arithmetic_and_adelic_checks": arith,
    }
    check_items = build_checks(sections)
    failed = [item["name"] for item in check_items if not item["passed"]]

    results: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "evidence_type": (
            "exact rational (Fraction), integer, GF(2) and squarefree-radical "
            "arithmetic; deterministic JSON; no floating point, randomness, wall "
            "clock or sibling-lane imports"
        ),
        "conventions": {
            "tensor_field": "tensors are exact over Q (the integer/rational specialisation of C) unless a GF(2) support code is named",
            "prices": "logarithmic prices H=log2 F for spectral points F; additive under tensor product and monotone under restriction",
            "planar_mean_width": "W(S)=sqrt(2*pi)*E max_{s in S}<g,s>; for a planar convex polygon half its perimeter; segment length; singleton 0",
            "tripod_arms": "three tips of arms a_i at pairwise distances a_i+a_j; unit-arm tripod has distances 2 and D_*=8/3",
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring_convention": "ring cell i bit i, cell 0 leftmost; ring neighbours i-1,i+1 mod N; open blocks declared",
            "labels": "proved, independently reproduced, numerically supported, conjectural, refuted",
        },
        "definitions": {
            "restriction": "S <= T iff S=(tensor of local linear maps at each party)T; local maps may be non-invertible",
            "spectral_point": "F(0)=0, F(1)=1, monotone under restriction, F(X tensor Y)=F(X)F(Y), F(X direct_sum Y)=F(X)+F(Y)",
            "asymptotic_rank": "R_asy(T)=lim_n R(T^{tensor n})^{1/n}; exact/border/asymptotic rank kept separate",
            "diagonal_shared_label": "Delta_S(q)=sum_{j=1}^q tensor_{s in S} e_j",
            "wire": "two-party diagonal E_ab(q)=Delta_{ab}(q); binary wire price equals distance",
            "graph_tensor": "product of edge wires on a graph with edge dimensions; CA graph tensor = indicator of x->y relation",
            "tripod_functional": "D_*(a)=a1+a2+a3-(1/a1+1/a2+1/a3)^{-1}, reciprocal term 0 if some a_i=0",
            "two_error_model": "Y=Z+G+L with Z dyadic (b denominator bits), G entrywise divisible by 2^q, L small Frobenius/infinity error",
            "places_and_height": "number field K, weights n_v=[K_v:Q_{v0}]/[K:Q], h_infinity(T)=(1/[K:Q]) sum_embeddings log||sigma T||_F",
        },
        "source_provenance": {
            "primary_fetched_documents": core.PRIMARY_SOURCE_PROVENANCE,
            "repo_context_read": [
                "context.md",
                "ROUND16_BRIEF.md",
                "LANE_BOARD_ROUND16.md",
                "BRIEF.md sections Tensor geometry / Matroids and information / Scale it / Experiment A-D",
                "sources.md sections OpenAI Euclidean, nine fourths/tripod, Alder-Strassen, tensor context",
                "sources/lane4_findings.md and sources/lane4_sources.md",
                "sources/round3_findings.md",
                "experiments/geometry/notes.md and round2_notes.md",
                "experiments/geometry/ranks.py, geometry_measure.py, normal_forms.py, tripod.py, tensors.py, restrictions.py",
                "report.md and report_round3.md relevant tensor-geometry sections",
            ],
            "provenance_note": (
                "Primary URLs were fetched during this Stage-A lane and their "
                "SHA-256 digests recorded here as deterministic provenance.  The "
                "fetched files themselves are not committed.  Source-audit lane A2 "
                "owns primary-source priority/versions; this lane reproduces exact "
                "statement architecture and supporting algebra only."
            ),
        },
        "sections": sections,
        "invariant_inventory": core.INVARIANT_INVENTORY,
        "proof_gap_register": core.PROOF_GAP_REGISTER,
        "open_problems": core.OPEN_PROBLEMS,
        "checks": {
            "total": len(check_items),
            "failed": len(failed),
            "failed_names": failed,
            "items": check_items,
        },
        "summary": {
            "checks_total": len(check_items),
            "checks_failed": len(failed),
            "invariant_inventory_count": len(core.INVARIANT_INVENTORY),
            "proof_gap_count": len(core.PROOF_GAP_REGISTER),
            "open_problem_count": len(core.OPEN_PROBLEMS),
            "primary_source_provenance_count": len(core.PRIMARY_SOURCE_PROVENANCE),
            "normal_form_counts_checked": pricing["normal_form_count_grid_checked"],
            "matroid_cuts_tested": matroid["cuts_tested"],
            "little_cw_first_separating_d": arith["first_separating_d_strict_price"],
            "calibration_rule90_tripod_t1": pricing["calibration"]["1"]["rule90_tripod"],
            "calibration_rule102_tripod_t1": pricing["calibration"]["1"]["rule102_tripod"],
            "tripod_D_star_111": pricing["tripod"]["D_star_111"],
            "euclidean_leaf_half_perimeter_111": pricing["tripod"]["euclidean_leaf_111"],
        },
        "bounded_scope": (
            "Stage-A understanding lane.  All code checks are exact finite "
            "identities/certificates under the declared caps; bounded computation "
            "never proves asymptotic or unbounded statements.  Source theorem "
            "statements are reconstructed with their original hypotheses and "
            "conditionality (notably omega_F=9/4 and tripod contact remain "
            "conditional on the unverified Nov 24 preprint).  No new positive "
            "discovery, algorithmic improvement, physical/quantum/SR/agency claim, "
            "or adelic model for Boolean CA is asserted."
        ),
    }
    return results


def write_outputs(results: Dict[str, Any]) -> Dict[str, Any]:
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULTS_PATH.write_text(
        json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    results_bytes = RESULTS_PATH.stat().st_size
    results_sha = _sha256_file(RESULTS_PATH)

    source_sha256: Dict[str, Any] = {}
    missing: List[str] = []
    for rel in OWNED_SOURCE_FILES:
        path = REPO_ROOT / rel
        if not path.exists():
            missing.append(rel)
            source_sha256[rel] = None
        else:
            source_sha256[rel] = _sha256_file(path)

    manifest: Dict[str, Any] = {
        "lane": LANE,
        "owner": OWNER,
        "round": ROUND,
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_sha256,
        "missing_source_files": missing,
        "command": COMMAND,
        "test_command": TEST_COMMAND,
        "parameters": CAPS,
        "evidence_type": results["evidence_type"],
        "invariant_count": len(results["invariant_inventory"]),
        "proof_gap_count": len(results["proof_gap_register"]),
        "open_problem_count": len(results["open_problems"]),
        "check_count": results["checks"]["total"],
        "check_failures": results["checks"]["failed"],
        "claim_file": "claims.tsv",
        "claim_count": sum(
            1
            for line in (LANE_DIR / "claims.tsv")
            .read_text(encoding="utf-8")
            .strip()
            .split("\n")[1:]
            if line.strip()
        )
        if (LANE_DIR / "claims.tsv").exists()
        else 0,
    }
    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> None:
    results = build_results()
    write_outputs(results)
    print("lane:", LANE)
    print("checks:", results["checks"]["total"], "failed:", results["checks"]["failed"])
    print(
        "invariants:",
        len(results["invariant_inventory"]),
        "proof_gaps:",
        len(results["proof_gap_register"]),
        "open_problems:",
        len(results["open_problems"]),
    )
    print("summary:", json.dumps(results["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
