"""Tests for Round-19 lane `round19_distinctions`.

Lane-local exact tests only: no full-suite pytest, no sibling imports, no
floats/RNG/clock.  Numeric expectations are recomputed independently where
practical (different algorithms from ``core.py``).
"""

from __future__ import annotations

import ast
import csv
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round19_distinctions"
TEST_FILE = ROOT / "tests" / "test_round19_distinctions.py"

from experiments.round19_distinctions import core, sections  # noqa: E402

LANE_FILES = [
    LANE_DIR / "__init__.py",
    LANE_DIR / "claims.tsv",
    LANE_DIR / "core.py",
    LANE_DIR / "notes.md",
    LANE_DIR / "run_all.py",
    LANE_DIR / "sections.py",
    TEST_FILE,
]


# ---------------------------------------------------------------------------
# independent helpers
# ---------------------------------------------------------------------------


def rgs_partitions(n):
    out = []
    cur = []

    def rec(i, used):
        if i == n:
            out.append(tuple(cur))
            return
        for v in range(used + 1):
            cur.append(v)
            rec(i + 1, max(used, v + 1))
            cur.pop()

    rec(0, 0)
    return out


def blocks(p):
    return 0 if not p else max(p) + 1


def refines(p, q):
    for i in range(len(p)):
        for j in range(len(p)):
            if p[i] == p[j] and q[i] != q[j]:
                return False
    return True


def meet(p, q):
    seen = {}
    out = []
    for a, b in zip(p, q):
        if (a, b) not in seen:
            seen[(a, b)] = len(seen)
        out.append(seen[(a, b)])
    return tuple(out)


def join_by_closure(p, q):
    n = len(p)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for x in range(n):
        for y in range(n):
            if p[x] == p[y] or q[x] == q[y]:
                rx, ry = find(x), find(y)
                if rx != ry:
                    parent[ry] = rx
    labs = {}
    out = []
    for x in range(n):
        r = find(x)
        if r not in labs:
            labs[r] = len(labs)
        out.append(labs[r])
    return tuple(out)


def signatures_partition(experiments, n):
    sigs = [tuple(exp[x] for exp in experiments) for x in range(n)]
    seen = {}
    out = []
    for s in sigs:
        if s not in seen:
            seen[s] = len(seen)
        out.append(seen[s])
    return tuple(out)


def load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------


def test_lane_files_exist():
    for p in LANE_FILES:
        assert p.exists(), p


def test_no_float_literals_no_inexact_modules():
    paths = [LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py", TEST_FILE]
    banned = {
        "math",
        "random",
        "time",
        "datetime",
        "secrets",
        "numpy",
        "scipy",
        "statistics",
        "decimal",
        "cmath",
        "fractions_float",
    }
    for path in paths:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (float, complex)):
                raise AssertionError(f"float/complex literal in {path}: {node.value}")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id in ("float", "round"):
                    raise AssertionError(f"inexact call {node.func.id} in {path}")
        mods = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    mods.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom):
                mods.add((node.module or "").split(".")[0])
        assert not (mods & banned), (path, mods & banned)


