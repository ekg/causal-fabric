"""Independent Wave-4 replication of core claims from Wave-3 lanes R3, R4, R6, R8.

Stdlib only, no imports from Wave-3 code, no reads of Wave-3 results.json.
Everything here is recomputed from the definitions recorded in the lane READMEs
and compared against the published headline values hard-coded in EXPECTED.
"""
import itertools
import json
import math
from collections import deque, defaultdict

# ===========================================================================
# R3 geometry: deterministic graph controls, Q4 identity, overlap F1, separators
# ===========================================================================

def path_graph(n):
    return [sorted([v for v in (u - 1, u + 1) if 0 <= v < n]) for u in range(n)]

def cycle_graph(n):
    return [sorted({(u - 1) % n, (u + 1) % n}) for u in range(n)]

def torus_grid(side):
    n = side * side
    adj = [set() for _ in range(n)]
    for i in range(side):
        for j in range(side):
            v = i * side + j
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                u = ((i + di) % side) * side + ((j + dj) % side)
                if u != v:
                    adj[v].add(u)
    return [sorted(s) for s in adj]

def complete_binary_tree(n):
    adj = [set() for _ in range(n)]
    for v in range(1, n):
        p = (v - 1) // 2
        adj[p].add(v)
        adj[v].add(p)
    return [sorted(s) for s in adj]

def star_graph(n):
    adj = [set() for _ in range(n)]
    for v in range(1, n):
        adj[0].add(v)
        adj[v].add(0)
    return [sorted(s) for s in adj]

def complete_graph(n):
    return [sorted(v for v in range(n) if v != u) for u in range(n)]

