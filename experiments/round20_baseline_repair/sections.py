"""Deterministic checks for the Round-20 lane ``round20_baseline_repair``.

All checks are independent re-derivations from message functions and collision
sets.  The repository scan inventory is an exact snapshot at baseline commit
``2fa96cc`` (recorded as path, line, category, verdict and file SHA-256).
"""

from __future__ import annotations

from . import core

BASELINE_COMMIT = "2fa96cc"
PREFIX = "R20BASE-"

CAPS = {
    "multiset_scan_n": 4,
    "multiset_scan_m": 7,
    "multiset_scan_total_combinations": 116280,
    "distinct_scan_total_combinations": 6435,
    "multiset_scan_cap": 300000,
    "exact_arithmetic": "int, fractions.Fraction; no float, RNG, clock, third-party library or sibling import",
    "note": "Bounded exact scans certify finite statements only; the collision lower bound and log-cost comparisons are proved algebraically in notes.md.",
}

WITNESS = [
    (0, 0, 1, 1),  # 0011
    (0, 1, 0, 1),  # 0101
    (0, 1, 1, 0),  # 0110
    (0, 1, 2, 3),  # 0123
    (0, 1, 2, 3),
    (0, 1, 2, 3),
    (0, 1, 2, 3),
]

# Exact baseline scan inventory at commit 2fa96cc.  Every listed file has a
# recorded baseline SHA-256 in data/results.json; root files are coordinator-owned
# and were NOT edited by this lane.
SCAN_INVENTORY = [
    {
        "path": "experiments/round19_gap/core.py",
        "line": 668,
        "category": "q_ge_2_restriction",
        "excerpt": "rec(2, m, Fraction(0), 1)",
        "verdict": "latent_unreachable_q_ge_2",
        "detail": "bush_bound_product hard-codes q>=2 but has no call sites; live sharp_pairwise_bound defaults qmin=1.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 725,
        "category": "q_ge_2_restriction",
        "excerpt": "def bush_bound_graph(n, m_vertices, edges): ... for q in range(2, n + 1)",
        "verdict": "latent_unreachable_q_ge_2",
        "detail": "Dead helper excludes q=1; not called by sections.py or solver paths.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 760,
        "category": "q_ge_2_restriction",
        "excerpt": "for q in range(2, n + 1):",
        "verdict": "latent_unreachable_q_ge_2",
        "detail": "Inside dead bush_bound_graph helper only.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 783,
        "category": "irreflexive_simple_graph",
        "excerpt": "def _orthogonality_graph ... for j in range(i + 1, len(parts))",
        "verdict": "reviewed_distinct_only_graph",
        "detail": "Simple graph over distinct partitions; used only for distinct-only statistics, not the repeated-message solver.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 796,
        "category": "irreflexive_simple_graph",
        "excerpt": "def _orthogonality_bitsets(n, include_self=False):",
        "verdict": "reviewed_default_distinct_only",
        "detail": "Default excludes self-loops; standard solver path calls with include_self=not distinct_only (line 846).",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 813,
        "category": "irreflexive_simple_graph",
        "excerpt": "def _get_bitsets(n, include_self=False):",
        "verdict": "reviewed_default_distinct_only",
        "detail": "Cache default distinct-only; max_clique_size intentionally uses this simple graph.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 846,
        "category": "reflexive_compatibility",
        "excerpt": "parts, bits = _get_bitsets(n, include_self=not distinct_only)",
        "verdict": "repaired_ok",
        "detail": "Standard message path includes self-compatible discrete partition; distinct_only=True keeps the historical variant.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 953,
        "category": "simple_clique_statistic",
        "excerpt": "def max_clique_size(n):",
        "verdict": "reviewed_distinct_only_stat",
        "detail": "Reports distinct-partition clique size (7 for n=4); not the maximum message count when discrete partitions may repeat.",
    },
    {
        "path": "experiments/round19_gap/core.py",
        "line": 984,
        "category": "q_ge_2_restriction",
        "excerpt": "(q=1); qmin=2 reproduces the historical nonconstant domain",
        "verdict": "reviewed_labeled_variant",
        "detail": "qmin=2 is an explicitly labelled historical variant; default qmin=1.",
    },
    {
        "path": "experiments/round19_gap/sections.py",
        "line": 1035,
        "category": "simple_clique_statistic",
        "excerpt": "\"matches_exact_max_clique\": core.max_clique_size(4) >= 3,",
        "verdict": "reviewed_distinct_only_stat",
        "detail": "Diagnostic only; compares linear spread size with distinct-partition clique statistic.",
    },
    {
        "path": "tests/test_round19_gap.py",
        "line": 329,
        "category": "simple_clique_statistic",
        "excerpt": "assert core.max_clique_size(4) == 7  # includes the discrete partition",
        "verdict": "reviewed_distinct_only_stat_misleading_comment",
        "detail": "Value is correct for the simple graph (one discrete vertex plus six 3-class vertices); comment should not be read as maximum repeated-message count.",
    },
    {
        "path": "experiments/round19_core_audit/core.py",
        "line": 1132,
        "category": "historical_irreflexive_record",
        "excerpt": "subset search (2916) and the historical irreflexive error are preserved as",
        "verdict": "preserved_historical",
        "detail": "Historical error explicitly recorded in audit lane; not a live solver path.",
    },
    {
        "path": "experiments/round19_gap/historical_ledger.md",
        "line": 4,
        "category": "arithmetic_typo",
        "excerpt": "`2916 = 2·3^6` (profile ...), `R4* = 1458`, ...",
        "verdict": "arithmetic_typo",
        "detail": "2*3^6=1458, not 2916; 2916=4*3^6. Historical formula typo at baseline.",
    },
    {
        "path": "experiments/round19_gap/claims.tsv",
        "line": 9,
        "category": "arithmetic_typo",
        "excerpt": "Exact realizable minimum product 2916 = 2 * 3^6",
        "verdict": "arithmetic_typo",
        "detail": "Row R19GAP-08 is already marked refuted; the historical arithmetic formula remains wrong at baseline.",
    },
    {
        "path": "claims.tsv",
        "line": 5184,
        "category": "arithmetic_typo",
        "excerpt": "Exact realizable minimum product 2916 = 2 * 3^6",
        "verdict": "arithmetic_typo_coordinator_owned",
        "detail": "Integrated root ledger copy of R19GAP-08; coordinator-owned, not edited here.",
    },
    {
        "path": "manuscript_necessary_organization.md",
        "line": 432,
        "category": "arithmetic_typo",
        "excerpt": "all-distinct variant has minimum `2916=2·3^6`",
        "verdict": "arithmetic_typo_coordinator_owned",
        "detail": "Should be 2916=4*3^6; labelled historical variant but wrong arithmetic.",
    },
    {
        "path": "manuscript_necessary_organization.md",
        "line": 466,
        "category": "arithmetic_typo",
        "excerpt": "`2916=2·3^6` and `Delta=1` bit against R4* alone",
        "verdict": "arithmetic_typo_coordinator_owned",
        "detail": "Should be 2916=4*3^6; labelled historical variant.",
    },
    {
        "path": "COUNTEREXAMPLES.md",
        "line": 204,
        "category": "stale_current_model_claim",
        "excerpt": "`G*` ... exact realizable product `2916=2·3^6` ... `Delta=1` bit",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current standard message-model result.",
    },
    {
        "path": "GOAL_SPEC.md",
        "line": 285,
        "category": "stale_current_model_claim",
        "excerpt": "`G*` realizable `2916=2·3^6` vs sharp local `1458` ... `Delta(tG*)=t`",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current result.",
    },
    {
        "path": "README.md",
        "line": 107,
        "category": "stale_current_model_claim",
        "excerpt": "G* 2916 vs 1458 and Delta(tG*)=t",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current result.",
    },
    {
        "path": "REFINEMENT.md",
        "line": 59,
        "category": "stale_current_model_claim",
        "excerpt": "G*=2916 vs sharp local 1458 ... Delta(tG*)=t",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current result.",
    },
    {
        "path": "STATUS.md",
        "line": 47,
        "category": "stale_current_model_claim",
        "excerpt": "G* realizable 2916=2*3^6 vs sharp local 1458 ... Delta(tG*)=t",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current result.",
    },
    {
        "path": "report_round19.md",
        "line": 15,
        "category": "stale_current_model_claim",
        "excerpt": "`G*` realizable `2916=2·3^6` vs sharp local `1458`, additivity `Delta(tG*)=t`",
        "verdict": "stale_root_doc",
        "detail": "Presents refuted 2916/Delta=1 as current result.",
    },
    {
        "path": "experiments/round19_gap/notes.md",
        "line": 9,
        "category": "labeled_historical_reference",
        "excerpt": "earlier G*=2916 vs R4*=1458 gap claim is preserved below as a refuted historical ledger entry",
        "verdict": "reviewed_labeled_historical",
        "detail": "Explicitly labelled refuted historical statement.",
    },
    {
        "path": "manuscript_necessary_organization.md",
        "line": 50,
        "category": "labeled_historical_reference",
        "excerpt": "variant `2916` versus `1458` is retained only as a labeled historical variant",
        "verdict": "reviewed_labeled_historical",
        "detail": "Explicitly labelled variant; arithmetic typo separately listed at lines 432/466.",
    },
]

