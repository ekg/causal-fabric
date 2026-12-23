"""Deterministic driver for Round-17 lane cw.

Run from the repository root::

    python3 -m experiments.round17_cw.run_all

Writes ``data/results.json`` and ``manifest.json`` inside this lane directory.
All arithmetic is exact; no floating point, randomness or wall-clock value
enters either output file.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import core

LANE_DIR = Path(__file__).resolve().parent
ROOT = LANE_DIR.parents[1]
RESULTS_FILE = LANE_DIR / "data" / "results.json"
MANIFEST_FILE = LANE_DIR / "manifest.json"

SOURCE_FILES = (
    "experiments/round17_cw/__init__.py",
    "experiments/round17_cw/core.py",
    "experiments/round17_cw/run_all.py",
    "experiments/round17_cw/notes.md",
    "experiments/round17_cw/claims.tsv",
    "tests/test_round17_cw.py",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_results() -> Dict[str, object]:
    log = core.CheckLog()

    equivalence = core.equivalence_checks(log)
    logical_d3 = core.symmetric_identification_and_d3(log)
    spectra = core.spectra_checks(log)
    d_equivalence = core.D_equivalence_checks(log)
    substitution_m = core.substitution_m_checks(log)
    koszul = core.koszul_K1_checks(log)
    border_degeneration = core.border_rank_degeneration_checks(log)
    small_rank = core.small_rank_checks(log)
    support_quantum = core.support_quantum_checks(log)
    asymptotic = core.asymptotic_checks(log)
    balanced_d3 = core.balanced_d3_checks(log)
    subrank_small = core.subrank_small_checks(log)
    ordinary_sum = core.ordinary_sum_checks(log)
    discrepancies = core.discrepancy_record(log)

    parameters = {
        "equivalence_d_max": 8,
        "spectra_d_max": 8,
        "mu_slice_d_max": 8,
        "koszul_K1_d_max": 8,
        "border_degeneration_q_max": 6,
        "support_quantum_d_max": 10,
        "asymptotic_d_max": 10,
        "ordinary_sum_scan_d_max": 200,
        "field_conventions": {
            "U_d": "Q entries (0/1 tensor); all data 0/1",
            "rank_C": "complex tensor rank; exact Q(i) certificate for U_3",
            "border_rank": "C / algebraically closed characteristic 0; explicit upper certificates over Q(eps)",
            "Euclidean_price": "R (planar Euclidean placement); ordinary-sum bound cited from Round-16 source reconstruction",
        },
        "arithmetic": "exact integers, Fraction, Q(i) pairs, rational Laurent polynomials in eps, exact RREF over Q; no floating point",
    }

    results: Dict[str, object] = {
        "lane": "round17_cw",
        "round": 17,
        "owner": "round17-cw",
        "title": "Small Coppersmith-Winograd tensors, U_d equivalence, rank/border/subrank/support-functionals, balanced d=3, ordinary-sum threshold",
        "conventions": {
            "U_d": "sum_{j=1}^{d-1} (|0,j,j> + |j,0,j> + |j,j,0>) in (C^d)^{otimes 3}",
            "T_cw,q": "sum_{j=1}^q (a_0 otimes b_j otimes c_j + a_j otimes b_0 otimes c_j + a_j otimes b_j otimes c_0) in (C^{q+1})^{otimes 3}; U_d = T_{cw,d-1}",
            "big T_CW,q": "T_cw,q plus a_0 b_0 c_{q+1} + a_0 b_{q+1} c_0 + a_{q+1} b_0 c_0 in (C^{q+2})^{otimes 3}",
            "Y_d": "sum_{j=0}^{d-1} |j,j,j>",
            "D_d": "sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{d-1} |j,j,j>; one-party Gram diag(d-1,2,...,2)",
            "rank_hierarchy": "exact rank R >= border rank R_ >= asymptotic rank R~; subrank Q <= asymptotic subrank Q~",
            "restriction_preorder": "S <= T iff S = (otimes local linear maps) T",
            "log_base": "all entropies/prices in bits (log2)",
        },
        "parameters": parameters,
        "summary": {
            "identification": "U_d = T_cw,d-1 (q=d-1); U_2 = three-qubit W (up to bit flips); d=3 U_3 isomorphic over Q(i) to type tensor D_(1,1,1); big T_CW,q is a distinct tensor in dimension q+2",
            "border_rank": "R_(U_2)=2; R_(U_d)=d+1=q+2 for all d>=3 (upper explicit q+2-term degeneration; lower substitution m(U_d)=2 and Koszul K_1 rank d^2-1)",
            "rank": "rank(U_2)=3; rank_C(U_3)=4 exact (explicit Q(i) rank-4 decomposition); q+2 <= rank_C(U_{q+1}) <= 2q for q>=2 (Waring rank 2q, Carlini et al Prop 4.4); exact open q>=3",
            "support_quantum": "uniform zeta = 3((d-1)/2)^{2/3} = (27(d-1)^2/4)^{1/3}; equals flattening rank d iff d=3 by 4d^3-27(d-1)^2=(d-3)^2(4d-3); all singleton theta values =3 at d=3",
            "asymptotic": "R~(U_2)=2; R~(U_3) open in [3,3.931) (Alman-Li upper; R~=3 implies omega=2), R~(U_d) open in [d,d+1-delta_d) for d>=4; Q~(U_2)=(27/4)^{1/3}, Q~(U_3)=3 exact, d>=4 bounded 2<=Q~<=3((d-1)/2)^{2/3}; i(U_3) bounds open (2i in [2, 2 log2(3.931)/log2 3)), no exact barrier improvement",
            "balanced_d3": "U_3 and D_3 (equiv Y_3) balanced with identical flat spectra (1/3,1/3,1/3); separated by exact rank 4 vs 3, border rank, asymptotic rank, single-copy subrank 2 vs 3; not by any singleton support/quantum functional (all 3); Euclidean price open",
            "ordinary_sum": "wire bound H_E(U_d) <= log2(d-1)+(3/2)log2 3 vs H_E(Y_d)=(3/2)log2 d; strict iff d^3>27(d-1)^2; exact threshold d=25, all d>=25 (scan to 200 plus monotonicity proof); actual Euclidean threshold open; uniform spectral point slack exactly 1 bit; shared-label product LP cannot beat (3/2)log2 d",
            "source_discrepancy": "Landsberg-Michalek Prop 7.1 / Landsberg book Prop 5.5.1.1 claim rank(T_{q,cw})=2q+1; refuted at q=2 by exact rank-4 decomposition of U_3 and incompatible with Waring rank 2q for all q>=2; CGLV border formula q+2 has q=1 exception",
        },
        "equivalence": equivalence,
        "d3_isomorphism_and_rank4": logical_d3,
        "spectra": spectra,
        "D_equivalence": d_equivalence,
        "small_rank": small_rank,
        "border_rank": {
            "substitution_m": substitution_m,
            "koszul_K1": koszul,
            "explicit_degenerations": border_degeneration,
            "exact_values": {
                "d=2": 2,
                "d>=3": "d+1 = q+2",
                "proof_lower": "Blaser-Lysikov Corollary 13 substitution bound with m(U_d)=min(2,d-1); independent Koszul K_1 rank d^2-1 giving ceil((d^2-1)/(d-1))=d+1",
                "proof_upper": "q+2-term rank-one degeneration: Blaser-Lysikov eq. (2) projected e^{[2]}->0, verified exactly in Q(eps); 2-term degeneration for d=2",
            },
        },
        "support_quantum_functionals": support_quantum,
        "asymptotic_invariants": asymptotic,
        "subrank_small": subrank_small,
        "balanced_d3": balanced_d3,
        "ordinary_sum_bound": ordinary_sum,
        "discrepancies": discrepancies,
        "open_questions": core.open_questions(),
        "literature": core.literature_metadata(),
        "checks": log.items,
        "check_count": log.count(),
        "check_failures": log.failures(),
    }
    return results


def serialize_results(results: Dict[str, object]) -> str:
    return json.dumps(results, indent=1, sort_keys=True, ensure_ascii=True) + "\n"


def main() -> None:
    RESULTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    results = build_results()
    payload = serialize_results(results)
    RESULTS_FILE.write_text(payload, encoding="utf-8")
    results_bytes = RESULTS_FILE.stat().st_size
    results_sha = sha256_file(RESULTS_FILE)

    claim_count = 0
    claims_path = LANE_DIR / "claims.tsv"
    if claims_path.exists():
        with claims_path.open(newline="", encoding="utf-8") as fh:
            claim_count = sum(1 for _ in csv.DictReader(fh, delimiter="\t"))

    source_sha: Dict[str, str] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if path.exists():
            source_sha[rel] = sha256_file(path)
        else:
            source_sha[rel] = "MISSING"

    manifest = {
        "lane": "round17_cw",
        "owner": "round17-cw",
        "round": 17,
        "command": "python3 -m experiments.round17_cw.run_all",
        "test_command": "python3 -m pytest -q tests/test_round17_cw.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_sha,
        "parameters": results["parameters"],
        "check_count": results["check_count"],
        "check_failures": results["check_failures"],
        "claim_count": claim_count,
        "claim_file": "claims.tsv",
        "notes_file": "notes.md",
        "evidence_type": "exact integers/Fractions/Q(i)/rational polynomials in epsilon/RREF over Q; no floating point, no randomness, no wall clock",
        "primary_sources": results["literature"],
    }
    MANIFEST_FILE.write_text(json.dumps(manifest, indent=1, sort_keys=True, ensure_ascii=True) + "\n", encoding="utf-8")
    print(f"wrote {RESULTS_FILE.relative_to(ROOT)} ({results_bytes} bytes, results_sha256 {results_sha})")
    print(f"checks: {results['check_count']} failures: {results['check_failures']}; claims: {claim_count}")


if __name__ == "__main__":
    main()
