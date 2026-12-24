"""Tests for Round-20 lane `round20_composition`.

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
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANE_DIR = ROOT / "experiments" / "round20_composition"
TEST_FILE = ROOT / "tests" / "test_round20_composition.py"

from experiments.round20_composition import core, sections  # noqa: E402

LANE_FILES = [
    LANE_DIR / "__init__.py",
    LANE_DIR / "claims.tsv",
    LANE_DIR / "core.py",
    LANE_DIR / "notes.md",
    LANE_DIR / "run_all.py",
    LANE_DIR / "sections.py",
    TEST_FILE,
]

UNDEF = -1


# ---------------------------------------------------------------------------
# independent helpers (different code paths from core.py)
# ---------------------------------------------------------------------------


def load_results():
    return json.loads((LANE_DIR / "data" / "results.json").read_text(encoding="utf-8"))


def load_manifest():
    return json.loads((LANE_DIR / "manifest.json").read_text(encoding="utf-8"))


def ind_partial_maps(n, m):
    values = list(range(m)) + [UNDEF]
    return [tuple(p) for p in product(values, repeat=n)]


def ind_domain(p):
    return tuple(x for x in range(len(p)) if p[x] != UNDEF)


def ind_compatible(p, q):
    for x in range(len(p)):
        if p[x] != UNDEF and q[x] != UNDEF and p[x] != q[x]:
            return False
    return True


def ind_conflict(p, q):
    return {
        x
        for x in range(len(p))
        if p[x] != UNDEF and q[x] != UNDEF and p[x] != q[x]
    }


def ind_extends(hi, lo):
    for x in range(len(lo)):
        if lo[x] != UNDEF and hi[x] != lo[x]:
            return False
    return True


def ind_compose(g, f):
    out = []
    for x in range(len(g)):
        y = g[x]
        out.append(UNDEF if y == UNDEF or f[y] == UNDEF else f[y])
    return tuple(out)


def ind_join_tree(edges):
    """Independent join-tree search via subsets of hyperedge pairs."""
    m = len(edges)
    if m <= 1:
        return True
    pairs = list(combinations(range(m), 2))
    for comb in combinations(pairs, m - 1):
        # connectivity
        parent = list(range(m))

        def find(a):
            while parent[a] != a:
                a = parent[a]
            return a

        ok = True
        for a, b in comb:
            ra, rb = find(a), find(b)
            if ra == rb:
                ok = False
                break
            parent[rb] = ra
        if not ok:
            continue
        if len({find(i) for i in range(m)}) != 1:
            continue
        # running intersection
        adj = {i: set() for i in range(m)}
        for a, b in comb:
            adj[a].add(b)
            adj[b].add(a)
        all_vars = {v for e in edges for v in e}
        rip = True
        for v in all_vars:
            holders = {i for i, e in enumerate(edges) if v in e}
            if len(holders) <= 1:
                continue
            start = next(iter(holders))
            seen = {start}
            stack = [start]
            while stack:
                a = stack.pop()
                for b in adj[a]:
                    if b in holders and b not in seen:
                        seen.add(b)
                        stack.append(b)
            if seen != holders:
                rip = False
                break
        if rip:
            return True
    return False


def ind_berge_acyclic(edges):
    """Independent cycle check on the incidence bipartite graph."""
    adj = {}
    for i, e in enumerate(edges):
        en = ("e", i)
        adj.setdefault(en, set())
        for v in e:
            vn = ("v", v)
            adj.setdefault(vn, set())
            adj[en].add(vn)
            adj[vn].add(en)
    seen = {}
    for start in list(adj):
        if start in seen:
            continue
        seen[start] = None
        stack = [start]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if w not in seen:
                    seen[w] = u
                    stack.append(w)
                elif seen[u] != w:
                    return False
    return True


def ind_chordal(edges):
    """Independent chordality check: no induced cycle of length >= 4."""
    adj = {}
    for e in edges:
        for u in e:
            adj.setdefault(u, set())
        for u, v in combinations(sorted(set(e)), 2):
            adj[u].add(v)
            adj[v].add(u)
    verts = sorted(adj)
    for k in range(4, len(verts) + 1):
        for subset in combinations(verts, k):
            s = set(subset)
            deg = {v: len(adj[v] & s) for v in subset}
            if all(deg[v] == 2 for v in subset):
                # connected?
                start = subset[0]
                seen = {start}
                stack = [start]
                while stack:
                    u = stack.pop()
                    for w in adj[u] & s:
                        if w not in seen:
                            seen.add(w)
                            stack.append(w)
                if seen == s:
                    return False
    return True


def ind_global_solutions(edges, relations, n_vars):
    out = []
    for vals in product((0, 1), repeat=n_vars):
        if all(tuple(vals[v] for v in e) in relations[e] for e in edges):
            out.append(vals)
    return out


def ind_sep_local(edges, relations, tree_edges):
    lists = [sorted(relations[e]) for e in edges]
    for combo in product(*lists):
        fam = {edges[i]: combo[i] for i in range(len(edges))}
        ok = True
        for a, b in tree_edges:
            ea, eb = edges[a], edges[b]
            common = tuple(sorted(set(ea) & set(eb)))
            ta = tuple(fam[ea][ea.index(v)] for v in common)
            tb = tuple(fam[eb][eb.index(v)] for v in common)
            if ta != tb:
                ok = False
                break
        if ok:
            return True
    return False


def ind_project(rel, scope, sub):
    idx = [scope.index(v) for v in sub]
    return {tuple(t[i] for i in idx) for t in rel}


def ind_sep_nonempty(edges, relations, tree_edges):
    for a, b in tree_edges:
        ea, eb = edges[a], edges[b]
        common = tuple(sorted(set(ea) & set(eb)))
        if not common:
            continue
        if not (
            ind_project(relations[ea], ea, common)
            & ind_project(relations[eb], eb, common)
        ):
            return False
    return True


def ind_rel_eq(edges, relations, tree_edges):
    for e in edges:
        if not relations[e]:
            return False
    for a, b in tree_edges:
        ea, eb = edges[a], edges[b]
        common = tuple(sorted(set(ea) & set(eb)))
        if not common:
            continue
        if ind_project(relations[ea], ea, common) != ind_project(
            relations[eb], eb, common
        ):
            return False
    return True


def ind_arc_consistent(edges, relations):
    for e in edges:
        if not relations[e]:
            return False
    for i, ea in enumerate(edges):
        for eb in edges[i + 1 :]:
            for v in set(ea) & set(eb):
                if ind_project(relations[ea], ea, (v,)) != ind_project(
                    relations[eb], eb, (v,)
                ):
                    return False
    return True


def ind_bool_rel(scope, mask):
    out = set()
    for idx, values in enumerate(product((0, 1), repeat=len(scope))):
        if (mask >> idx) & 1:
            out.add(tuple(values))
    return frozenset(out)


def ind_pareto_front(points):
    pts = sorted(set(tuple(p) for p in points))
    out = []
    for p in pts:
        if not any(
            q != p and all(a <= b for a, b in zip(q, p)) for q in pts
        ):
            out.append(p)
    return tuple(out)


def ind_rule_serial_reuse(p, q):
    return (p[0] + q[0], max(p[1], q[1]))


def ind_rule_parallel(p, q):
    return (max(p[0], q[0]), p[1] + q[1])


def ind_rule_additive(p, q):
    return (p[0] + q[0], p[1] + q[1])


def ind_floyd_warshall(types, costs):
    dist = {}
    for a in types:
        for b in types:
            dist[(a, b)] = Fraction(0) if a == b else costs.get((a, b))
    for c in types:
        for a in types:
            for b in types:
                x, y = dist[(a, c)], dist[(c, b)]
                if x is None or y is None:
                    continue
                cand = x + y
                if dist[(a, b)] is None or cand < dist[(a, b)]:
                    dist[(a, b)] = cand
    return dist


# ---------------------------------------------------------------------------
# hygiene
# ---------------------------------------------------------------------------


def test_lane_files_exist():
    for p in LANE_FILES:
        assert p.exists(), p


def test_no_float_literals_no_inexact_modules():
    paths = [
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
        TEST_FILE,
    ]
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
    for path in (
        LANE_DIR / "core.py",
        LANE_DIR / "sections.py",
        LANE_DIR / "run_all.py",
        LANE_DIR / "__init__.py",
    ):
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
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(
            "experiments"
        ):
            assert node.module == "experiments.round20_composition", node.module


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
# manifest, claims, definitions, summary
# ---------------------------------------------------------------------------


def test_manifest_hashes_and_counts():
    manifest = load_manifest()
    results_bytes = (LANE_DIR / "data" / "results.json").read_bytes()
    assert hashlib.sha256(results_bytes).hexdigest() == manifest["results_sha256"]
    assert len(results_bytes) == manifest["results_bytes"]
    for rel, want in manifest["source_sha256"].items():
        p = ROOT / rel
        assert p.exists(), rel
        assert hashlib.sha256(p.read_bytes()).hexdigest() == want, rel
    data = json.loads(results_bytes.decode("utf-8"))
    assert manifest["check_count"] == len(data["checks"]) == 20
    assert manifest["failed_checks"] == []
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
        assert row["id"].startswith("R20COMP-")
        assert all((v or "").strip() for v in row.values()), row["id"]
        assert row["status"] in allowed, row["status"]
        assert row["owner"] == "round20-composition"
        assert row["round"] == "20"
    manifest = load_manifest()
    assert manifest["claim_count"] == len(rows)
    statuses = {r["id"]: r["status"] for r in rows}
    assert statuses["R20COMP-12"] == "refuted"
    assert statuses["R20COMP-13"] == "conjectural"


def test_definitions_complete():
    d = load_results()["definitions"]
    for key in (
        "history",
        "domain_value_equality",
        "agreement_where_both_defined",
        "conflict_set",
        "extension_order",
        "admissible_continuation",
        "residual",
    ):
        assert key in d["partial_maps"] and d["partial_maps"][key]
    for key in (
        "hypergraph",
        "join_tree",
        "alpha_acyclic",
        "berge_acyclic",
        "chordal_primal",
        "separator",
        "local_family",
        "separator_consistency",
        "global_solution",
        "consistency_conditions",
    ):
        assert key in d["constraint_hypergraph"] and d["constraint_hypergraph"][key]
    for key in (
        "interface_type",
        "conversion",
        "atomic_module",
        "serial_program",
        "K_F",
        "M_F1_F2",
        "context",
        "contextual_equivalence",
    ):
        assert key in d["contextual_composition"]
        assert d["contextual_composition"][key]
    assert set(d["pareto"]["rules"]) == {"serial_reuse", "parallel", "additive"}


def test_summary_theorems_and_determinism():
    data = load_results()
    assert data["lane"] == "round20_composition"
    assert data["prefix"] == "R20COMP-"
    assert data["round"] == 20
    assert len(data["theorems"]) == 11
    assert [t["id"] for t in data["theorems"]] == [f"T{i}" for i in range(1, 12)]
    assert all(t["status"] == "proved" for t in data["theorems"])
    assert data["summary"]["check_count"] == 20
    assert data["summary"]["checks_passed"] == 20
    assert data["summary"]["theorem_count"] == 11
    assert data["summary"]["naive_claim_count"] == 12
    assert data["summary"]["refuted_naive_count"] == 12
    assert data["summary"]["open_problem_count"] == 6
    rebuilt = sections.build_results()
    assert rebuilt["summary"] == data["summary"]
    assert rebuilt["checks"] == data["checks"]
    notes = (LANE_DIR / "notes.md").read_text(encoding="utf-8")
    for marker in (
        "Deliverable 1",
        "Deliverable 2",
        "Deliverable 3",
        "Deliverable 4",
        "Open problems",
        "Caps, exact arithmetic",
    ):
        assert marker in notes, marker


# ---------------------------------------------------------------------------
# (a) partial maps, congruence, canonicity, residuals, colouring
# ---------------------------------------------------------------------------


def test_partial_relations_and_minimal_witness():
    pms = ind_partial_maps(2, 2)
    assert len(pms) == 9
    # ==_d equivalence and ~ violations recomputed independently
    strong_trans = 0
    comp_reflex = 0
    comp_trans = 0
    for p in pms:
        if p != p:
            strong_trans += 1
        if not ind_compatible(p, p):
            comp_reflex += 1
        for q in pms:
            if ind_compatible(p, q):
                for r in pms:
                    if ind_compatible(q, r) and not ind_compatible(p, r):
                        comp_trans += 1
    assert comp_reflex == 0
    assert comp_trans == 64

    # minimal witness X={0}, V={0,1}
    pms1 = ind_partial_maps(1, 2)
    empty, p0, p1 = (-1,), (0,), (1,)
    assert set(pms1) == {empty, p0, p1}
    assert ind_compatible(p0, empty)
    assert ind_compatible(empty, p1)
    assert not ind_compatible(p0, p1)
    ordered = sum(
        1
        for a in pms1
        for b in pms1
        for c in pms1
        if ind_compatible(a, b) and ind_compatible(b, c) and not ind_compatible(a, c)
    )
    assert ordered == 2
    # |V|=1 has no violations
    for n in (1, 2):
        pms_v1 = ind_partial_maps(n, 1)
        assert all(
            not (
                ind_compatible(a, b)
                and ind_compatible(b, c)
                and not ind_compatible(a, c)
            )
            for a in pms_v1
            for b in pms_v1
            for c in pms_v1
        )
    data = load_results()["certificates"]["partial_maps"]
    assert data["minimal_nontransitivity_witness"]["ordered_transitivity_violations"] == 2
    assert data["equivalence_checks"]["compatibility"]["transitivity_violations"] == 64
    assert data["equivalence_checks"]["strong_eq"]["is_equivalence"]
    assert not data["equivalence_checks"]["compatibility"]["is_equivalence"]


def test_join_lub_characterisation():
    pms = ind_partial_maps(2, 2)
    checks = 0
    for p in pms:
        for q in pms:
            has_ub = any(ind_extends(r, p) and ind_extends(r, q) for r in pms)
            assert has_ub == ind_compatible(p, q)
            if not ind_compatible(p, q):
                continue
            union = tuple(
                p[x] if p[x] != UNDEF else q[x] for x in range(len(p))
            )
            for r in pms:
                checks += 1
                assert ind_extends(r, union) == (
                    ind_extends(r, p) and ind_extends(r, q)
                )
    assert checks == 441
    cert = load_results()["certificates"]["partial_maps"]["join_lub_characterisation"]
    assert cert["least_upper_bound_checks"] == 729
    assert cert["least_upper_bound_compatible_checks"] == 441
    assert cert["least_upper_bound_failures"] == 0
    assert cert["upper_bound_failures"] == 0


def test_congruence_and_canonicity_failure():
    pms = ind_partial_maps(2, 2)
    # ==_d congruence for composition; ~ preserved by composition
    for f in pms:
        for f2 in pms:
            for g in pms:
                for g2 in pms:
                    if f == f2 and g == g2:
                        assert ind_compose(g, f) == ind_compose(g2, f2)
                    if ind_compatible(f, f2) and ind_compatible(g, g2):
                        assert ind_compatible(
                            ind_compose(g, f), ind_compose(g2, f2)
                        )
    # extension does not preserve compatibility
    assert ind_compatible((-1, -1), (0, -1))
    assert ind_extends((1, -1), (-1, -1))
    assert not ind_compatible((1, -1), (0, -1))
    # transitive closure is universal
    reach = {p: set() for p in pms}
    for p in pms:
        reach[p].add(p)
        for q in pms:
            if ind_compatible(p, q):
                reach[p].add(q)
    changed = True
    while changed:
        changed = False
        for p in pms:
            for q in list(reach[p]):
                if not reach[q] <= reach[p]:
                    reach[p] |= reach[q]
                    changed = True
    assert all(len(v) == len(pms) for v in reach.values())
    # canonicity: value at 0 not well defined on the single class
    p, q = (0, -1), (1, -1)
    assert q in reach[p] and p[0] != q[0]
    cert = load_results()["certificates"]["partial_maps"]["congruence_checks"]
    assert cert["quadruples_checked"] == 6561
    assert cert["strong_eq_composition_congruence_failures"] == 0
    assert cert["compatibility_composition_congruence_failures"] == 0
    assert cert["compatibility_restriction_failures"] == 0
    assert not cert["compatibility_is_congruence"]
    assert cert["canonicity_failure"]["transitive_closure_universal"]
    assert not cert["canonicity_failure"]["value_function_well_defined_on_quotient"]


def test_residual_identities_and_galois():
    adm = [tuple(p) for p in product((0, 1), repeat=2)]
    hist = ind_partial_maps(2, 2)

    def residual(h):
        return {c for c in adm if ind_compatible(c, h)}

    for h in hist:
        for h2 in hist:
            inter = residual(h) & residual(h2)
            if ind_compatible(h, h2):
                union = tuple(
                    h[x] if h[x] != UNDEF else h2[x] for x in range(len(h))
                )
                assert inter == residual(union)
            else:
                conflict = ind_conflict(h, h2)
                pred = {
                    c
                    for c in adm
                    if ind_compatible(c, h)
                    and ind_compatible(c, h2)
                    and not (set(ind_domain(c)) & conflict)
                }
                assert inter == pred
    # Galois connection on a subsample and closure idempotence
    def phi(H):
        return {c for c in adm if all(ind_compatible(c, h) for h in H)}

    def psi(X):
        return {h for h in hist if all(ind_compatible(c, h) for c in X)}

    x_sets = [set(c) for r in range(5) for c in combinations(adm, r)]
    for x in x_sets:
        cl = phi(psi(x))
        assert x <= cl
        assert phi(psi(cl)) == cl
    # full reported counts
    cert = load_results()["certificates"]["residuals_coloring"]
    assert cert["residual_identities"]["compatible_union_identity_failures"] == 0
    assert cert["residual_identities"]["incompatible_conflict_formula_failures"] == 0
    assert cert["galois_connection"]["failures"] == 0
    assert cert["galois_connection"]["checks"] == 8192
    assert cert["galois_connection"]["closure_operator"]["extensive_failures"] == 0
    assert cert["galois_connection"]["closure_operator"]["idempotent_failures"] == 0


def test_coloring_residuals():
    def proper_total(n, colors, edges):
        out = []
        for chi in product(range(colors), repeat=n):
            if all(chi[u] != chi[v] for u, v in edges):
                out.append(chi)
        return out

    p3 = proper_total(3, 2, [(0, 1), (1, 2)])
    assert p3 == [(0, 1, 0), (1, 0, 1)]
    p = (0, UNDEF, UNDEF)
    q = (UNDEF, UNDEF, 1)
    assert all(chi[u] != chi[v] for chi in p3 for u, v in [(0, 1), (1, 2)])
    assert ind_compatible(p, q)
    res_p = {c for c in p3 if ind_compatible(c, p)}
    res_q = {c for c in p3 if ind_compatible(c, q)}
    assert res_p == {(0, 1, 0)}
    assert res_q == {(1, 0, 1)}
    assert not (res_p & res_q)
    k3 = proper_total(3, 2, [(0, 1), (1, 2), (0, 2)])
    assert k3 == []
    assert ind_compatible((0, UNDEF, UNDEF), (UNDEF, 0, UNDEF))
    cert = load_results()["certificates"]["residuals_coloring"]["coloring"]
    assert cert["residual_equals_extension_failures"] == 0
    rows = {r["name"]: r for r in cert["graphs"]}
    assert rows["K3"]["colorings"]["2"]["proper_total_colorings"] == 0
    assert rows["K2"]["colorings"]["2"]["proper_total_colorings"] == 2
    assert rows["P4"]["colorings"]["3"]["proper_total_colorings"] == 24
    assert rows["C4"]["colorings"]["2"]["proper_total_colorings"] == 2
    assert cert["compatible_but_residuals_disjoint"]["residual_intersection"] == []
    assert cert["globally_infeasible_residuals_empty"]["proper_total_colorings"] == []


# ---------------------------------------------------------------------------
# (b) join-tree theorem, hierarchy, acyclicity
# ---------------------------------------------------------------------------


def _pair_family():
    pairs = [(0, 1), (0, 2), (1, 2)]
    subsets = []
    for r in range(1, 4):
        for c in combinations(pairs, r):
            subsets.append(tuple(sorted(c)))
    rels = {p: [ind_bool_rel(p, mask) for mask in range(16)] for p in pairs}
    return pairs, subsets, rels


def test_join_tree_gluing_exhaustive():
    pairs, subsets, rels = _pair_family()
    acyclic = [e for e in subsets if ind_join_tree(e)]
    assert len(acyclic) == 6
    systems = 0
    glue_checked = 0
    for edges in acyclic:
        # independent tree search returning an actual tree
        trees = []
        m = len(edges)
        if m == 1:
            trees = [tuple()]
        else:
            for comb in combinations(list(combinations(range(m), 2)), m - 1):
                parent = list(range(m))

                def find(a):
                    while parent[a] != a:
                        a = parent[a]
                    return a

                ok = True
                for a, b in comb:
                    ra, rb = find(a), find(b)
                    if ra == rb:
                        ok = False
                        break
                    parent[rb] = ra
                if not ok or len({find(i) for i in range(m)}) != 1:
                    continue
                adj = {i: set() for i in range(m)}
                for a, b in comb:
                    adj[a].add(b)
                    adj[b].add(a)
                rip = True
                for v in {v for e in edges for v in e}:
                    holders = {i for i, e in enumerate(edges) if v in e}
                    if len(holders) <= 1:
                        continue
                    start = next(iter(holders))
                    seen = {start}
                    stack = [start]
                    while stack:
                        a = stack.pop()
                        for b in adj[a]:
                            if b in holders and b not in seen:
                                seen.add(b)
                                stack.append(b)
                    if seen != holders:
                        rip = False
                        break
                if rip:
                    trees.append(tuple(comb))
        assert trees, edges
        jt = trees[0]
        lists = [list(enumerate(rels[e])) for e in edges]
        for combo in product(*lists):
            systems += 1
            relations = {edges[i]: combo[i][1] for i in range(len(edges))}
            g = bool(ind_global_solutions(edges, relations, 3))
            sl = ind_sep_local(edges, relations, jt)
            assert g == sl, (edges, combo)
            # glue every separator-consistent family
            fam_lists = [sorted(relations[e]) for e in edges]
            for fam_combo in product(*fam_lists):
                fam = {edges[i]: fam_combo[i] for i in range(len(edges))}
                consistent = True
                for a, b in jt:
                    ea, eb = edges[a], edges[b]
                    common = tuple(sorted(set(ea) & set(eb)))
                    ta = tuple(fam[ea][ea.index(v)] for v in common)
                    tb = tuple(fam[eb][eb.index(v)] for v in common)
                    if ta != tb:
                        consistent = False
                        break
                if not consistent:
                    continue
                glue_checked += 1
                value = {}
                for e in edges:
                    for idx, v in enumerate(e):
                        if v in value:
                            assert value[v] == fam[e][idx]
                        value[v] = fam[e][idx]
                assert all(
                    tuple(value[v] for v in e) in relations[e] for e in edges
                )
    assert systems == 816
    assert glue_checked == 1632
    cert = load_results()["certificates"]["join_tree"]["acyclic_equivalence"]
    assert cert["relation_systems_enumerated"] == 816
    assert cert["global_sep_local_failures"] == 0
    assert cert["glue_witnesses_checked"] == 1632
    assert cert["glue_failures"] == 0
    assert cert["acyclic_hypergraphs"] == 6
    assert cert["nonempty_condition_counts"]["Global"] == 666
    assert cert["nonempty_condition_counts"]["SepLocal"] == 666
    assert cert["nonempty_condition_counts"]["SepNonempty"] == 666
    assert cert["nonempty_condition_counts"]["RelEq"] == 342
    assert cert["nonempty_condition_counts"]["AC"] == 342
    assert cert["nonempty_strictness"]["Global_not_RelEq"] == 324


def test_rip_failure_triangle():
    pairs, subsets, rels = _pair_family()
    tri = ((0, 1), (0, 2), (1, 2))
    assert not ind_join_tree(tri)
    trees = list(combinations(list(combinations(range(3), 2)), 2))
    valid_trees = []
    for comb in trees:
        parent = list(range(3))
        ok = True
        for a, b in comb:
            ra, rb = a, b
            parent[rb] = ra
        # connectivity via explicit graph
        adj = {i: set() for i in range(3)}
        for a, b in comb:
            adj[a].add(b)
            adj[b].add(a)
        seen = {0}
        stack = [0]
        while stack:
            u = stack.pop()
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if seen == {0, 1, 2}:
            valid_trees.append(tuple(comb))
    assert len(valid_trees) == 3
    counts = []
    lists = [list(enumerate(rels[e])) for e in tri]
    for tree in valid_trees:
        sep_not_global = 0
        for combo in product(*lists):
            relations = {tri[i]: combo[i][1] for i in range(3)}
            g = bool(ind_global_solutions(tri, relations, 3))
            sl = ind_sep_local(tri, relations, tree)
            if sl and not g:
                sep_not_global += 1
        counts.append(sep_not_global)
    assert counts == [402, 402, 402]
    cert = load_results()["certificates"]["join_tree"]["rip_failure_triangle"]
    assert cert["join_tree_exists"] is False
    assert cert["relation_systems"] == 4096
    assert [r["sep_local_not_global"] for r in cert["per_tree"]] == [402, 402, 402]
    assert all(not r["rip_holds"] for r in cert["per_tree"])
    assert cert["witness"]["masks"] == [1, 1, 2]
    assert cert["witness"]["global_solutions"] == 0
    assert cert["witness"]["relations"]["[0, 1]"] == [[0, 0]]
    assert cert["witness"]["relations"]["[0, 2]"] == [[0, 0]]
    assert cert["witness"]["relations"]["[1, 2]"] == [[0, 1]]


def test_structural_hierarchy():
    for n_vars, expected in [
        (3, {"berge": 47, "alpha": 62, "chordal": 63, "alpha_not_berge": 15, "chordal_not_alpha": 1}),
        (4, {"berge": 286, "alpha": 549, "chordal": 575, "alpha_not_berge": 263, "chordal_not_alpha": 26}),
    ]:
        subs = []
        for r in range(1, n_vars + 1):
            for c in combinations(range(n_vars), r):
                subs.append(c)
        hypergraphs = []
        for k in range(1, 4):
            for comb in combinations(subs, k):
                hypergraphs.append(tuple(sorted(comb)))
        counts = {"berge": 0, "alpha": 0, "chordal": 0, "alpha_not_berge": 0, "chordal_not_alpha": 0}
        for h in hypergraphs:
            b = ind_berge_acyclic(h)
            a = ind_join_tree(h)
            c = ind_chordal(h)
            if a and not c:
                raise AssertionError(("alpha must imply chordal", h))
            if b and not a:
                raise AssertionError(("berge must imply alpha", h))
            counts["berge"] += b
            counts["alpha"] += a
            counts["chordal"] += c
            counts["alpha_not_berge"] += a and not b
            counts["chordal_not_alpha"] += c and not a
        assert counts == expected, (n_vars, counts)
    cert = load_results()["certificates"]["join_tree"]["hierarchy"]["structural"]
    row3 = cert["universe_n3_max3_edges"]
    assert row3["berge_acyclic"] == 47 and row3["alpha_acyclic"] == 62
    assert row3["chordal_primal"] == 63
    assert cert["witnesses"]["alpha_not_berge"] == [[0, 1], [0, 1, 2]]
    assert cert["witnesses"]["chordal_not_alpha"] == [[0, 1], [0, 2], [1, 2]]
    row4 = cert["universe_n4_max3_edges"]
    assert row4["berge_acyclic"] == 286 and row4["alpha_acyclic"] == 549
    assert row4["chordal_primal"] == 575


def test_consistency_hierarchy_witnesses():
    # W1: AC true, RelEq/SepLocal/SepNonempty/Global false
    w1_edges = ((0, 1, 2), (1, 2, 3))
    w1_tree = ((0, 1),)
    w1_r1 = frozenset((a, b, c) for a, b, c in product((0, 1), repeat=3) if b == c)
    w1_r2 = frozenset((b, c, d) for b, c, d in product((0, 1), repeat=3) if b != c)
    w1 = {w1_edges[0]: w1_r1, w1_edges[1]: w1_r2}
    assert not ind_global_solutions(w1_edges, w1, 4)
    assert ind_arc_consistent(w1_edges, w1)
    assert not ind_sep_local(w1_edges, w1, w1_tree)
    assert not ind_sep_nonempty(w1_edges, w1, w1_tree)
    assert not ind_rel_eq(w1_edges, w1, w1_tree)

    # W2: RIP, SepNonempty true, SepLocal/Global false
    w2_edges = ((0, 1), (1, 2), (2, 3))
    w2_tree = ((0, 1), (1, 2))
    w2_r1 = frozenset((a, 0) for a in (0, 1))
    w2_r2 = frozenset([(0, 0), (1, 1)])
    w2_r3 = frozenset((1, d) for d in (0, 1))
    w2 = {w2_edges[0]: w2_r1, w2_edges[1]: w2_r2, w2_edges[2]: w2_r3}
    assert not ind_global_solutions(w2_edges, w2, 4)
    assert not ind_sep_local(w2_edges, w2, w2_tree)
    assert ind_sep_nonempty(w2_edges, w2, w2_tree)
    assert not ind_rel_eq(w2_edges, w2, w2_tree)
    assert not ind_arc_consistent(w2_edges, w2)

    # W3: SepNonempty true, AC false
    w3_edges = ((0, 1), (1, 2))
    w3_tree = ((0, 1),)
    w3 = {w3_edges[0]: frozenset([(0, 0)]), w3_edges[1]: frozenset([(0, 1), (1, 1)])}
    assert ind_sep_nonempty(w3_edges, w3, w3_tree)
    assert not ind_arc_consistent(w3_edges, w3)
    assert ind_global_solutions(w3_edges, w3, 4) == [(0, 0, 1, 0), (0, 0, 1, 1)]

    cert = load_results()["certificates"]["join_tree"]["hierarchy"]["consistency"]
    inc = cert["inclusion_checks"]
    assert inc["systems_scanned"] == 4912
    assert inc["Global_not_SepLocal"] == 0
    assert inc["Global_not_SepNonempty"] == 0
    assert inc["SepLocal_not_SepNonempty"] == 0
    assert inc["RelEq_not_SepLocal"] == 0
    assert inc["under_RIP_RelEq_not_AC"] == 0
    assert cert["witness_ac_not_sep_local"]["arc_consistent"] is True
    assert cert["witness_ac_not_sep_local"]["sep_local"] is False
    assert cert["witness_sep_nonempty_not_global_under_rip"]["rip_holds"] is True
    assert cert["witness_sep_nonempty_not_global_under_rip"]["sep_nonempty"] is True
    assert cert["witness_sep_nonempty_not_global_under_rip"]["global"] is False
    assert cert["witness_sep_nonempty_not_ac"]["sep_nonempty"] is True
    assert cert["witness_sep_nonempty_not_ac"]["arc_consistent"] is False
    assert cert["bounded_pair_family_counts"]["counts"]["Global"] == 666
    assert cert["bounded_pair_family_counts"]["counts"]["RelEq"] == 342


def test_execution_vs_constraint_acyclicity():
    # acyclic DAG, cyclic constraint hypergraph
    dag_edges = [(0, 1), (1, 2), (0, 2)]
    indeg = [0, 0, 0]
    for a, b in dag_edges:
        indeg[b] += 1
    stack = [i for i in range(3) if indeg[i] == 0]
    seen = 0
    while stack:
        u = stack.pop()
        seen += 1
        for a, b in dag_edges:
            if a == u:
                indeg[b] -= 1
                if indeg[b] == 0:
                    stack.append(b)
    assert seen == 3
    triangle = ((0, 1), (1, 2), (0, 2))
    assert not ind_join_tree(triangle)
    # cyclic execution, acyclic constraint hypergraph
    assert ind_join_tree(((0,),))
    assert ind_join_tree(((0, 1),))
    cert = load_results()["certificates"]["join_tree"]["hierarchy"][
        "execution_dag_vs_constraint_hypergraph"
    ]
    assert cert["acyclic_dag_cyclic_hypergraph"]["execution_dag_acyclic"] is True
    assert (
        cert["acyclic_dag_cyclic_hypergraph"]["constraint_hypergraph_alpha_acyclic"]
        is False
    )
    assert (
        cert["cyclic_execution_acyclic_hypergraph_selfloop"][
            "execution_graph_acyclic"
        ]
        is False
    )
    assert (
        cert["cyclic_execution_acyclic_hypergraph_selfloop"][
            "constraint_hypergraph_alpha_acyclic"
        ]
        is True
    )
    assert (
        cert["cyclic_execution_acyclic_hypergraph_2cycle"]["execution_graph_acyclic"]
        is False
    )


# ---------------------------------------------------------------------------
# (c) contextual equivalence and min-plus composition
# ---------------------------------------------------------------------------


def test_minplus_inequality_and_equality():
    types = ("raw", "dual", "encoded", "packed")
    costs = {
        ("raw", "dual"): Fraction(1, 2),
        ("dual", "raw"): Fraction(3, 2),
        ("raw", "encoded"): Fraction(2),
        ("encoded", "raw"): Fraction(2),
        ("raw", "packed"): Fraction(6),
        ("packed", "raw"): Fraction(6),
        ("dual", "encoded"): Fraction(1),
        ("encoded", "dual"): Fraction(1),
        ("dual", "packed"): Fraction(4),
        ("packed", "dual"): Fraction(4),
        ("encoded", "packed"): Fraction(1),
        ("packed", "encoded"): Fraction(3),
    }
    wc = ind_floyd_warshall(types, costs)
    assert wc[("raw", "dual")] == Fraction(1, 2)
    assert wc[("raw", "packed")] == Fraction(5, 2)
    assert wc[("dual", "packed")] == Fraction(2)
    assert wc[("packed", "raw")] == Fraction(5)

    # sealed library: enumerate short module sequences independently
    f1 = (0, 0, 1)
    f2 = (1, 2, 0)
    f = ind_compose(f1, f2)
    assert f == (1, 1, 2)
    modules = [("M1", f1, 2), ("M2", f2, 3)]
    best = {}
    # sequences of length <= 3 (sealed cost cap 5 -> at most 2 modules)
    for length in range(0, 4):
        for seq in product(modules, repeat=length):
            cost = sum(m[2] for m in seq)
            beh = (0, 1, 2)
            for m in seq:
                beh = ind_compose(beh, m[1])
            if beh not in best or cost < best[beh]:
                best[beh] = cost
    assert best[f] == 5
    assert best.get(f1) == 2
    assert best.get(f2) == 3
    # M bound at boundary (raw,raw)
    m_bound = 2 + 3
    assert m_bound == 5
    # fusion
    fused = best.copy()
    fused[f] = min(fused.get(f, 99), 2)
    assert fused[f] == 2 < m_bound
    # bypass h = (1,2,2) with h o f1 = f
    h = (1, 2, 2)
    assert ind_compose(f1, h) == f
    bypass_cost = 2 + 1
    assert bypass_cost == 3 < m_bound
    # shared state macro cost
    logic = Fraction(1) + Fraction(2)
    shared = logic + Fraction(1)
    assert shared == 4 < m_bound
    cert = load_results()["certificates"]["contextual_minplus"]
    assert cert["sealed_library"]["K_F_raw_raw"] == "5"
    assert cert["sealed_library"]["M_minplus_bound_raw_raw"] == "5"
    assert cert["sealed_library"]["sealed_equality_K_equals_M"] is True
    assert cert["sealed_library"]["optimal_path_passes_through_F1"] is True
    assert cert["minplus_theorem_checks"]["C1_failures"] == 0
    assert cert["minplus_theorem_checks"]["C1_intermediate_type_checks"] == 36864
    assert cert["minplus_theorem_checks"]["C1_total_terms"] == 262144
    assert cert["minplus_theorem_checks"]["K_id_equals_conversion_closure_failures"] == 0


def test_strict_gaps_fusion_bypass_shared_state():
    cert = load_results()["certificates"]["contextual_minplus"]["strict_gaps"]
    assert cert["modular_minplus_bound_M"] == "5"
    assert cert["fusion"]["K_F_raw_raw"] == "2"
    assert cert["fusion"]["strictly_below_M"] is True
    assert cert["bypass"]["K_F_raw_raw"] == "3"
    assert cert["bypass"]["strictly_below_M"] is True
    assert cert["bypass"]["bypass_composes_with_F1_to_F"] is True
    assert cert["shared_state"]["shared_state_macro_cost"] == "4"
    assert cert["shared_state"]["macro_strictly_below_serial"] is True
    assert cert["shared_state"]["serial_min_cost_in_sealed_library"] == "5"


def test_contextual_equivalence_and_cost_separation():
    types = ("raw", "dual", "encoded", "packed")
    costs = {
        ("raw", "dual"): Fraction(1, 2),
        ("dual", "raw"): Fraction(3, 2),
        ("raw", "encoded"): Fraction(2),
        ("encoded", "raw"): Fraction(2),
        ("raw", "packed"): Fraction(6),
        ("packed", "raw"): Fraction(6),
        ("dual", "encoded"): Fraction(1),
        ("encoded", "dual"): Fraction(1),
        ("dual", "packed"): Fraction(4),
        ("packed", "dual"): Fraction(4),
        ("encoded", "packed"): Fraction(1),
        ("packed", "encoded"): Fraction(3),
    }
    wc = ind_floyd_warshall(types, costs)
    p_cost = wc[("raw", "raw")] + Fraction(1) + wc[("raw", "raw")]
    q_cost = wc[("raw", "dual")] + Fraction(1) + wc[("dual", "raw")]
    assert p_cost == 1 and q_cost == 3 and p_cost != q_cost
    # behavioural separation at equal scalar cost (carrier 3)
    r_beh, s_beh, backend = (0, 1, 2), (1, 0, 2), (0, 1, 1)
    assert ind_compose(r_beh, backend) == (0, 1, 1)
    assert ind_compose(s_beh, backend) == (1, 0, 1)
    assert ind_compose(r_beh, backend) != ind_compose(s_beh, backend)
    ce = load_results()["certificates"]["contextual_minplus"][
        "contextual_equivalence"
    ]
    assert ce["behavioural_congruence_checks"] == 1458
    assert ce["behavioural_congruence_failures"] == 0
    assert ce["contextual_equivalence_relation_violations"] == 0
    assert ce["behavioural_same_type_cost_implies_contextual"] is True
    assert ce["cost_separation_equal_scalar_cost_equal_behaviour"][
        "context_cost_P"
    ] == "1"
    assert ce["cost_separation_equal_scalar_cost_equal_behaviour"][
        "context_cost_Q"
    ] == "3"
    assert ce["behaviour_separation_equal_scalar_cost"]["separated_by_context"] is True
    assert ["P", "Q"] in ce["equal_behaviour_not_contextually_equivalent"]


# ---------------------------------------------------------------------------
# (d) Pareto resources
# ---------------------------------------------------------------------------


def test_pareto_algebra_and_front_lemma():
    profiles = [(d, s) for d in range(5) for s in range(5)]
    for rule in (ind_rule_serial_reuse, ind_rule_parallel, ind_rule_additive):
        for a in profiles:
            for b in profiles:
                assert rule(a, b) == rule(b, a)
                for c in profiles:
                    assert rule(rule(a, b), c) == rule(a, rule(b, c))
    tiny = [(0, 1), (1, 0), (1, 1), (2, 0)]
    subsets = [
        tuple(sorted(c))
        for r in range(1, 5)
        for c in combinations(tiny, r)
    ]
    assert len(subsets) == 15
    for rule in (ind_rule_serial_reuse, ind_rule_parallel, ind_rule_additive):
        for A in subsets:
            for B in subsets:
                direct = ind_pareto_front(rule(p, q) for p in A for q in B)
                via = ind_pareto_front(
                    rule(p, q)
                    for p in ind_pareto_front(A)
                    for q in ind_pareto_front(B)
                )
                assert direct == via
    cert = load_results()["certificates"]["pareto"]
    assert cert["front_suffices_lemma"]["parallel"]["checks"] == 225
    assert cert["front_suffices_lemma"]["parallel"]["failures"] == 0
    assert cert["pareto_fronts_considered"] == 225


def test_pareto_scalar_bounds():
    A = ((1, 0),)
    B = ((0, 1), (2, 0))
    wd, ws = 1, 1
    comp = ind_pareto_front(ind_rule_parallel(p, q) for p in A for q in B)
    true_min = min(wd * d + ws * s for d, s in comp)
    b1 = min(wd * d + ws * s for d, s in A) + min(ws * s for d, s in B)
    b2 = min(ws * s for d, s in A) + min(wd * d + ws * s for d, s in B)
    half = (
        min(wd * d + 2 * ws * s for d, s in A)
        + min(wd * d + 2 * ws * s for d, s in B)
    )
    lb = max(Fraction(b1), Fraction(b2), Fraction(half, 2))
    assert lb == Fraction(3, 2)
    assert true_min == 2
    assert lb < true_min
    cert = load_results()["certificates"]["pareto"]["scalarised_lower_bounds"]
    assert cert["violations"] == 0
    assert cert["non_tight"] is True
    assert cert["strictness_witness"]["lower_bound"] == "3/2"
    assert cert["strictness_witness"]["true_minimum"] == "2"


def test_pareto_counterexamples():
    # masking
    assert ind_pareto_front([(2, 2), (3, 2)]) == ((2, 2),)
    assert any(
        all(a <= b for a, b in zip((2, 2), (3, 2))) and (2, 2) != (3, 2)
        for _ in [0]
    )
    assert ind_rule_parallel((2, 2), (5, 0)) == ind_rule_parallel((3, 2), (5, 0))
    # unsupported point
    pts = [(0, 5), (3, 3), (5, 0)]
    assert ind_pareto_front(pts) == ((0, 5), (3, 3), (5, 0))
    for lam in range(0, 11):
        for mu in range(0, 11):
            if lam == 0 and mu == 0:
                continue
            vals = {pt: lam * pt[0] + mu * pt[1] for pt in pts}
            best = min(vals.values())
            assert vals[(3, 3)] > best
    # equal scalar sum incomparable
    assert 1 + 4 == 3 + 2 == 5
    assert not all(a <= b for a, b in zip((1, 4), (3, 2)))
    assert not all(a <= b for a, b in zip((3, 2), (1, 4)))
    # per-module scalarisation failure, weights (2,1)
    A = ((1, 0),)
    B = ((0, 1), (1, 0))
    wts = (2, 1)
    local_choice = min(B, key=lambda pt: (wts[0] * pt[0] + wts[1] * pt[1], pt))
    assert local_choice == (0, 1)
    local_cost = 2 * local_choice[0] + local_choice[1] + 2 * A[0][0] + A[0][1]
    assert local_cost == 3
    true_front = ind_pareto_front(ind_rule_parallel(p, q) for p in A for q in B)
    assert true_front == ((1, 0),)
    assert min(2 * d + s for d, s in true_front) == 2
    # frontier sizes
    additive = ind_pareto_front(
        ind_rule_additive(p, q)
        for p in ((0, 1), (1, 0))
        for q in ((0, 1), (1, 0))
    )
    assert additive == ((0, 2), (1, 1), (2, 0))
    collapse = ind_pareto_front(
        ind_rule_parallel(p, q)
        for p in ((1, 0),)
        for q in ((0, 1), (1, 0))
    )
    assert collapse == ((1, 0),)
    cert = load_results()["certificates"]["pareto"]
    assert cert["masking_strict_dominance"]["equal_after_composition"] is True
    assert cert["unsupported_pareto_point"]["point_is_pareto_optimal"] is True
    assert cert["unsupported_pareto_point"]["point_is_supported"] is False
    assert cert["unsupported_pareto_point"]["weights_making_point_optimal"] == []
    assert cert["per_module_scalarisation_failure"]["failure"] is True
    assert cert["per_module_scalarisation_failure"]["true_composite_scalarised_min"] == "2"
    assert cert["per_module_scalarisation_failure"]["sum_of_per_module_minima"] == "3"
    assert cert["frontier_sizes"]["additive_front_larger_than_factor"] is True
    assert cert["frontier_sizes"]["parallel_collapse_smaller_than_product"] is True


# ---------------------------------------------------------------------------
# naive claims, open problems, caps
# ---------------------------------------------------------------------------


def test_naive_claim_ledger():
    data = load_results()
    naive = data["naive_claims"]
    assert len(naive) == 12
    assert [r["id"] for r in naive] == [f"N{i}" for i in range(1, 13)]
    assert all(r["status"] == "refuted" for r in naive)
    assert data["summary"]["refuted_naive_count"] == 12


def test_open_problems_recorded():
    problems = load_results()["open_problems"]
    assert len(problems) == 6
    assert [p["id"] for p in problems] == [f"Q{i}" for i in range(1, 7)]
    assert any("factor-separated" in p["text"] for p in problems)
    assert any("Pareto" in p["text"] for p in problems)


def test_caps_declared():
    caps = load_results()["caps"]
    assert caps["partial_maps_domain_max"] == 2
    assert caps["minimal_nontransitivity_domain"] == 1
    assert caps["csp_triangle_relation_systems"] == 4096
    assert caps["hypergraph_vars_max"] == 4
    assert caps["logical_carrier_max"] == 3
    assert caps["pareto_dim"] == 2
    assert caps["pareto_weight_max"] == 5
    assert core.UNDEF == -1