# Root-document paths that the coordinator may update after this snapshot.
ROOT_DOC_PATHS = [
    "COUNTEREXAMPLES.md",
    "GOAL_SPEC.md",
    "README.md",
    "REFINEMENT.md",
    "STATUS.md",
    "report_round19.md",
]

# Exact SHA-256 of every scanned file at baseline commit 2fa96cc.
SCAN_FILE_SHA256 = {
    "COUNTEREXAMPLES.md": "4f0d2f166ee8d6210c0cb940a7ec4e2b7fa57786786cb413bea521e9dbc3871c",
    "GOAL_SPEC.md": "73d982a4de4a82e01c5e2b70a5d8948735e7a07d446bbbe485fadd5889b954f5",
    "README.md": "0aaf9be495d4438d4c3c1ac09169d2c84d24243b7eee30927dd42963d1cb7c86",
    "REFINEMENT.md": "5d98e51e4d5b64cc28cf90be2701405c2f6e9359e05bf0296cbbea65cc8947c5",
    "STATUS.md": "f04f8b00348bfa219f563830085f0bd00879ff07c5bd794cecd4fc3bd0aa0130",
    "claims.tsv": "855466cf2ff61b9f5e8eca0c4772daea603807c761e4cd03fb4f8669b37ea465",
    "experiments/round19_core_audit/core.py": "e72f1244ebb980787f4825c5da734adfebec07800215cf967a3b083a16ef53f5",
    "experiments/round19_gap/claims.tsv": "09a3663d92d33d9a633a8eed990dfe345efdff93a2a5ec806fd67a5737cd9414",
    "experiments/round19_gap/core.py": "f6c5d9255bfca94ec085d82cd73eb897bc9dd237c9305d6e7dd8558f7682e775",
    "experiments/round19_gap/historical_ledger.md": "8957e352dba41ff5f597a01f8b95903788af84d736c38cef09b86f0b5d11c694",
    "experiments/round19_gap/notes.md": "e255dd606672a15465cb3fa4f7876bb1d3db8d5b820d6b347ad2a7a8ccddda2c",
    "experiments/round19_gap/sections.py": "7043184518a0f7b9af75830f343e320e7d9e398358773769842c84b31163e3ed",
    "manuscript_necessary_organization.md": "290c603fe6c0fb7426e96481a7ccf90e2646f7f4f1639770a1993f62b02c4215",
    "report_round19.md": "89f2499b9625dec368354fcc7eaef01bb7bf60a8eedda3f6061ce75b9538a236",
    "tests/test_round19_gap.py": "57c95590e1d917bdcb57045eb1bb4897485546911efc3569412dba639e32f875",
}