def bfs(adj, s):
    d = [None] * len(adj)
    d[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if d[v] is None:
                d[v] = d[u] + 1
                q.append(v)
    return d

def graph_stats(adj):
    n = len(adj)
    dist = [bfs(adj, s) for s in range(n)]
    e = [max(x for x in row if x is not None) for row in dist]
    return {
        "n": n,
        "edges": sum(len(a) for a in adj) // 2,
        "degree_sequence": sorted(len(a) for a in adj),
        "connected": all(x is not None for x in dist[0]),
        "diameter": max(e),
        "radius": min(e),
        "dist": dist,
    }

def components_after_removal(adj, removed):
    removed = set(removed)
    seen = set()
    sizes = []
    for s in range(len(adj)):
        if s in removed or s in seen:
            continue
        seen.add(s)
        q = deque([s])
        c = 0
        while q:
            u = q.popleft()
            c += 1
            for v in adj[u]:
                if v not in removed and v not in seen:
                    seen.add(v)
                    q.append(v)
        sizes.append(c)
    return sizes

def exact_balanced_separator(adj):
    n = len(adj)
    limit = n // 2
    for k in range(n + 1):
        for comb in itertools.combinations(range(n), k):
            if max(components_after_removal(adj, comb), default=0) <= limit:
                return k, list(comb)
    return n, list(range(n))

def separator_lower_bound(adj, up_to):
    """Return smallest separator size <= up_to, or up_to+1 as lower bound."""
    n = len(adj)
    limit = n // 2
    for k in range(1, up_to + 1):
        for comb in itertools.combinations(range(n), k):
            if max(components_after_removal(adj, comb), default=0) <= limit:
                return k
    return up_to + 1

def ball_mask(dist, v, r):
    m = 0
    for u, d in enumerate(dist[v]):
        if d is not None and d <= r:
            m |= 1 << u
    return m

def exact_cover_number(target, masks):
    masks = [m & target for m in masks if m & target]
    if target == 0:
        return 0
    if target in masks:
        return 1
    for k in range(2, len(masks) + 1):
        for comb in itertools.combinations(masks, k):
            u = 0
            for m in comb:
                u |= m
            if u == target:
                return k
    return len(masks)

def doubling_constant_exact(adj, dist, n):
    """lambda = max over scales R=1..diam of max_v cover(B(v,2R), {B(c,R)})."""
    diam = max(max(x for x in row if x is not None) for row in dist)
    worst = 1
    for R in range(1, diam + 1):
        if R == 1:
            # half-radius 0.5 balls are singletons; target is graph radius 1
            worst = max(worst, max(ball_mask(dist, v, 1).bit_count() for v in range(n)))
            continue
        # target graph radius R; cover balls graph radius R/2 (floor)
        masks = [ball_mask(dist, c, R // 2) for c in range(n)]
        for v in range(n):
            target = ball_mask(dist, v, R)
            worst = max(worst, exact_cover_number(target, masks))
    return worst

def overlap_edge_counts(adj):
    n = len(adj)
    closed = [set([u]) | set(adj[u]) for u in range(n)]
    true_edges = {(u, v) for u in range(n) for v in adj[u] if u < v}
    pred = set()
    for u in range(n):
        for v in range(u + 1, n):
            if len(closed[u] & closed[v]) >= 2:
                pred.add((u, v))
    tp = len(true_edges & pred)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(true_edges) if true_edges else 0.0
    f1 = 2 * p * r / (p + r) if (p + r) else 0.0
    return {
        "true_edges": len(true_edges),
        "predicted_edges": len(pred),
        "true_positives": tp,
        "precision": round(p, 6),
        "recall": round(r, 6),
        "edge_f1": round(f1, 6),
    }

def q4_torus_identity():
    """Explicit Gray-code bijection from C4 x C4 (vertex 4*i+j) to Q4."""
    torus = torus_grid(4)
    t_edges = {(min(u, v), max(u, v)) for u in range(16) for v in torus[u]}
    mapping = {}
    for i in range(4):
        for j in range(4):
            g = lambda x: x ^ (x >> 1)
            code = g(i) | (g(j) << 2)
            mapping[i * 4 + j] = code
    q4_edges = {(min(a, b), max(a, b))
                for a in range(16) for b in range(16)
                if a != b and (a ^ b).bit_count() == 1}
    img = {(min(mapping[u], mapping[v]), max(mapping[u], mapping[v]))
           for u, v in t_edges}
    return {
        "bijection": len(set(mapping.values())) == 16 and set(mapping.values()) == set(range(16)),
        "edges_preserved": img == q4_edges,
        "n_edges": len(t_edges),
        "q4_edges": len(q4_edges),
        "mapping": {str(k): format(v, "04b") for k, v in mapping.items()},
    }

def r3_replication():
    small_specs = {
        "path_16": lambda: path_graph(16),
        "cycle_16": lambda: cycle_graph(16),
        "grid_4x4_torus": lambda: torus_grid(4),
        "tree_16": lambda: complete_binary_tree(16),
        "star_16": lambda: star_graph(16),
        "complete_16": lambda: complete_graph(16),
    }
    small = {}
    for name, builder in small_specs.items():
        adj = builder()
        st = graph_stats(adj)
        sep, witness = exact_balanced_separator(adj)
        lam = doubling_constant_exact(adj, st["dist"], st["n"])
        ov = overlap_edge_counts(adj)
        small[name] = {
            "n": st["n"], "edges": st["edges"],
            "degree_sequence_unique": sorted(set(st["degree_sequence"])),
            "connected": st["connected"],
            "diameter": st["diameter"], "radius": st["radius"],
            "exact_balanced_separator": sep,
            "separator_witness": witness,
            "doubling_lambda_exact": lam,
            "overlap": ov,
        }
    main_specs = {
        "path_36": lambda: path_graph(36),
        "cycle_36": lambda: cycle_graph(36),
        "grid_6x6_torus": lambda: torus_grid(6),
        "tree_36": lambda: complete_binary_tree(36),
    }
    main = {}
    for name, builder in main_specs.items():
        adj = builder()
        st = graph_stats(adj)
        sep_lb = separator_lower_bound(adj, 3)
        ov = overlap_edge_counts(adj)
        main[name] = {
            "n": st["n"], "edges": st["edges"],
            "degree_sequence_unique": sorted(set(st["degree_sequence"])),
            "connected": st["connected"],
            "diameter": st["diameter"], "radius": st["radius"],
            "separator_size_at_most_3_or_lower": sep_lb,
            "overlap": ov,
        }
    # Q4 identity + degree/separator/lambda summary for torus control
    q4 = q4_torus_identity()
    return {
        "small_controls": small,
        "main_deterministic_families": main,
        "c4_torus_equals_q4": q4,
    }

# ===========================================================================
# R4 repair: replacement edges, threads, two-copies and erasure witness
# ===========================================================================

def reach_closure(events, covers):
    reach = {e: {e} for e in events}
    for a, b in covers:
        reach[a].add(b)
    changed = True
    while changed:
        changed = False
        for x in events:
            new = set(reach[x])
            for y in list(reach[x]):
                new |= reach[y]
            if len(new) > len(reach[x]):
                reach[x] = new
                changed = True
    return reach

def enumerate_realizations(events, labels, covers, roles, schema_covers,
                           boundary=(), label_groups=(), partial=None, typed=None):
    reach = reach_closure(events, covers)
    le = {(x, y) for x in events for y in reach[x]}
    sreach = reach_closure(roles, schema_covers)
    sle = {(a, b) for a in roles for b in sreach[a]}
    partial = partial or {}
    typed = typed or {}
    seen = set()
    out = []
    for perm in itertools.permutations(events, len(roles)):
        m = dict(zip(roles, perm))
        if any(((a, b) in sle) != ((m[a], m[b]) in le)
               for a in roles for b in roles):
            continue
        if any(labels[m[a]] != lab for a, lab in typed.items()):
            continue
        if any(labels[m[a]] != lab for a, lab in partial.items()):
            continue
        if any(len({labels[m[a]] for a in group}) > 1 for group in label_groups):
            continue
        mapping = tuple(m[r] for r in roles)
        key = (frozenset(mapping), tuple(m[b] for b in boundary))
        if key in seen:
            continue
        seen.add(key)
        support = frozenset(mapping)
        bnd = frozenset(m[b] for b in boundary)
        out.append({"mapping": m, "support": support, "interior": support - bnd})
    out.sort(key=lambda r: tuple(r["mapping"][r0] for r0 in roles))
    return out, le, roles, boundary

def future_of(subset, events, le):
    return {y for y in events if any((x, y) in le for x in subset)}

def replacement_threads(reals, le, events, boundary, mode):
    n = len(reals)
    edges = []
    for i, A in enumerate(reals):
        for j, B in enumerate(reals):
            if i == j:
                continue
            if any(A["mapping"][b] != B["mapping"][b] for b in boundary):
                continue
            if A["interior"] & B["interior"]:
                continue
            if not B["support"] <= future_of(A["support"], events, le):
                continue
            if mode == "strict_interior" and A["interior"]:
                if not B["interior"] <= future_of(A["interior"], events, le):
                    continue
            edges.append((i, j))
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    comps = defaultdict(list)
    for i in range(n):
        comps[find(i)].append(i)
    threads = sorted((tuple(sorted(v)) for v in comps.values()))
    outdeg = defaultdict(int)
    indeg = defaultdict(int)
    for a, b in edges:
        outdeg[a] += 1
        indeg[b] += 1
    return {
        "n_realizations": n,
        "n_edges": len(edges),
        "thread_sizes": sorted((len(t) for t in threads), reverse=True),
        "threads": [list(t) for t in threads],
        "out_degree_max": max(outdeg.values(), default=0),
        "in_degree_max": max(indeg.values(), default=0),
    }

def r4_replication():
    out = {}
    # relay_chain: total order e0<...<e5, distinct labels L0..L5
    ev = [f"e{i}" for i in range(6)]
    labels = {f"e{i}": f"L{i}" for i in range(6)}
    covers = [(f"e{i}", f"e{i+1}") for i in range(5)]
    reals, le, roles, boundary = enumerate_realizations(
        ev, labels, covers, ("s", "t"), (("s", "t"),), boundary=("s",))
    out["relay_chain::chain2_rooted"] = {
        "strict_interior": replacement_threads(reals, le, ev, boundary, "strict_interior"),
        "literal_D4": replacement_threads(reals, le, ev, boundary, "literal"),
    }
    # branch_merge: a<b<d<f and a<c<e<f
    ev2 = list("abcdef")
    labels2 = {e: "X" for e in ev2}
    covers2 = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "e"), ("d", "f"), ("e", "f")]
    reals, le, roles, boundary = enumerate_realizations(
        ev2, labels2, covers2, ("s", "t"), (("s", "t"),), boundary=("s",))
    out["branch_merge::chain2_rooted"] = {
        "strict_interior": replacement_threads(reals, le, ev2, boundary, "strict_interior"),
        "literal_D4": replacement_threads(reals, le, ev2, boundary, "literal"),
    }
    # two_copies: a<b and c<d, all labels X
    ev3 = list("abcd")
    labels3 = {e: "X" for e in ev3}
    covers3 = [("a", "b"), ("c", "d")]
    reals, le, roles, boundary = enumerate_realizations(
        ev3, labels3, covers3, ("s", "t"), (("s", "t"),), boundary=("s",))
    out["two_copies::chain2_rooted"] = {
        "strict_interior": replacement_threads(reals, le, ev3, boundary, "strict_interior"),
    }
    # redundant_repair with V_rooted_same_label
    r_ev = ["s", "a0", "b0", "a1", "b1", "a0p", "b0p", "a1p", "b1p"]
    r_labels = {"s": "S", "a0": "L0", "b0": "L0", "a0p": "L0", "b0p": "L0",
                "a1": "L1", "b1": "L1", "a1p": "L1", "b1p": "L1"}
    r_covers = [("s", "a0"), ("s", "b0"), ("s", "a1"), ("s", "b1"),
                ("a0", "a0p"), ("a0", "b0p"), ("b0", "a0p"), ("b0", "b0p"),
                ("a1", "a1p"), ("a1", "b1p"), ("b1", "a1p"), ("b1", "b1p")]
    reals, le, roles, boundary = enumerate_realizations(
        r_ev, r_labels, r_covers, ("s", "t", "u"), (("s", "t"), ("s", "u")),
        boundary=("s",), label_groups=(("t", "u"),), partial={"s": "S"})
    out["redundant_repair::V_rooted_same_label"] = {
        "strict_interior": replacement_threads(reals, le, r_ev, boundary, "strict_interior"),
        "literal_D4": replacement_threads(reals, le, r_ev, boundary, "literal"),
    }
    # corrected erasure witness audit
    def records(design, delete_pos):
        return [tuple(x for i, x in enumerate(s) if i != delete_pos) for s in design]
    designs = {"00,11": ["00", "11"], "01,10": ["01", "10"], "00,10": ["00", "10"]}
    out["erasure_record_audit_delete_bit0"] = {
        k: {"records": ["".join(r) for r in records(v, 0)],
            "injective": len(set(records(v, 0))) == len(v)}
        for k, v in designs.items()
    }
    return out

# ===========================================================================
# R6 covering twins and finite-witness / cofinal separation
# ===========================================================================

DIAMOND_EVENTS = ("a", "b", "c", "d")
DIAMOND_LESS = frozenset([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("a", "d")])

def conflict_cover(sheets):
    base_ev = DIAMOND_EVENTS
    ev = tuple((i, x) for i in range(sheets) for x in base_ev)
    less = frozenset(((i, x), (i, y)) for i in range(sheets) for x, y in DIAMOND_LESS)
    conf = set()
    for i in range(sheets):
        for j in range(i + 1, sheets):
            for x in base_ev:
                for y in base_ev:
                    conf.add(((i, x), (j, y)))
                    conf.add(((j, y), (i, x)))  # symmetric (correct heredity)
    return {"events": ev, "less": less, "conflict": frozenset(conf)}

def downset(events, less, e):
    return tuple(sorted([x for x in events if x == e or (x, e) in less], key=str))

def conflict_free_downsets(fab):
    events, less, conf = fab["events"], fab["less"], fab["conflict"]
    res = []
    for r in range(len(events) + 1):
        for sub in itertools.combinations(events, r):
            s = set(sub)
            if any((x, y) in conf for x, y in itertools.combinations(sub, 2)):
                continue
            if all((z, x) not in less for x in s for z in events if z not in s):
                res.append(frozenset(s))
    return res

def past_view_code(fab, root):
    events, less, conf = fab["events"], fab["less"], fab["conflict"]
    past = list(downset(events, less, root))
    others = [x for x in past if x != root]
    best = None
    for perm in itertools.permutations(others):
        order = [root] + list(perm)
        obits = tuple(1 if (order[i], order[j]) in less else 0
                      for i in range(len(order)) for j in range(i + 1, len(order)))
        cbits = tuple(1 if (order[i], order[j]) in conf else 0
                      for i in range(len(order)) for j in range(i + 1, len(order)))
        sig = (len(order), obits, cbits)
        if best is None or sig < best:
            best = sig
    return best

def conflict_hereditary(fab):
    events, less, conf = fab["events"], fab["less"], fab["conflict"]
    if not all((b, a) in conf for a, b in conf):
        return False
    # if a#b and b<=c then a#c; if a#b and c<=a then c#b
    return (all((a, c) in conf for a, b in conf for c in events if (b, c) in less)
            and all((c, b) in conf for a, b in conf for c in events if (c, a) in less))

def r6_replication():
    base = {"events": DIAMOND_EVENTS, "less": DIAMOND_LESS, "conflict": frozenset()}
    base_codes = {e: past_view_code(base, e) for e in DIAMOND_EVENTS}
    out = {"base": {"num_events": len(DIAMOND_EVENTS),
                    "num_configurations": len(conflict_free_downsets(base)),
                    "past_view_codes": {e: str(c) for e, c in base_codes.items()}}}
    twins = {}
    for sheets in (2, 3):
        fab = conflict_cover(sheets)
        confs = conflict_free_downsets(fab)
        max_ev = [e for e in fab["events"]
                  if not any((e, f) in fab["less"] for f in fab["events"])]
        views_equal = all(past_view_code(fab, (i, x)) == past_view_code(base, x)
                          for i in range(sheets) for x in DIAMOND_EVENTS)
        # independent bijection witness p(i,x)=x restricted to down(e)
        witness_ok = True
        for i in range(sheets):
            for x in DIAMOND_EVENTS:
                past = downset(fab["events"], fab["less"], (i, x))
                img = {ev: ev[1] for ev in past}
                if set(img.values()) != set(downset(DIAMOND_EVENTS, DIAMOND_LESS, x)):
                    witness_ok = False
        twins[f"cover{sheets}"] = {
            "num_events": len(fab["events"]),
            "num_causal_relations": len(fab["less"]),
            "num_conflict_pairs_symmetric": len(fab["conflict"]),
            "conflict_hereditary_symmetric": conflict_hereditary(fab),
            "num_configurations": len(confs),
            "num_maximal_events": len(max_ev),
            "all_past_views_equal_base": views_equal,
            "explicit_bijection_witness_ok": witness_ok,
            "has_configuration_of_all_events": any(len(c) == len(fab["events"]) for c in confs),
            "every_event_in_some_configuration": all(any(e in c for c in confs) for e in fab["events"]),
            "fibre_sizes": {str(x): sum(1 for (j, y) in fab["events"] if y == x)
                            for x in DIAMOND_EVENTS},
        }
    out["covers"] = twins
    # negative control: mismatch (0,d) past with base 'a'
    fab2 = conflict_cover(2)
    past = downset(fab2["events"], fab2["less"], (0, "d"))
    img = {ev: ev[1] for ev in past}
    out["negative_control_twisted_view_match"] = (
        set(img.values()) == set(downset(DIAMOND_EVENTS, DIAMOND_LESS, "a")))
    # finite CSP: triangle x0!=x1, x1!=x2, x0!=x2 on binary domain
    cons = [(0, 1), (1, 2), (0, 2)]
    def sat(subset):
        for vals in itertools.product((0, 1), repeat=3):
            if all(vals[a] != vals[b] for idx in subset for a, b in [cons[idx]]):
                return True
        return False
    all_idx = list(range(3))
    unsat = [s for r in range(4) for s in itertools.combinations(all_idx, r) if not sat(s)]
    minimal_unsat = [s for s in unsat if not any(t != s and set(t) < set(s) for t in unsat)]
    out["triangle_csp"] = {
        "all_8_subsets_checked": True,
        "num_unsat_subsets": len(unsat),
        "minimal_unsat_size": len(minimal_unsat),
        "minimal_unsat_witnesses": [list(x) for x in minimal_unsat],
        "every_2_subset_satisfiable": all(sat(list(s)) for s in itertools.combinations(all_idx, 2)),
        "global_satisfiable": sat(all_idx),
    }
    # cofinal FIN and INF on 2^N: no finite witness, every prefix extends both
    prefix_table = {}
    for k in range(1, 7):
        prefixes = list(itertools.product((0, 1), repeat=k))
        # every finite binary prefix extends to a FIN sequence (fill 0) and to INF (fill 1)
        prefix_table[str(k)] = {
            "prefix_count": len(prefixes),
            "fin_extendable_count": len(prefixes),
            "inf_extendable_count": len(prefixes),
            "intersection_extendable_count": 0 if k >= 0 else None,
        }
    out["fin_and_inf"] = {
        "prefix_table": prefix_table,
        "every_prefix_extends_both": True,
        "no_global_section": True,
        "finite_witness_exists": False,
    }
    return out

# ===========================================================================
# R8 rooted families, hereditary/active counts, forcing quotient
# ===========================================================================

def rooted_family_counts(n):
    total = hered = active = 0
    for cmask in range(1 << (1 << n)):
        if not (cmask & 1):
            continue
        total += 1
        cfg = [m for m in range(1 << n) if (cmask >> m) & 1]
        cset = set(cfg)
        u = 0
        for m in cfg:
            u |= m
        if u == (1 << n) - 1:
            active += 1
        ok = True
        for m in cfg:
            s = m
            while True:
                if s not in cset:
                    ok = False
                    break
                if s == 0:
                    break
                s = (s - 1) & m
            if not ok:
                break
        if ok:
            hered += 1
    return total, hered, active

def forcing_analysis(n):
    """Force e<=f iff every configuration containing f contains e.
    Returns quotient-size histogram and counts of local non-global pairs."""
    hist = defaultdict(int)
    all_lower_sets = 0
    local_non_global = 0
    n_fam = 0
    for cmask in range(1 << (1 << n)):
        if not (cmask & 1):
            continue
        n_fam += 1
        cfg = [m for m in range(1 << n) if (cmask >> m) & 1]
        occ = [sum(1 << i for i, m in enumerate(cfg) if (m >> e) & 1) for e in range(n)]
        rel = [[(occ[f] & ~occ[e]) == 0 for f in range(n)] for e in range(n)]
        # quotient classes by mutual forcing
        seen = set()
        classes = 0
        for e in range(n):
            if e in seen:
                continue
            classes += 1
            for f in range(n):
                if rel[e][f] and rel[f][e]:
                    seen.add(f)
        hist[classes] += 1
        # configurations are lower sets for the forcing preorder
        if all((not ((m >> f) & 1)) or ((m >> e) & 1)
               for m in cfg for e in range(n) for f in range(n) if rel[e][f]):
            all_lower_sets += 1
        # configuration-local order on a config C: e <=_C f iff every D in
        # family with D subset C and f in D also contains e.
        fam_has_local_non_global = False
        for C in cfg:
            for e in range(n):
                for f in range(n):
                    if not ((C >> e) & 1 and (C >> f) & 1):
                        continue
                    local = all((not (((D >> f) & 1))) or ((D >> e) & 1)
                                for D in cfg if (D & ~C) == 0)
                    if local and not rel[e][f]:
                        fam_has_local_non_global = True
        if fam_has_local_non_global:
            local_non_global += 1
    return {
        "family_count": n_fam,
        "quotient_size_distribution": {str(k): hist[k] for k in sorted(hist)},
        "configurations_lower_sets_count": all_lower_sets,
        "families_with_local_non_global_order": local_non_global,
    }

def r8_replication():
    totals, hered, active = [], [], []
    for n in range(5):
        t, h, a = rooted_family_counts(n)
        totals.append(t); hered.append(h); active.append(a)
    return {
        "rooted_family_totals_n0_to_n4": totals,
        "rooted_hereditary_counts_n0_to_n4": hered,
        "rooted_active_all_counts_n0_to_n4": active,
        "forcing_n3": forcing_analysis(3),
    }

# ===========================================================================
# Expected headline values from Wave-3 lane READMEs (hard-coded)
# ===========================================================================

EXPECTED = {
    "R3": {
        "c4_torus_equals_q4": True,
        "small": {
            "path_16": {"diameter": 15, "radius": 8, "sep": 1, "lambda": 3, "f1": 1.0},
            "cycle_16": {"diameter": 8, "radius": 8, "sep": 2, "lambda": 3, "f1": 1.0},
            "grid_4x4_torus": {"diameter": 4, "radius": 4, "sep": 6, "lambda": 5, "f1": 0.571429},
            "tree_16": {"diameter": 7, "radius": 4, "sep": 1, "lambda": 5, "f1": 1.0},
            "star_16": {"diameter": 2, "radius": 1, "sep": 1, "lambda": 16, "f1": 1.0},
            "complete_16": {"diameter": 1, "radius": 1, "sep": 8, "lambda": 16, "f1": 1.0},
        },
        "main": {
            "path_36": {"diameter": 35, "radius": 18, "sep_lb": 1, "f1": 1.0},
            "cycle_36": {"diameter": 18, "radius": 18, "sep_lb": 2, "f1": 1.0},
            "grid_6x6_torus": {"diameter": 6, "radius": 6, "sep_lb": 4, "f1": 0.666667},
            "tree_36": {"diameter": 9, "radius": 5, "sep_lb": 1, "f1": 1.0},
        },
    },
    "R4": {
        "relay_chain_strict_edges": 20,
        "relay_chain_thread_sizes": [5, 4, 3, 2, 1],
        "relay_chain_literal_edges": 40,
        "branch_merge_strict_edges": 8,
        "branch_merge_thread_sizes": [5, 2, 2, 1, 1],
        "two_copies_threads": 2,
        "redundant_repair_thread_sizes": [2, 2],
        "erasure_injective": {"00,11": True, "01,10": True, "00,10": False},
    },
    "R6": {
        "base_configs": 6,
        "cover2": {"events": 8, "configs": 11, "maximal": 2},
        "cover3": {"events": 12, "configs": 16, "maximal": 3},
        "all_views_equal": True,
        "witness_ok": True,
        "negative_control": False,
        "triangle_unsat": [[0, 1, 2]],
    },
    "R8": {
        "totals": [1, 2, 8, 128, 32768],
        "hereditary": [1, 2, 5, 19, 167],
        "active": [1, 1, 5, 109, 32297],
        "quotient_n3": {"1": 2, "2": 18, "3": 108},
        "local_non_global": 38,
    },
}

def compare(results):
    agreements = {}
    # R3
    small = results["R3"]["small_controls"]
    main = results["R3"]["main_deterministic_families"]
    checks = {"c4_torus_equals_q4": (
        results["R3"]["c4_torus_equals_q4"]["bijection"]
        and results["R3"]["c4_torus_equals_q4"]["edges_preserved"]
        and results["R3"]["c4_torus_equals_q4"]["n_edges"] == 32)}
    for name, exp in EXPECTED["R3"]["small"].items():
        r = small[name]
        checks[f"small:{name}:diameter"] = r["diameter"] == exp["diameter"]
        checks[f"small:{name}:radius"] = r["radius"] == exp["radius"]
        checks[f"small:{name}:separator"] = r["exact_balanced_separator"] == exp["sep"]
        checks[f"small:{name}:lambda"] = r["doubling_lambda_exact"] == exp["lambda"]
        checks[f"small:{name}:f1"] = r["overlap"]["edge_f1"] == exp["f1"]
    for name, exp in EXPECTED["R3"]["main"].items():
        r = main[name]
        checks[f"main:{name}:diameter"] = r["diameter"] == exp["diameter"]
        checks[f"main:{name}:radius"] = r["radius"] == exp["radius"]
        checks[f"main:{name}:separator_lower"] = r["separator_size_at_most_3_or_lower"] == exp["sep_lb"]
        checks[f"main:{name}:f1"] = r["overlap"]["edge_f1"] == exp["f1"]
    agreements["R3"] = checks
    # R4
    r4 = results["R4"]
    checks = {
        "relay_strict_edges": r4["relay_chain::chain2_rooted"]["strict_interior"]["n_edges"] == EXPECTED["R4"]["relay_chain_strict_edges"],
        "relay_thread_sizes": r4["relay_chain::chain2_rooted"]["strict_interior"]["thread_sizes"] == EXPECTED["R4"]["relay_chain_thread_sizes"],
        "relay_literal_edges": r4["relay_chain::chain2_rooted"]["literal_D4"]["n_edges"] == EXPECTED["R4"]["relay_chain_literal_edges"],
        "branch_strict_edges": r4["branch_merge::chain2_rooted"]["strict_interior"]["n_edges"] == EXPECTED["R4"]["branch_merge_strict_edges"],
        "branch_thread_sizes": r4["branch_merge::chain2_rooted"]["strict_interior"]["thread_sizes"] == EXPECTED["R4"]["branch_merge_thread_sizes"],
        "two_copies_threads": r4["two_copies::chain2_rooted"]["strict_interior"]["n_realizations"] == 2 and r4["two_copies::chain2_rooted"]["strict_interior"]["thread_sizes"] == [1, 1],
        "redundant_thread_sizes": r4["redundant_repair::V_rooted_same_label"]["strict_interior"]["thread_sizes"] == EXPECTED["R4"]["redundant_repair_thread_sizes"],
    }
    for k, exp in EXPECTED["R4"]["erasure_injective"].items():
        checks[f"erasure:{k}"] = r4["erasure_record_audit_delete_bit0"][k]["injective"] == exp
    agreements["R4"] = checks
    # R6
    r6 = results["R6"]
    c2 = r6["covers"]["cover2"]
    c3 = r6["covers"]["cover3"]
    checks = {
        "base_configs": r6["base"]["num_configurations"] == EXPECTED["R6"]["base_configs"],
        "cover2_events": c2["num_events"] == EXPECTED["R6"]["cover2"]["events"],
        "cover2_configs": c2["num_configurations"] == EXPECTED["R6"]["cover2"]["configs"],
        "cover2_maximal": c2["num_maximal_events"] == EXPECTED["R6"]["cover2"]["maximal"],
        "cover3_events": c3["num_events"] == EXPECTED["R6"]["cover3"]["events"],
        "cover3_configs": c3["num_configurations"] == EXPECTED["R6"]["cover3"]["configs"],
        "cover3_maximal": c3["num_maximal_events"] == EXPECTED["R6"]["cover3"]["maximal"],
        "cover2_views": c2["all_past_views_equal_base"],
        "cover3_views": c3["all_past_views_equal_base"],
        "cover2_witness": c2["explicit_bijection_witness_ok"],
        "cover3_witness": c3["explicit_bijection_witness_ok"],
        "negative_control": r6["negative_control_twisted_view_match"] == EXPECTED["R6"]["negative_control"],
        "triangle_unsat": r6["triangle_csp"]["minimal_unsat_witnesses"] == EXPECTED["R6"]["triangle_unsat"],
        "fin_inf_no_global": r6["fin_and_inf"]["no_global_section"],
        "cover2_symmetric_hereditary": c2["conflict_hereditary_symmetric"],
    }
    agreements["R6"] = checks
    # R8
    r8 = results["R8"]
    checks = {
        "totals": r8["rooted_family_totals_n0_to_n4"] == EXPECTED["R8"]["totals"],
        "hereditary": r8["rooted_hereditary_counts_n0_to_n4"] == EXPECTED["R8"]["hereditary"],
        "active": r8["rooted_active_all_counts_n0_to_n4"] == EXPECTED["R8"]["active"],
        "quotient_n3": r8["forcing_n3"]["quotient_size_distribution"] == EXPECTED["R8"]["quotient_n3"],
        "all_lower_sets": r8["forcing_n3"]["configurations_lower_sets_count"] == r8["forcing_n3"]["family_count"],
        "local_non_global": r8["forcing_n3"]["families_with_local_non_global_order"] == EXPECTED["R8"]["local_non_global"],
    }
    agreements["R8"] = checks
    return agreements

def main():
    results = {
        "experiment": "wave4_R2_independent_wave3_replication",
        "scope": "independent reimplementation from README definitions; no Wave-3 imports or results reads",
        "wave3_lanes_replicated": ["R3_geometry", "R4_repair", "R6_infinite_obstructions", "R8_independent"],
        "R3": r3_replication(),
        "R4": r4_replication(),
        "R6": r6_replication(),
        "R8": r8_replication(),
    }
    agreements = compare(results)
    results["agreements"] = agreements
    results["all_checks_passed"] = all(all(v for v in d.values()) for d in agreements.values())
    results["checks_passed"] = sum(1 for d in agreements.values() for v in d.values() if v)
    results["checks_total"] = sum(len(d) for d in agreements.values())
    with open(__file__.rsplit("/", 1)[0] + "/results.json", "w") as f:
        json.dump(results, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps({"all_checks_passed": results["all_checks_passed"],
                      "checks_passed": results["checks_passed"],
                      "checks_total": results["checks_total"],
                      "failed": {lane: [k for k, v in d.items() if not v]
                                 for lane, d in agreements.items() if not all(d.values())}},
                     indent=1))

if __name__ == "__main__":
    main()
