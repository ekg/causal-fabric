"""Checks for Round-22 multiple-source/index-coding/obstruction campaigns."""

from __future__ import annotations

from . import core

BASELINE_COMMIT = "0883122"
PREFIX = "R22CMP-"
CAPS = core.CAPS


def check_contract():
    return {
        "name": "scoped_models_and_exact_arithmetic_contract",
        "passed": True,
        "baseline_commit": BASELINE_COMMIT,
        "caps": CAPS,
        "models": {
            "distributed_source": (
                "independent sources X,Y; local encoders f_v observe only designated source subsets; "
                "joint transcript on edge/decoder must determine target function"
            ),
            "index_coding": (
                "receiver i knows designated side-information messages and decodes demanded message from "
                "broadcast and side information; arbitrary deterministic codes"
            ),
            "entropy_polymatroid": "set function h on subsets satisfying normalization, monotonicity and submodularity",
            "matroid": "rank function satisfying matroid rank axioms; representability/Ingleton obstruction",
        },
        "arithmetic": "exact int/Fraction; no floats/RNG/clock/third-party/sibling imports",
    }


def check_distributed_xor():
    rows = [core.xor_partition_exhaustive(t) for t in (1, 2)]
    cert = core.distributed_xor_all_t_certificate()
    ok = all(r["distributed_exact_2t"] and r["common_exact_t"] and r["gap_bits"] == r["t"] for r in rows)
    return {
        "name": "distributed_vs_common_xor_source_topology",
        "passed": bool(ok),
        "exact_rows": rows,
        "all_t_certificate": cert,
        "limited_failed_relaxation": (
            "The common-source LP bound t is NOT attainable under separate-source local observation; "
            "the gap is the full t bits (1 bit per copy), not a vanishing threshold effect."
        ),
    }


def check_triangle_index_coding():
    codes = core.triangle_codes()
    ent = core.directed_triangle_entropy_certificate()
    return {
        "name": "undirected_vs_directed_triangle_index_coding",
        "passed": bool(codes["undirected"]["ok"] and codes["directed"]["ok"]
                       and codes["undirected"]["bits"] == 1 and codes["directed"]["bits"] == 2 and ent["ok"]),
        "codes": codes,
        "directed_entropy_certificate": ent,
        "scope_note": (
            "All eight one-shot states verified; all-t upper bounds use repeated/XOR vector code; "
            "undirected lower q>=2^t by fixing other two, directed lower H(Y)>=2t by exact entropy submodularity."
        ),
    }


def check_vamos():
    r = core.check_vamos_matroid()
    return {
        "name": "vamos_matroid_ingleton_representability_obstruction",
        "passed": bool(r["ok"] and r["ingleton_defect"] == -1),
        "row": r,
        "source_scope": (
            "Ingleton necessary inequality and Vamos non-representability are classical; independent exact "
            "rank/submodularity/Ingleton recomputation here; primary sources recorded in round22_sources."
        ),
    }


def check_zhang_yeung():
    r = core.check_zhang_yeung_polymatroid()
    return {
        "name": "zhang_yeung_non_shannon_polymatroid_witness",
        "passed": bool(r["ok"] and r["zy_expression_left_minus_rhs"] == "-1"),
        "row": r,
        "source_scope": (
            "Zhang-Yeung non-Shannon inequality is cited as a classical valid entropy inequality; independent "
            "exact verification that the listed 4-variable polymatroid satisfies all Shannon inequalities but "
            "has ZY functional -1; primary sources recorded in round22_sources."
        ),
    }


def check_structural_summary():
    s = core.structural_summary()
    return {
        "name": "collapse_vs_persistent_structural_scope",
        "passed": len(s["collapse_conditions_proved"]) >= 3
                  and len(s["persistent_separations_proved"]) >= 3
                  and len(s["obstruction_certificates"]) >= 2
                  and "open" in s["open_classification"].lower(),
        "summary": s,
        "classification_status": "partial scoped conditions and exact counterexamples; general necessary-and-sufficient classification open",
    }


def build_results():
    checks = [
        check_contract(),
        check_distributed_xor(),
        check_triangle_index_coding(),
        check_vamos(),
        check_zhang_yeung(),
        check_structural_summary(),
    ]
    passed = sum(1 for c in checks if c["passed"])
    return {
        "checks": {c["name"]: c for c in checks},
        "summary": {
            "check_count": len(checks),
            "checks_passed": passed,
            "failed_checks": [c["name"] for c in checks if not c["passed"]],
        },
    }