def test_no_sibling_imports():
    for path in (LANE_DIR / "core.py", LANE_DIR / "sections.py", LANE_DIR / "run_all.py", LANE_DIR / "__init__.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("experiments."), (path, alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module and node.module.startswith("experiments"):
                    raise AssertionError((path, node.module))
    tree = ast.parse(TEST_FILE.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("experiments"):
            assert node.module == "experiments.round19_distinctions", node.module


def test_results_json_has_no_floats():
    data = load_results()

    def walk(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                walk(v)
        elif isinstance(obj, list):
            for v in obj:
                walk(v)
        elif isinstance(obj, float):
            raise AssertionError("float value in results.json")

    walk(data)


# ---------------------------------------------------------------------------
# provenance, manifest, claims
# ---------------------------------------------------------------------------


def test_startup_provenance_recorded():
    data = load_results()
    st = data["startup"]
    assert st["search_response_id"] == "my1izoa0u7dcjq"
    assert st["fetch_response_id"] == "my1izqx2yacb8x"
    urls = [s["url"] for s in st["sources"]]
    assert any("nerode.pdf" in u for u in urls)
    assert any("cs-people.bu.edu" in u and "lec2.pdf" in u for u in urls)
    assert any("Graphic_matroid" in u for u in urls)
    assert len(st["queries"]) == 4
    assert all(s["caveat"] for s in st["sources"])
    assert len(st["caveats"]) >= 2


def test_manifest_hashes_and_counts():
    manifest = load_manifest()
    results_bytes = (LANE_DIR / "data" / "results.json").read_bytes()
    assert hashlib.sha256(results_bytes).hexdigest() == manifest["results_sha256"]
    assert len(results_bytes) == manifest["results_bytes"]
    assert manifest["source_sha256"], "source hashes missing"
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    data = json.loads(results_bytes.decode("utf-8"))
    assert manifest["check_count"] == len(data["checks"])
    assert data["summary"]["check_count"] == len(data["checks"])
    assert data["summary"]["checks_failed"] == 0
    assert all(c["passed"] for c in data["checks"])


def test_claims_tsv_schema_and_manifest_count():
    path = LANE_DIR / "claims.tsv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        assert reader.fieldnames == [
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
        rows = list(reader)
    assert len(rows) == 13
    allowed = {"proved", "refuted", "conjectural", "independently reproduced"}
    for row in rows:
        assert row["id"].startswith("R19DIST-")
        assert all((v or "").strip() for v in row.values()), row["id"]
        assert row["status"] in allowed, row["status"]
        assert row["owner"] == "round19-distinctions"
        assert row["round"] == "19"
    manifest = load_manifest()
    assert manifest["claim_count"] == len(rows)
    statuses = {r["id"]: r["status"] for r in rows}
    assert statuses["R19DIST-07"] == "independently reproduced"
    assert statuses["R19DIST-12"] == "refuted"
    assert statuses["R19DIST-13"] == "conjectural"


# ---------------------------------------------------------------------------
# definitions and universal property
# ---------------------------------------------------------------------------


def test_definitions_complete():
    data = load_results()
    d = data["definitions"]
    objs = d["objects"]
    for key in (
        "X",
        "E",
        "F_A",
        "equivalence",
        "quotient",
        "sufficient_message",
        "distributed_observation",
        "multiple_outputs",
        "interventions",
        "composed_continuations",
        "adaptive_closure",
        "local_interface",
    ):
        assert key in objs and objs[key]
    assert "ker(m) subset ~_A" in objs["sufficient_message"]
    assert "~_A" in objs["equivalence"]
    assert "D_E(A)" in objs["quotient"]
    assert d["relation_to_round19_brief"]["model"]


def test_universal_property_exhaustive():
    data = load_results()["certificates"]["universal_property"]
    parts = rgs_partitions(4)
    assert len(parts) == 15
    assert data["all_checks_ok"] and data["lattice_interval_all_match"]
    by_family = {r["family"]: r for r in data["families"]}
    # independent: single_bit_first target {0,1}|{2,3}
    target = (0, 0, 1, 1)
    suff = [p for p in parts if refines(p, target)]
    assert len(suff) == 4  # Bell(2)^2
    assert by_family["single_bit_first"]["sufficient_count"] == 4
    assert by_family["two_bits"]["sufficient_count"] == 1
    assert by_family["constant"]["sufficient_count"] == 15
    assert by_family["three_class"]["sufficient_count"] == 2
    # independent lattice ideal cardinalities
    bell = {k: len(rgs_partitions(k)) for k in range(5)}
    for row in data["lattice_interval_rows"]:
        prod = 1
        for s in row["block_sizes"]:
            prod *= bell[s]
        assert row["ideal_size"] == prod == row["prod_bell"]
    # wrong-direction counterexample
    w = data["wrong_direction_counterexample"]
    assert w["m_identity_sufficient"] is True
    assert w["identity_factors_as_m_equals_psi_o_q"] is False


def test_finite_separating_subfamily():
    data = load_results()["certificates"]["finite_separating_subfamily"]
    assert data["upper_bound_c_n_2"] == 6
    assert data["minimal_separating_subfamily_size"] == 2
    exps = [tuple((m >> x) & 1 for x in range(4)) for m in range(16)]
    # no single binary experiment can separate 4 points
    for i in range(16):
        assert blocks(signatures_partition([exps[i]], 4)) <= 2
    wit = data["search_rows"][1]["witness_indices"]
    assert wit == [3, 5]
    assert blocks(signatures_partition([exps[i] for i in wit], 4)) == 4


def test_adaptive_closure_no_refinement():
    data = load_results()["certificates"]["adaptive_closure"]
    assert data["all_equal"] and data["depth_cap"] == 2
    exps = [(0, 0, 1, 1), (0, 1, 0, 1)]
    base = signatures_partition(exps, 4)
    # depth-1 adaptive transcript is simply the outcome pair
    assert blocks(signatures_partition(exps, 4)) == blocks(base) == 4
    for row in data["rows"]:
        assert row["no_refinement_up_to_depth_2"]
        assert all(d["equals_base"] for d in row["per_depth"])
        assert [d["blocks"] for d in row["per_depth"]] == [row["base_blocks"]] * 2


# ---------------------------------------------------------------------------
# automata / transducer
# ---------------------------------------------------------------------------


def test_dfa_census_and_word_bound():
    auto = load_results()["certificates"]["automata_and_transducer"]
    rows = {r["n"]: r for r in auto["dfa_census"]}
    assert rows[2]["automata_enumerated"] == 64
    assert rows[2]["failures"] == 0
    assert rows[2]["minimal_state_distribution"] == {"1": 40, "2": 24}
    assert rows[3]["automata_enumerated"] == 5832
    assert rows[3]["failures"] == 0
    assert rows[3]["minimal_state_distribution"] == {"1": 2376, "2": 1400, "3": 2056}


def test_non_closed_dfa_counterexample():
    data = load_results()["certificates"]["interventions_and_nonclosure"]["non_closed_dfa"]
    trans = data["transitions"]
    accept = data["accept"]
    out_a = tuple(accept[trans[0][q]] for q in range(3))
    out_b = tuple(accept[trans[1][q]] for q in range(3))
    out_ab = tuple(accept[trans[1][trans[0][q]]] for q in range(3))
    p_e0 = signatures_partition([out_a, out_b], 3)
    p_cl = signatures_partition([out_a, out_b, out_ab], 3)
    assert blocks(p_e0) == 2 and blocks(p_cl) == 3
    assert list(p_e0) == data["E0_partition"]
    assert list(p_cl) == data["closure_partition"]
    assert data["E0_is_congruence"] is False
    assert p_e0[0] == p_e0[1]
    assert p_e0[trans[0][0]] != p_e0[trans[0][1]]


def _pair_distinguish_classes(tt, a, b, d):
    """Independent Mealy Myhill-Nerode via pair distinguishability table."""
    W = b - a
    L = d - a
    if L == 0:
        return 1
    nst = 1 << L
    mask = nst - 1

    def out(w, v):
        bits = [((w >> (L - 1 - j)) & 1) for j in range(L)] + [v]
        return core.rule_eval(tt, bits[: W + 1])

    dist = [[False] * nst for _ in range(nst)]
    for w in range(nst):
        for w2 in range(nst):
            if (out(w, 0), out(w, 1)) != (out(w2, 0), out(w2, 1)):
                dist[w][w2] = True
    changed = True
    while changed:
        changed = False
        for w in range(nst):
            for w2 in range(nst):
                if dist[w][w2]:
                    continue
                for v in (0, 1):
                    nw = ((w << 1) | v) & mask
                    nw2 = ((w2 << 1) | v) & mask
                    if dist[nw][nw2]:
                        dist[w][w2] = True
                        changed = True
                        break
    # canonical classes of non-distinguishable pairs
    parent = list(range(nst))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for w in range(nst):
        for w2 in range(w + 1, nst):
            if not dist[w][w2]:
                rw, rw2 = find(w), find(w2)
                if rw != rw2:
                    parent[rw2] = rw
    return len({find(w) for w in range(nst)})


def test_recovered_round18_transducer():
    auto = load_results()["certificates"]["automata_and_transducer"]
    rec = auto["recovered_prior_results"]
    assert auto["all_recovered_match"] and all(r["match"] for r in rec)
    window = auto["ca_window_012"]
    assert window["q_distribution"] == {"1": 4, "2": 12, "3": 96, "4": 144}
    assert window["q_min_1_rules"] == [0, 85, 170, 255]
    assert window["hull_q_distribution"] == {"1": 8, "2": 20, "3": 88, "4": 140}
    assert window["hull_width_distribution"] == {"0": 8, "1": 20, "2": 228}
    assert window["profile_vs_mealy_failures"] == 0
    # independent pair-distinguishability count for all 256 fixed-window rules
    dist = {}
    for tt in range(256):
        q = _pair_distinguish_classes(tt, 0, 2, 2)
        dist[q] = dist.get(q, 0) + 1
    assert dist == {1: 4, 2: 12, 3: 96, 4: 144}
    # NOR3 tt=1 vs tt=6 at same full dependency set {0,1,2}
    assert _pair_distinguish_classes(1, 0, 2, 2) == 3
    assert _pair_distinguish_classes(6, 0, 2, 2) == 4
    # every row of the family census matches its declared formula
    for row in auto["ca_family_rows"]:
        assert row["and_shift_ok"] and row["or_shift_ok"]
        assert row["threshold_all_ok"]
    assert len(auto["left_permutive_rows"]) == 20
    assert all(r["ok"] for r in auto["left_permutive_rows"])


# ---------------------------------------------------------------------------
# communication complexity
# ---------------------------------------------------------------------------


def gf2_rank_independent(M):
    rows = []
    for row in M:
        v = 0
        for j, x in enumerate(row):
            if x & 1:
                v |= 1 << j
        rows.append(v)
    r = 0
    for col in range(len(M[0])):
        piv = None
        for i in range(r, len(rows)):
            if (rows[i] >> col) & 1:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and ((rows[i] >> col) & 1):
                rows[i] ^= rows[r]
        r += 1
    return r


def rational_rank_independent(M):
    A = [[Fraction(x) for x in row] for row in M]
    r = 0
    for col in range(len(A[0])):
        piv = None
        for i in range(r, len(A)):
            if A[i][col] != 0:
                piv = i
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][col]
        A[r] = [v / pv for v in A[r]]
        for i in range(len(A)):
            if i != r and A[i][col] != 0:
                f = A[i][col]
                A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
    return r


def test_communication_bounds():
    comm = load_results()["certificates"]["communication_complexity"]
    assert comm["all_bound_checks_ok"]
    assert len(comm["functions"]) == 11
    for row in comm["functions"]:
        M = row["matrix"]
        assert row["gf2_rank"] == gf2_rank_independent(M)
        assert row["rational_rank"] == rational_rank_independent(M)
        assert row["rectangle_partition_number"] <= row["protocol_min_leaves"]
        assert row["max_fooling_set"] <= row["rectangle_partition_number"]
        assert row["protocol_min_leaves"] <= (1 << row["protocol_min_depth"])
        assert row["protocol_min_depth"] >= core.ceil_log2_int(row["max_fooling_set"])
        assert row["row_quotient_classes"] == len({tuple(r) for r in M})
    # independent 2x2 equality matrix certificate
    M2 = ((1, 0), (0, 1))
    assert core.protocol_certificates(M2, 2, 2) == (2, 4)
    assert core.rectangle_partition_number(M2, 2, 2) == 4
    assert core.max_fooling_set(M2, 2, 2) == 2
    assert gf2_rank_independent(M2) == 2


def test_eq_lower_bounds_not_tight():
    comm = load_results()["certificates"]["communication_complexity"]
    eq = [r for r in comm["functions"] if r["name"] == "EQ"][0]
    assert eq["protocol_min_depth"] == 3
    assert eq["fooling_bound_bits_ceil_log2"] == 2
    assert eq["rank_bound_bits_ceil_log2_rational"] == 2
    assert eq["rectangle_partition_bound_bits_ceil_log2"] == 3
    gap = comm["gap_census_3x3"]
    assert gap["functions_enumerated"] == 512
    assert gap["ceil_log2_prect_lt_depth_count"] == 0
    assert gap["prect_lt_protocol_leaves_count"] == 0


# ---------------------------------------------------------------------------
# matroids / partition lattice
# ---------------------------------------------------------------------------


def test_matroid_census_and_partition_lattice():
    mat = load_results()["certificates"]["matroids_and_partitions"]
    census = {r["n"]: r for r in mat["matroid_census"]}
    assert [census[n]["labelled_matroids"] for n in (1, 2, 3, 4)] == [2, 5, 16, 68]
    assert [census[n]["unlabelled_matroids"] for n in (1, 2, 3, 4)] == [2, 4, 8, 17]
    # independent partition counts
    assert [len(rgs_partitions(n)) for n in (0, 1, 2, 3, 4, 5)] == [1, 1, 2, 5, 15, 52]
    flats = {r["n"]: r for r in mat["graphic_kn_flats"]}
    assert mat["all_flats_match_bell"]
    for n in (3, 4, 5):
        assert flats[n]["flats"] == len(rgs_partitions(n))
        assert flats[n]["flat_lattice_equals_partition_lattice"]
    assert flats[4]["rank_f_vector"] == {"0": 1, "1": 6, "2": 7, "3": 1}
    assert flats[4]["rank2_type_counts"] == {"2+2": 3, "3+1": 4}
    # independent matroid axiom check: full independence system is a matroid,
    # dropping one hereditary closure fails
    full_mask = (1 << 16) - 1
    assert core._is_matroid(4, full_mask)
    bad_mask = full_mask & ~(1 << 1)  # missing subset {0} while supersets remain
    assert not core._is_matroid(4, bad_mask)


def test_nonsubmodular_quotient_cardinality():
    mat = load_results()["certificates"]["matroids_and_partitions"]
    sub = {r["n"]: r for r in mat["partition_submodularity"]}
    assert sub[3]["integer_class_count_violations"] == 0
    assert sub[4]["integer_class_count_violations"] == 6
    assert sub[4]["log_cardinality_violations"] == 0
    assert sub[5]["log_cardinality_violations"] == 30
    assert mat["integer_class_submodularity_violated_at_n4"]
    assert mat["log_cardinality_submodularity_violated_at_n5"]
    # independent witness checks
    p = (0, 0, 0, 1, 1)
    q = (0, 0, 1, 0, 1)
    assert blocks(meet(p, q)) + blocks(join_by_closure(p, q)) > blocks(p) + blocks(q)
    p2 = (0, 0, 1, 1, 2)
    q2 = (0, 1, 0, 1, 2)
    assert blocks(meet(p2, q2)) * blocks(join_by_closure(p2, q2)) > blocks(p2) * blocks(q2)


# ---------------------------------------------------------------------------
# causal cuts, organization gap, failures, interventions
# ---------------------------------------------------------------------------


def test_organization_gap_exact():
    cuts = load_results()["certificates"]["causal_cuts_and_gap"]["shared_edge"]
    F1 = (0, 0, 1, 1)
    F2 = (0, 1, 0, 1)
    parts = rgs_partitions(4)
    ok = [p for p in parts if refines(p, F1) and refines(p, F2)]
    assert len(ok) == 1 and blocks(ok[0]) == 4
    assert cuts["joint_classes"] == 4
    assert cuts["local_decoupled_max_classes"] == 2
    assert cuts["gap_classes"] == 2
    assert cuts["joint_bit_cost"] == 2
    assert cuts["local_decoupled_bit_lower_bound"] == 1
    assert cuts["gap_bits"] == 1
    caps = {r["cap"]: r for r in cuts["capacity_rows"]}
    assert caps[1]["realizations"] == 0
    assert caps[2]["realizations"] == 0
    assert caps[3]["realizations"] == 0
    assert caps[4]["realizations"] == 1
    assert caps[4]["min_blocks"] == 4


def test_local_view_and_topology_failures():
    cert = load_results()["certificates"]["causal_cuts_and_gap"]
    assert cert["local_view_failure"]["realizations"] == 0
    view = (0, 0, 1, 1)
    target = (0, 1, 2, 3)
    parts = rgs_partitions(4)
    allowed = [p for p in parts if refines(view, p)]
    assert len(allowed) == 2
    for pa in allowed:
        assert not refines(pa, target)
    assert cert["topology_failure"]["realizations"] == 0
    F2 = (0, 1, 0, 1)
    assert all(not refines(p, F2) for p in allowed)


def test_restricted_operations_no_canonical_minimal():
    ro = load_results()["certificates"]["causal_cuts_and_gap"]["restricted_operations"]
    f = (0, 1, 2, 2)
    g = (0, 0, 1, 2)
    target = (0, 0, 1, 1)
    assert refines(f, target) and refines(g, target)
    assert not refines(f, g) and not refines(g, f)
    assert ro["sufficient_count"] == 2
    assert ro["has_coarsest_allowed_sufficient"] is False
    assert ro["global_coarsest_sufficient"] == list(target)


def test_interventions_refine_and_are_incomparable():
    interv = load_results()["certificates"]["interventions_and_nonclosure"]
    models = [(0, 0, 0, 0), (0, 0, 0, 1), (0, 1, 0, 0), (1, 0, 0, 0)]
    obs = signatures_partition([tuple((a, d) for a, b, c, d in models)], 4)
    do0 = signatures_partition([tuple((a, b) for a, b, c, d in models)], 4)
    do1 = signatures_partition([tuple((c, d) for a, b, c, d in models)], 4)
    allp = signatures_partition(
        [
            tuple((a, d) for a, b, c, d in models),
            tuple((a, b) for a, b, c, d in models),
            tuple((c, d) for a, b, c, d in models),
        ],
        4,
    )
    p = interv["partitions"]
    assert list(obs) == p["observational"]
    assert list(do0) == p["do_Z_0"]
    assert list(do1) == p["do_Z_1"]
    assert list(allp) == p["all"]
    assert blocks(obs) == 3 and blocks(do0) == 3 and blocks(do1) == 2
    assert blocks(allp) == 4
    assert not refines(obs, do0) and not refines(do0, obs)
    assert not refines(do0, do1) and not refines(do1, do0)


# ---------------------------------------------------------------------------
# naive claims, open problems, summary
# ---------------------------------------------------------------------------


def test_naive_claim_ledger():
    data = load_results()
    naive = data["naive_claims"]
    assert len(naive) == 10
    assert [r["id"] for r in naive] == [f"N{i}" for i in range(1, 11)]
    statuses = {r["id"]: r["status"] for r in naive}
    assert statuses["N9"] == "open"
    assert all(statuses[f"N{i}"] == "refuted" for i in range(1, 9))
    assert statuses["N10"] == "refuted"
    assert data["summary"]["refuted_naive_count"] == 9
    n1 = [r for r in naive if r["id"] == "N1"][0]["witness"]
    assert n1["m_identity_sufficient"] and not n1["identity_factors_as_m_equals_psi_o_q"]


def test_open_problems_recorded():
    problems = load_results()["open_problems"]
    assert len(problems) == 7
    assert [p["id"] for p in problems] == [f"Q{i}" for i in range(1, 8)]
    assert any("3x3" in p["text"] or "P_rect" in p["text"] for p in problems)


def test_summary_and_theorem_ledger():
    data = load_results()
    assert data["lane"] == "round19_distinctions"
    assert data["prefix"] == "R19DIST-"
    assert data["round"] == 19
    assert len(data["theorems"]) == 9
    assert [t["id"] for t in data["theorems"]] == [f"T{i}" for i in range(1, 10)]
    assert all(t["status"] == "proved" for t in data["theorems"])
    assert data["summary"]["checks_passed"] == data["summary"]["check_count"] == 18
    assert data["summary"]["recovered_prior_all_match"] is True
    assert data["caps"]["partitions_max_n"] == 5
    assert data["caps"]["comm_3x3_exhaustive_functions"] == 512
    # notes file documents required sections
    notes = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for marker in ("deliverable 1", "deliverable 2", "deliverable 3", "Open problems", "Caps, exact arithmetic"):
        assert marker in notes, marker
    # build_results is deterministic: rebuild check subset fingerprint
    rebuilt = sections.build_results()
    assert rebuilt["summary"] == data["summary"]
    assert rebuilt["checks"] == data["checks"]