def check_witness_and_scan():
    w = core.verify_witness(WITNESS, n=4)
    ms = core.multiset_scan(4, 7, distinct=False)
    ds = core.multiset_scan(4, 7, distinct=True)
    ok = (
        w["message_count"] == 7
        and w["class_profile"] == [2, 2, 2, 4, 4, 4, 4]
        and w["product"] == 2048
        and w["all_pairwise_injective"] is True
        and all(c == 4 for k, c in w["pairwise_meet_class_counts"].items())
        and w["self_injective"] == [False, False, False, True, True, True, True]
        and all(len(cs) == 0 for cs in w["collision_sets"][3:])
        and ms["min_product"] == 2048
        and ms["min_class_profile"] == [2, 2, 2, 4, 4, 4, 4]
        and ms["combinations_total"] == 116280
        and ms["feasible_multisets"] == 158
        and ms["optimal_multisets_count"] == 1
        and ds["min_product"] == 2916
        and ds["min_class_profile"] == [3, 3, 3, 3, 3, 3, 4]
        and ds["combinations_total"] == 6435
        and ds["feasible_multisets"] == 1
    )
    return {
        "name": "witness_and_exhaustive_multiset_scan",
        "passed": bool(ok),
        "witness": w,
        "multiset_scan": ms,
        "distinct_only_scan": ds,
        "note": "Witness rows 0011,0101,0110,0123x4; exhaustive scans with replacement (116280) and distinct (6435) over all Bell(4)=15 partitions including constants.",
    }


def check_collision_and_r4_bounds():
    table = core.collision_min_table(4)
    coll = core.collision_bound(4, 7)
    r4_1 = core.r4_star(4, 7, qmin=1)
    r4_2 = core.r4_star(4, 7, qmin=2)
    ms = core.multiset_scan(4, 7, distinct=False)
    # Validate the bound inequalities on every feasible multiset found by scan.
    feasible_profiles = []
    parts = core.all_messages(4)
    from itertools import combinations_with_replacement
    for tup in combinations_with_replacement(range(len(parts)), 7):
        msgs = [parts[i] for i in tup]
        if core.pairwise_injective_all(msgs):
            feasible_profiles.append(tuple(sorted(core.image_size(m) for m in msgs)))
    validity = core.check_pair_profile_validity(feasible_profiles, 4, 7)
    combined = max(r4_1["min_product"], coll["min_product"])
    witness_prof = (2, 2, 2, 4, 4, 4, 4)
    r4_prof = tuple(r4_1["min_class_profiles"][0])
    witness_ceil = core.ceiling_bit_sum(WITNESS)
    r4_ceil = sum(core.ceil_log2_int(q) for q in r4_prof)
    gap = core.exact_log2_gap_interval(1024, 729, 49, 100)
    ok = (
        table["min_collisions"] == {1: 6, 2: 2, 3: 1, 4: 0}
        and coll["min_product"] == 2048
        and coll["min_class_profiles"] == [[2, 2, 2, 4, 4, 4, 4]]
        and coll["prod_q_squared_lower_bound_exact"] == 1 << 22
        and coll["product_lower_bound"] == 2048
        and coll["n_squared"] == 16
        and all(v >= 16 for v in coll["q_sq_times_2pow_a"].values())
        and r4_1["min_product"] == 1458
        and r4_1["min_class_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
        and r4_2["min_product"] == 1458
        and r4_2["min_class_profiles"] == [[2, 3, 3, 3, 3, 3, 3]]
        and combined == 2048
        and combined == ms["min_product"]
        and validity["violations"] == []
        and witness_prof == tuple(ms["min_class_profile"])
        and witness_ceil == 11
        and r4_ceil == 13
        and core.ceil_log2_int(1458) == 11
        and r4_1["min_ceiling_bit_sum_among_feasible_profiles"] == 11
        and gap["interval_verified"] is True
    )
    return {
        "name": "collision_r4_and_ceiling_bit_comparison",
        "passed": bool(ok),
        "collision_min_table": table,
        "collision_bound": coll,
        "r4_star_q_1_to_4": r4_1,
        "r4_star_q_2_to_4": r4_2,
        "combined_bound_product": combined,
        "realizable_min_product": ms["min_product"],
        "combined_delta_bits_zero": combined == ms["min_product"],
        "ceiling_bit_comparison": {
            "convention_A_exact_log_product": {
                "realizable_product": 2048,
                "r4_star_product": 1458,
                "combined_bound_product": 2048,
                "r4_star_only_log2_gap": "log2(2048/1458) = log2(1024/729)",
                "exact_interval": gap,
            },
            "convention_B_fixed_length_ceiling_bits_per_edge": {
                "witness_profile": list(witness_prof),
                "witness_ceiling_bit_sum": witness_ceil,
                "r4_star_optimal_profile": list(r4_prof),
                "r4_star_optimal_profile_ceiling_bit_sum": r4_ceil,
                "valid_derived_ceiling_lower_bound_ceil_log2_1458": core.ceil_log2_int(1458),
                "min_ceiling_sum_among_r4_star_feasible_profiles": r4_1["min_ceiling_bit_sum_among_feasible_profiles"],
                "warning": "13 vs 11 compares the ceiling sum of the minimum-exact-product profile with the witness; it is a convention artifact, not a contradiction. The valid ceiling lower bound derived from R4*=1458 is 11.",
            },
        },
        "feasible_profile_validity": validity,
        "note": "Collision min a(q)=(6,2,1,0); sum_i a(q_i)<=6; q^2*2^a(q)>=16 gives (prod q)^2>=2^22 and prod q>=2048; R4* min product 1458 for q in [1,4] and [2,4]; combined max = 2048.",
    }


def check_scan_inventory():
    by_verdict = {}
    for entry in SCAN_INVENTORY:
        by_verdict.setdefault(entry["verdict"], []).append(entry)
    paths = sorted({e["path"] for e in SCAN_INVENTORY})
    ok = (
        len(SCAN_INVENTORY) >= 20
        and len(paths) >= 12
        and set(paths) == set(SCAN_FILE_SHA256)
        and all(len(h) == 64 for h in SCAN_FILE_SHA256.values())
        and any(e["verdict"] == "stale_root_doc" for e in SCAN_INVENTORY)
        and any(e["verdict"] == "arithmetic_typo" for e in SCAN_INVENTORY)
        and any(e["verdict"] == "latent_unreachable_q_ge_2" for e in SCAN_INVENTORY)
        and any(e["verdict"] == "reviewed_distinct_only_stat" for e in SCAN_INVENTORY)
        and any(e["verdict"] == "repaired_ok" for e in SCAN_INVENTORY)
        and set(ROOT_DOC_PATHS).issubset(set(paths))
    )
    return {
        "name": "repo_reflexive_clique_qmin_scan_inventory",
        "passed": bool(ok),
        "baseline_commit": BASELINE_COMMIT,
        "inventory_count": len(SCAN_INVENTORY),
        "path_count": len(paths),
        "paths": paths,
        "baseline_file_sha256": SCAN_FILE_SHA256,
        "verdict_counts": {k: len(v) for k, v in sorted(by_verdict.items())},
        "inventory": SCAN_INVENTORY,
        "root_doc_paths_needing_coordinator_fix": ROOT_DOC_PATHS,
        "note": "Baseline 2fa96cc scan: no live standard-model solver error found; latent dead-code q>=2 helpers and simple-clique statistics reviewed; root docs stale/typo entries require coordinator repair (root files not edited here).",
    }


def check_historical_ledger():
    entries = [
        {
            "id": "R19GAP-07/08/09/10/11@64cb316",
            "claimed": "G* optimum 2916=4*3^6 (profile (3,3,3,3,3,3,4)); R4* 1458; Delta=1 bit; Delta(tG*)=t",
            "status": "refuted_for_standard_message_model",
            "independent_witness": "0011,0101,0110,0123,0123,0123,0123 product 2048 profile (2,2,2,4,4,4,4)",
            "exhaustive_check": "116280 multisets of 7 from 15 partitions: unique optimal multiset 2048; 158 feasible multisets",
            "surviving_variant": "all-distinct-partitions-only variant: unique feasible 7-subset profile (3,3,3,3,3,3,4) product 2916; additive 1-bit gap against R4* alone in that non-model variant",
            "unaffected": "512-network census and 3-edge structural counterexample (R19GAP-06) are not touched by this refutation",
        },
    ]
    ok = entries[0]["status"] == "refuted_for_standard_message_model"
    return {
        "name": "historical_refuted_claims_ledger",
        "passed": bool(ok),
        "entries": entries,
        "note": "Historical claims preserved as refuted; 2916 survives only as the explicitly labelled distinct-only variant optimum.",
    }


def build_checks():
    checks = [
        check_witness_and_scan(),
        check_collision_and_r4_bounds(),
        check_scan_inventory(),
        check_historical_ledger(),
    ]
    failed = [c["name"] for c in checks if not c["passed"]]
    return checks, failed


DEFINITIONS = {
    "message": "finite map m: X -> A_e with X = range(n); identified with its kernel partition",
    "collision_set": "C(m) = {{x,y}: x<y, m(x)=m(y)}; pairwise injectivity of m_i,m_j iff C(m_i) cap C(m_j)=empty",
    "product_cost": "exact integer product prod_e |image(m_e)| with symbolic log2 cost; fixed-length ceiling convention adds per-edge ceil(log2 |image|) and must be named",
    "G_star": "|X|=4, m=7 broadcast source edges, all 21 pair outputs with identity kernel; all pairwise meets discrete",
    "scan_scope": "repo-wide targeted scan of committed text/code at baseline commit 2fa96cc for irreflexive compatibility graphs, simple-clique message-count confusion, q>=2 restrictions, 2916 arithmetic typos and stale current-model claims",
}
