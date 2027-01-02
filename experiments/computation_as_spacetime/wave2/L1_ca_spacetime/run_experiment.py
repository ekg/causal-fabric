#!/usr/bin/env python3
"""L1_ca_spacetime: anonymous complete spacetime event fabrics from finite CAs.

Standard-library only. Generates entire spacetime fabrics for Rule 90, Rule 110,
2D Conway Life and a reversible block CA (CNOT gate). Output fabrics contain only
anonymous event ids, state bits, and directed causal-template edges: no cell
coordinates, timestamps, cell identities, update schedules or rule labels.
Analyses compute labelled vs anonymous invariants, syntactic vs perturbation-based
effective dependence, reconstruction of local structure/rank/dimension/arrow, and
explicit non-identifiability counterexamples.
"""
import collections
import hashlib
import json
import math
import os
import random
import statistics
import sys
import time

START = time.time()

# ---------- elementary / 2D rules ----------

def eca(rule, l, c, r):
    return (rule >> (4 * l + 2 * c + r)) & 1

def life(nb, alive):
    return 1 if (nb == 3 or (alive and nb == 2)) else 0

# ---------- ground-truth builders (coordinates/timestamps live ONLY here) ----------

def _init_bits(n, seed, p=0.5):
    rng = random.Random(seed)
    bits = [1 if rng.random() < p else 0 for _ in range(n)]
    if not any(bits):
        bits[0] = 1
    return bits

def build_1d(name, rule, n, T, init):
    # old id = t*n + x
    states = [init[:]]
    for t in range(T):
        prev = states[-1]
        states.append([eca(rule, prev[(x - 1) % n], prev[x], prev[(x + 1) % n]) for x in range(n)])
    events = []
    for t in range(T + 1):
        for x in range(n):
            events.append({"id": t * n + x, "x": x, "y": 0, "t": t, "state": states[t][x]})
    edges = []
    for t in range(T):
        for x in range(n):
            v = (t + 1) * n + x
            for dx in (-1, 0, 1):
                u = t * n + (x + dx) % n
                edges.append((u, v))
    return {"name": name, "rule": rule, "n": n, "T": T, "dim": 1, "events": events,
            "states_layers": states, "edges_template": edges, "init": init[:]}

def build_1d_template(name, radius, n, T):
    # causal-only container fabric with spatial radius r; synthetic states all 0 (not a dynamics)
    events = []
    for t in range(T + 1):
        for x in range(n):
            events.append({"id": t * n + x, "x": x, "y": 0, "t": t, "state": 0})
    edges = []
    for t in range(T):
        for x in range(n):
            v = (t + 1) * n + x
            for dx in range(-radius, radius + 1):
                u = t * n + (x + dx) % n
                edges.append((u, v))
    return {"name": name, "rule": None, "n": n, "T": T, "dim": 1, "events": events,
            "states_layers": [[0] * n for _ in range(T + 1)],
            "edges_template": edges, "init": [0] * n}

def build_life(nx, ny, T, init):
    # init: list of ny lists of nx bits; old id = t*nx*ny + y*nx + x
    N = nx * ny
    states = [[row[:] for row in init]]
    for t in range(T):
        prev = states[-1]
        cur = [[0] * nx for _ in range(ny)]
        for y in range(ny):
            for x in range(nx):
                s = 0
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        s += prev[(y + dy) % ny][(x + dx) % nx]
                cur[y][x] = life(s, prev[y][x])
        states.append(cur)
    events = []
    for t in range(T + 1):
        for y in range(ny):
            for x in range(nx):
                events.append({"id": t * N + y * nx + x, "x": x, "y": y, "t": t,
                               "state": states[t][y][x]})
    edges = []
    for t in range(T):
        for y in range(ny):
            for x in range(nx):
                v = (t + 1) * N + y * nx + x
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        u = t * N + ((y + dy) % ny) * nx + ((x + dx) % nx)
                        edges.append((u, v))
    return {"name": "life", "rule": "B3/S23", "nx": nx, "ny": ny, "n": N, "T": T, "dim": 2,
            "events": events, "states_layers": states, "edges_template": edges,
            "init": init}

def build_block_cnot(n, T, init):
    # reversible 1D block CA; step t uses pairing offset = t % 2;
    # gate G(a,b) = (a, a XOR b) on each pair; G is an involution.
    # Template edges: both pair cells at t are causal inputs to both outputs at t+1.
    assert n % 2 == 0
    layers = [init[:]]
    pairings = []
    for t in range(T):
        prev = layers[-1]
        off = t % 2
        if off == 0:
            pairs = [(2 * k, 2 * k + 1) for k in range(n // 2)]
        else:
            pairs = [(2 * k + 1, (2 * k + 2) % n) for k in range(n // 2)]
        pairings.append(pairs)
        cur = prev[:]
        for a, b in pairs:
            cur[a] = prev[a]
            cur[b] = prev[a] ^ prev[b]
        layers.append(cur)
    events = []
    for t in range(T + 1):
        for x in range(n):
            events.append({"id": t * n + x, "x": x, "y": 0, "t": t, "state": layers[t][x]})
    edges = []
    for t in range(T):
        for a, b in pairings[t]:
            for u in (t * n + a, t * n + b):
                for v in ((t + 1) * n + a, (t + 1) * n + b):
                    edges.append((u, v))
    return {"name": "block_cnot", "rule": "block CNOT G(a,b)=(a,a xor b)", "n": n, "T": T,
            "dim": 1, "events": events, "states_layers": layers, "edges_template": edges,
            "init": init[:], "pairings": pairings}

# ---------- anonymized output fabric ----------

def anonymize(gt, seed):
    rng = random.Random(seed)
    N = len(gt["events"])
    perm = list(range(N))
    rng.shuffle(perm)  # old id -> new id
    new_states = [0] * N
    for e in gt["events"]:
        new_states[perm[e["id"]]] = e["state"]
    fab_events = [{"id": i, "state": new_states[i]} for i in range(N)]
    fab_edges = sorted((perm[u], perm[v]) for u, v in gt["edges_template"])
    fabric = {
        "format": "anonymous_event_fabric/v1",
        "event_schema": {"id": "opaque integer", "state": "bit value"},
        "edge_schema": "[cause_event_id, effect_event_id] causal-template cover relation",
        "events": fab_events,
        "edges": [list(e) for e in fab_edges],
    }
    return fabric, perm

def check_anonymous(fabric):
    allowed_event_keys = {"id", "state"}
    for e in fabric["events"]:
        assert set(e.keys()) <= allowed_event_keys, e.keys()
    forbidden = {"x", "y", "t", "time", "timestamp", "coord", "cell", "rule"}
    text = json.dumps(fabric)
    # no forbidden keys appear anywhere in the serialized fabric
    def walk(o):
        if isinstance(o, dict):
            assert not (set(o.keys()) & forbidden), set(o.keys()) & forbidden
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(fabric)
    return {"anonymous_check": True, "forbidden_keys_absent": sorted(forbidden),
            "serialized_bytes": len(text)}

# ---------- graph utilities on anonymous fabrics ----------

def adjacency(N, edges):
    out_adj = [[] for _ in range(N)]
    in_adj = [[] for _ in range(N)]
    for u, v in edges:
        out_adj[u].append(v)
        in_adj[v].append(u)
    return out_adj, in_adj

def rank_and_graded(N, in_adj, out_adj):
    indeg = [len(in_adj[v]) for v in range(N)]
    q = collections.deque([v for v in range(N) if indeg[v] == 0])
    topo = []
    while q:
        v = q.popleft()
        topo.append(v)
        for w in out_adj[v]:
            indeg[w] -= 1
            if indeg[w] == 0:
                q.append(w)
    assert len(topo) == N, "fabric graph must be a DAG"
    rank = [0] * N
    for v in topo:
        if in_adj[v]:
            rank[v] = 1 + max(rank[u] for u in in_adj[v])
    # shortest-path rank from sources, to test gradedness
    srank = [0] * N
    for v in topo:
        if in_adj[v]:
            srank[v] = 1 + min(srank[u] for u in in_adj[v])
    graded = all(rank[v] == srank[v] for v in range(N))
    levels = collections.Counter(rank)
    return {"topo": topo, "rank": rank, "graded": graded,
            "height": max(rank) if rank else 0, "levels": levels}

def transitive_reach(N, out_adj, topo):
    reach = [0] * N
    for v in reversed(topo):
        mask = 0
        for w in out_adj[v]:
            mask |= (1 << w) | reach[w]
        reach[v] = mask
    return reach

def comparability_count(reach):
    return sum(m.bit_count() for m in reach)

def wl_signature(N, edges, states=None, state_gauge_complement=False, rounds=4):
    # 1-dimensional Weisfeiler-Leman colour refinement including in/out edge directions.
    out_adj, in_adj = adjacency(N, edges)
    if states is None:
        colors = [0] * N
    else:
        colors = list(states)
    for _ in range(rounds):
        new = [0] * N
        table = {}
        for v in range(N):
            key = (colors[v],
                   tuple(sorted(colors[u] for u in in_adj[v])),
                   tuple(sorted(colors[w] for w in out_adj[v])))
            if key not in table:
                table[key] = len(table)
            new[v] = table[key]
        colors = new
    sig = tuple(sorted(collections.Counter(colors).values()))
    if states is not None and state_gauge_complement:
        c2 = [1 - s for s in states]
        colors2 = list(c2)
        for _ in range(rounds):
            new = [0] * N
            table = {}
            for v in range(N):
                key = (colors2[v],
                       tuple(sorted(colors2[u] for u in in_adj[v])),
                       tuple(sorted(colors2[w] for w in out_adj[v])))
                if key not in table:
                    table[key] = len(table)
                new[v] = table[key]
            colors2 = new
        sig2 = tuple(sorted(collections.Counter(colors2).values()))
        sig = min(sig, sig2)
    h = hashlib.sha256(repr(sig).encode()).hexdigest()[:16]
    return {"sig_hash": h, "num_color_classes": len(sig),
            "rounds": rounds, "state_colored": states is not None,
            "mod_complement_gauge": bool(state_gauge_complement)}

def determinism_from_in(N, in_adj, states):
    """Use in-neighbour state tuple as context; measure ambiguity of own state.
    Only contexts observed >=2 times are counted. Also report exact functionality."""
    groups = collections.defaultdict(set)
    occurs = collections.Counter()
    for v in range(N):
        if not in_adj[v]:
            continue
        key = tuple(states[u] for u in sorted(in_adj[v]))
        occurs[key] += 1
        groups[key].add(states[v])
    repeated = [k for k, c in occurs.items() if c >= 2]
    ambiguous = [k for k in repeated if len(groups[k]) > 1]
    all_amb = [k for k, s in groups.items() if len(s) > 1]
    return {
        "contexts_observed": len(groups),
        "repeated_contexts": len(repeated),
        "ambiguous_repeated_contexts": len(ambiguous),
        "ambiguity_rate_repeated": round(len(ambiguous) / len(repeated), 6) if repeated else None,
        "ambiguous_all_contexts": len(all_amb),
        "functional_on_observed_support": len(all_amb) == 0,
    }

def determinism_forward_reverse(N, edges, states):
    out_adj, in_adj = adjacency(N, edges)
    fwd = determinism_from_in(N, in_adj, states)
    rev = determinism_from_in(N, out_adj, states)
    return {"forward": fwd, "reverse": rev}

# ---------- reconstruction: rank, local neighborhood, overlap, dimension ----------

def _overlap_histogram(nodes, sets_by_node):
    hist = collections.Counter()
    total = len(nodes) * (len(nodes) - 1) // 2
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            inter = len(sets_by_node[nodes[i]] & sets_by_node[nodes[j]])
            if inter:
                hist[inter] += 1
    return hist, total

def _threshold_graph_summary(nodes, sets_by_node, threshold):
    adj = {v: set() for v in nodes}
    for i in range(len(nodes)):
        vi = nodes[i]
        for j in range(i + 1, len(nodes)):
            vj = nodes[j]
            if len(sets_by_node[vi] & sets_by_node[vj]) >= threshold:
                adj[vi].add(vj)
                adj[vj].add(vi)
    deg_hist = collections.Counter(len(adj[v]) for v in nodes)
    comp_sizes = []
    seen = set()
    for v in nodes:
        if v in seen:
            continue
        stack = [v]
        seen.add(v)
        size = 0
        while stack:
            x = stack.pop()
            size += 1
            for y in adj[x]:
                if y not in seen:
                    seen.add(y)
                    stack.append(y)
        comp_sizes.append(size)
    comp_sizes.sort(reverse=True)
    regular_degree = next(iter(deg_hist)) if len(deg_hist) == 1 else None
    return {
        "threshold": threshold,
        "num_edges": sum(len(a) for a in adj.values()) // 2,
        "degree_histogram": {str(k): int(v) for k, v in sorted(deg_hist.items())},
        "regular": len(deg_hist) == 1,
        "regular_degree": regular_degree,
        "num_components": len(comp_sizes),
        "component_size_multiset": comp_sizes,
        "closed_neighborhood_size_if_regular": (regular_degree + 1) if regular_degree is not None else None,
        "single_cycle": bool(regular_degree == 2 and len(comp_sizes) == 1 and len(nodes) > 2),
    }

def overlap_and_dispatch(N, edges, rank_info, in_adj):
    """Threshold-free overlap profile and name-free structural dispatch.

    Uses only anonymous graph structure: rank levels, predecessor sets and the
    observed pairwise overlap multiplicity histogram.  No generator/rule name,
    supplied coordinate, or pre-set threshold enters this function; thresholds
    are derived from observed multiplicities by the structural rules recorded
    in the returned rationale.
    """
    rank = rank_info["rank"]
    levels = rank_info["levels"]
    nonminimal = [r for r in sorted(levels) if r >= 1 and levels[r] > 0]
    sample_rank = nonminimal[0] if nonminimal else (sorted(levels)[0] if levels else 0)
    nodes = [v for v in range(N) if rank[v] == sample_rank]
    sets_by_node = {v: set(in_adj[v]) for v in nodes}
    hist, total_pairs = _overlap_histogram(nodes, sets_by_node)
    thresholds = sorted(hist, reverse=True)
    threshold_profiles = {}
    for t in thresholds:
        threshold_profiles[str(t)] = _threshold_graph_summary(nodes, sets_by_node, t)

    bulk_deg_counter = collections.Counter(len(in_adj[v]) for v in range(N) if rank[v] >= 1)
    bulk_in_degree = bulk_deg_counter.most_common(1)[0][0] if bulk_deg_counter else None

    rationale = []
    ring_thresholds = [t for t in thresholds if threshold_profiles[str(t)]["single_cycle"]]
    detector = None
    derived_threshold = None
    ring_cycle = False
    if ring_thresholds:
        detector = "ring_cycle"
        derived_threshold = ring_thresholds[0]  # thresholds are descending: largest valid
        ring_cycle = True
        rationale.append(
            "ring detector: overlap graph at derived threshold %s is a single connected "
            "2-regular cycle on %d nodes; dispatch ordered-cycle-window determinism with "
            "window size = bulk in-degree %s" % (derived_threshold, len(nodes), bulk_in_degree))
    else:
        rationale.append(
            "ring detector: no observed positive overlap threshold yields a single connected "
            "2-regular cycle")

    block_center_check = None
    if detector is None:
        rank2_nodes = [v for v in range(N) if rank[v] == 2]
        in_sets = [set(a) for a in in_adj]
        unique_center = 0
        gaps = []
        for v in rank2_nodes:
            B = list(in_adj[v])
            if len(B) < 2:
                continue
            scores = {u: sum(len(in_sets[u] & in_sets[w]) for w in B if w != u) for u in B}
            vals = sorted(scores.values(), reverse=True)
            if vals[0] > vals[1]:
                unique_center += 1
                gaps.append(vals[0] - vals[1])
        block_center_check = {
            "rank_tested": 2,
            "nodes_checked": len(rank2_nodes),
            "nodes_with_unique_predecessor_overlap_center": unique_center,
            "nodes_without_unique_center": len(rank2_nodes) - unique_center,
            "all_nodes_have_unique_center": bool(rank2_nodes) and unique_center == len(rank2_nodes),
            "min_center_score_gap": min(gaps) if gaps else None,
            "center_score_definition": "for each rank-2 node, sum over in-neighbourhood peers of |pred(u) intersect pred(peer)|; require a unique maximizer",
        }
        candidates = []
        if bulk_in_degree and bulk_in_degree > 2 and block_center_check["all_nodes_have_unique_center"]:
            for t in thresholds:
                prof = threshold_profiles[str(t)]
                if prof["regular"] and prof["regular_degree"] == bulk_in_degree - 1:
                    candidates.append(t)
        if candidates:
            detector = "block_2d"
            derived_threshold = candidates[0]
            rationale.append(
                "block detector: no ring cycle; overlap graph at derived threshold %s is regular "
                "of degree %d = bulk in-degree %d - 1 (closed neighbourhood size equals block size), "
                "and every rank-2 in-neighbourhood has a unique predecessor-overlap center"
                % (derived_threshold, bulk_in_degree - 1, bulk_in_degree))
        else:
            rationale.append(
                "block detector: no observed threshold simultaneously gives a regular overlap graph "
                "with closed neighbourhood size = bulk in-degree %s and a unique predecessor-overlap "
                "center in every rank-2 in-neighbourhood" % bulk_in_degree)
    if detector is None:
        detector = "generic_local"
        derived_threshold = thresholds[0] if thresholds else 0
        rationale.append(
            "generic fallback: no structural ring/block dispatch; profile threshold is the largest "
            "observed positive overlap %s, reported for inspection and not used to select a "
            "specialised determinism routine" % derived_threshold)

    dispatch_name = {
        "ring_cycle": "ring_ordered_window_determinism",
        "block_2d": "block_center_determinism",
        "generic_local": "generic_tuple_determinism",
    }[detector]
    chosen = threshold_profiles.get(str(derived_threshold), {
        "degree_histogram": {}, "regular": False, "regular_degree": None,
        "num_components": 0, "component_size_multiset": [],
        "closed_neighborhood_size_if_regular": None, "single_cycle": False, "num_edges": 0,
    })
    return {
        "sample_rank": sample_rank,
        "sample_rank_rule": "first non-minimal rank with nonempty level (for these uniform graded fabrics every interior rank has the same overlap profile)",
        "nodes": len(nodes),
        "pair_count": total_pairs,
        "shared_predecessor_overlap_histogram": {str(k): int(v) for k, v in sorted(hist.items())},
        "zero_overlap_pairs": total_pairs - sum(hist.values()),
        "candidate_thresholds_descending": thresholds,
        "threshold_graph_profiles": threshold_profiles,
        "threshold": derived_threshold,
        "derived_threshold": derived_threshold,
        "derived_threshold_rule": "chosen from observed overlap multiplicities by the structural detector; no supplied threshold",
        "overlap_graph_degree_histogram": chosen["degree_histogram"],
        "reconstructed_cycle": ring_cycle,
        "bulk_in_degree": bulk_in_degree,
        "detector": detector,
        "dispatch": dispatch_name,
        "block_center_check": block_center_check,
        "ring_cycle_thresholds": ring_thresholds,
        "rationale": rationale,
    }

def dimension_estimate(reach, rank_info, max_h=8):
    """Shell growth estimator. S(h) = avg #events at exact rank difference h reachable from
    minimal-rank events. For a d-spatial-dimensional local cone bracketed by linear light
    rays, S(h) ~ h^d. We solve local exponents d_h = log(S(h+1)/S(h)) / log((2h+3)/(2h+1)),
    which is exact for 1D (2h+1) and 2D ((2h+1)^2) lattice cones and cancels offsets.

    H is a fixed structural budget capped before a shell fills the entire rank level, so a
    finite-size saturation tail does not masquerade as local cone growth. No name enters.
    """
    rank = rank_info["rank"]
    N = len(rank)
    sources = [v for v in range(N) if rank[v] == 0]
    if not sources:
        return None
    H_requested = min(max_h, rank_info["height"])
    if H_requested < 3:
        return {"H": H_requested, "H_requested": H_requested, "dimension": None}
    maxr = max(rank)
    eq_mask = [0] * (maxr + 1)
    for v in range(N):
        eq_mask[rank[v]] |= (1 << v)
    raw_shells = [0.0] * (H_requested + 1)
    for h in range(1, H_requested + 1):
        tot = 0
        for u in sources:
            tot += (reach[u] & eq_mask[h]).bit_count()
        raw_shells[h] = tot / len(sources)
    level_width = max(rank_info["levels"].values()) if rank_info["levels"] else 0
    H = H_requested
    saturation_cap_applied = False
    while H > 3 and level_width and raw_shells[H] >= level_width:
        H -= 1
        saturation_cap_applied = True
    shells = raw_shells[:H + 1]
    dvals = []
    for h in range(1, H):
        if shells[h] > 0 and shells[h + 1] > 0:
            num = math.log(shells[h + 1] / shells[h])
            den = math.log((2 * h + 3) / (2 * h + 1))
            dvals.append(num / den)
    # use h>=2 to avoid first-step transient, report mean and last
    use = dvals[1:] if len(dvals) > 1 else dvals
    return {"H": H, "H_requested": H_requested, "level_width": level_width,
            "saturation_cap_applied": saturation_cap_applied,
            "shell_counts": [round(x, 3) for x in shells[1:]],
            "local_exponents_h_to_h1": [round(x, 4) for x in dvals],
            "dimension_estimate": round(statistics.mean(use), 4) if use else None,
            "dimension_estimate_last": round(use[-1], 4) if use else None,
            "sources": len(sources),
            "definition": "mean local shell-growth exponent using linear-cone bracket 2h+1; fixed H budget reduced before shell reaches level width"}

def degree_histogram(N, edges):
    out_adj, in_adj = adjacency(N, edges)
    return {"in_degree_hist": dict(sorted(collections.Counter(len(a) for a in in_adj).items())),
            "out_degree_hist": dict(sorted(collections.Counter(len(a) for a in out_adj).items()))}

# ---------- syntactic vs effective dependence ----------

def eca_truth_table(rule):
    return {(l, c, r): eca(rule, l, c, r) for l in (0, 1) for c in (0, 1) for r in (0, 1)}

def support_1d(rule):
    table = eca_truth_table(rule)
    slots = []
    for slot in range(3):
        eff = False
        for ctx in table:
            alt = list(ctx)
            alt[slot] ^= 1
            if table[tuple(alt)] != table[ctx]:
                eff = True
                break
        slots.append(eff)
    return slots  # [left, center, right]

def support_life():
    # returns support for 9 slots ordered (dy,dx) in -1..1; center index 4
    slots = []
    coords = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    for slot, (dy, dx) in enumerate(coords):
        eff = False
        for mask in range(512):
            bits = [(mask >> i) & 1 for i in range(9)]
            nb = sum(bits[i] for i in range(9) if i != 4)
            out1 = life(nb, bits[4])
            alt = bits[:]
            alt[slot] ^= 1
            nb2 = sum(alt[i] for i in range(9) if i != 4)
            out2 = life(nb2, alt[4])
            if out1 != out2:
                eff = True
                break
        slots.append(eff)
    return {"order": "(dy,dx) row-major, center index 4", "support": slots,
            "num_supporting_slots": sum(slots)}

def realized_direct_1d(rule, n, T, layers):
    # direct one-step do(flip input slot) on every realized event t>=1
    counts = [0, 0, 0]
    total = 0
    for t in range(1, T + 1):
        prev = layers[t - 1]
        for x in range(n):
            ctx = (prev[(x - 1) % n], prev[x], prev[(x + 1) % n])
            base = eca(rule, *ctx)
            total += 1
            for slot in range(3):
                alt = list(ctx)
                alt[slot] ^= 1
                if eca(rule, *alt) != base:
                    counts[slot] += 1
    return {"events_evaluated": total, "effective_counts": counts,
            "effective_fractions": [round(c / total, 6) for c in counts]}

def realized_direct_life(nx, ny, T, layers):
    counts = [0] * 9
    total = 0
    coords = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    for t in range(1, T + 1):
        prev = layers[t - 1]
        for y in range(ny):
            for x in range(nx):
                bits = [prev[(y + dy) % ny][(x + dx) % nx] for dy, dx in coords]
                nb = sum(bits[i] for i in range(9) if i != 4)
                base = life(nb, bits[4])
                total += 1
                for slot in range(9):
                    alt = bits[:]
                    alt[slot] ^= 1
                    nb2 = sum(alt[i] for i in range(9) if i != 4)
                    if life(nb2, alt[4]) != base:
                        counts[slot] += 1
    return {"events_evaluated": total, "effective_counts": counts,
            "effective_fractions": [round(c / total, 6) for c in counts],
            "center_effective_fraction": round(counts[4] / total, 6)}

def realized_direct_block(n, T, layers, pairings):
    # template inputs are the two pair cells; syntactic dependency of each output
    counts = collections.defaultdict(int)
    total = collections.defaultdict(int)
    for t in range(T):
        prev = layers[t]
        for a, b in pairings[t]:
            # output at a = a; output at b = a xor b
            for out_slot, out_val_fn in (("first", lambda u, v: u), ("second", lambda u, v: u ^ v)):
                base = out_val_fn(prev[a], prev[b])
                total[out_slot] += 1
                for slot, (u, v) in (("pair_first", (prev[a] ^ 1, prev[b])),
                                     ("pair_second", (prev[a], prev[b] ^ 1))):
                    if out_val_fn(u, v) != base:
                        counts[(out_slot, slot)] += 1
    res = {}
    for k in sorted(total):
        res[k] = {"events": total[k],
                  "pair_first_support": counts[(k, "pair_first")] / total[k],
                  "pair_second_support": counts[(k, "pair_second")] / total[k]}
    return res

def effective_sets_1d(rule, n, T, layers):
    eff = {}
    for t0 in range(T):
        prev0 = layers[t0]
        for x0 in range(n):
            u = t0 * n + x0
            # evolve modified copy from t0 onward
            mod_prev = prev0[:]
            mod_prev[x0] ^= 1
            changed = set()
            for t in range(t0 + 1, T + 1):
                mod_cur = [eca(rule, mod_prev[(x - 1) % n], mod_prev[x], mod_prev[(x + 1) % n])
                           for x in range(n)]
                base = layers[t]
                base_prev = layers[t - 1]
                # at t=t0+1 baseline input is original prev0; for later baseline prev
                for x in range(n):
                    if mod_cur[x] != base[x]:
                        changed.add(t * n + x)
                mod_prev = mod_cur
            eff[u] = changed
    return eff

def effective_sets_block(n, T, layers, pairings):
    eff = {}
    for t0 in range(T):
        base_prev0 = layers[t0]
        for x0 in range(n):
            u = t0 * n + x0
            mod_prev = base_prev0[:]
            mod_prev[x0] ^= 1
            changed = set()
            for t in range(t0 + 1, T + 1):
                a_off = t - 1
                pairs = pairings[a_off]
                cur = mod_prev[:]
                for a, b in pairs:
                    cur[a] = mod_prev[a]
                    cur[b] = mod_prev[a] ^ mod_prev[b]
                for x in range(n):
                    if cur[x] != layers[t][x]:
                        changed.add(t * n + x)
                mod_prev = cur
            eff[u] = changed
    return eff

def effective_sets_life(nx, ny, T, layers, sample_stride=4, t_cut=5):
    N = nx * ny
    eff = {}
    sources = []
    for t0 in range(0, min(t_cut, T)):
        for idx in range(0, N, sample_stride):
            y0, x0 = divmod(idx, nx)
            sources.append((t0, y0, x0))
    coords = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    for t0, y0, x0 in sources:
        mod_prev = [row[:] for row in layers[t0]]
        mod_prev[y0][x0] ^= 1
        changed = set()
        for t in range(t0 + 1, T + 1):
            cur = [[0] * nx for _ in range(ny)]
            for y in range(ny):
                for x in range(nx):
                    nb = 0
                    for dy, dx in coords:
                        if dy == 0 and dx == 0:
                            continue
                        nb += mod_prev[(y + dy) % ny][(x + dx) % nx]
                    cur[y][x] = life(nb, mod_prev[y][x])
            for y in range(ny):
                for x in range(nx):
                    if cur[y][x] != layers[t][y][x]:
                        changed.add(t * N + y * nx + x)
            mod_prev = cur
        eff[t0 * N + y0 * nx + x0] = changed
    return eff, sources

def relation_stats(eff, N, template_reach, syn_reach=None, sample_note=None):
    total_eff = sum(len(s) for s in eff.values())
    in_template = 0
    in_syn = 0
    for u, s in eff.items():
        for v in s:
            if (template_reach[u] >> v) & 1:
                in_template += 1
            if syn_reach is not None and ((syn_reach[u] >> v) & 1):
                in_syn += 1
    # transitivity violations among computed sources
    triples = 0
    viol = 0
    for u, s in eff.items():
        for v in s:
            if v in eff:
                sv = eff[v]
                triples += len(sv)
                viol += len(sv - s)
    template_pairs = comparability_count(template_reach)
    sampled_template_pairs = sum((template_reach[u].bit_count() for u in eff), 0)
    syn_pairs = comparability_count(syn_reach) if syn_reach is not None else None
    sampled_syn_pairs = sum((syn_reach[u].bit_count() for u in eff), 0) if syn_reach is not None else None
    out = {
        "sources_perturbed": len(eff),
        "effective_pairs": total_eff,
        "template_reachable_pairs_all_sources": template_pairs,
        "template_reachable_pairs_from_perturbed_sources": sampled_template_pairs,
        "effective_fraction_of_template_pairs_from_perturbed_sources": round(total_eff / sampled_template_pairs, 8) if sampled_template_pairs else None,
        "effective_pairs_inside_template_reach_fraction": round(in_template / total_eff, 8) if total_eff else None,
    }
    if syn_pairs is not None:
        out.update({
            "syntactic_reachable_pairs_all_sources": syn_pairs,
            "syntactic_reachable_pairs_from_perturbed_sources": sampled_syn_pairs,
            "effective_fraction_of_syntactic_pairs_from_perturbed_sources": round(total_eff / sampled_syn_pairs, 8) if sampled_syn_pairs else None,
            "effective_pairs_inside_syntactic_reach_fraction": round(in_syn / total_eff, 8) if total_eff else None,
        })
    out["transitivity_check"] = {
        "ordered_triples_checked": triples,
        "transitivity_violations": viol,
        "violation_fraction": round(viol / triples, 6) if triples else None,
    }
    if sample_note:
        out["sampling_note"] = sample_note
    return out

def syntactic_reach_1d(rule, n, T):
    support = support_1d(rule)
    N = n * (T + 1)
    edges = []
    for t in range(T):
        for x in range(n):
            v = (t + 1) * n + x
            for dx, ok in zip((-1, 0, 1), support):
                if ok:
                    edges.append((t * n + (x + dx) % n, v))
    out_adj, in_adj = adjacency(N, edges)
    ri = rank_and_graded(N, in_adj, out_adj)
    return edges, transitive_reach(N, out_adj, ri["topo"]), support

def syntactic_reach_life(nx, ny, T):
    N = nx * ny * (T + 1)
    edges = []
    # Life all positions support; template = syntactic support (all 9)
    for t in range(T):
        for y in range(ny):
            for x in range(nx):
                v = (t + 1) * N // (T + 1) + y * nx + x
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        u = t * N // (T + 1) + ((y + dy) % ny) * nx + ((x + dx) % nx)
                        edges.append((u, v))
    out_adj, in_adj = adjacency(N, edges)
    ri = rank_and_graded(N, in_adj, out_adj)
    return edges, transitive_reach(N, out_adj, ri["topo"])


def cycle_orders_by_rank(N, edges, rank_info, min_overlap=2):
    out_adj, in_adj = adjacency(N, edges)
    rank = rank_info["rank"]
    by_rank = collections.defaultdict(list)
    for v in range(N):
        by_rank[rank[v]].append(v)
    orders = {}
    for r in range(1, rank_info["height"] + 1):
        nodes = by_rank[r]
        sets = {v: set(in_adj[v]) for v in nodes}
        adj = {v: set() for v in nodes}
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                if len(sets[nodes[i]] & sets[nodes[j]]) >= min_overlap:
                    adj[nodes[i]].add(nodes[j])
                    adj[nodes[j]].add(nodes[i])
        if nodes and all(len(adj[v]) == 2 for v in nodes) and len(nodes) > 2:
            start = nodes[0]
            order = [start]
            prev = None
            cur = start
            while True:
                nxts = [w for w in adj[cur] if w != prev]
                if not nxts:
                    break
                nxt = nxts[0]
                if nxt == start or nxt in order:
                    break
                order.append(nxt)
                prev, cur = cur, nxt
            if len(order) == len(nodes):
                orders[r] = order
    return orders

def _cycle_index(orders, r):
    idx = {}
    for pos, v in enumerate(orders[r]):
        idx[v] = pos
    return idx

def _ordered_window_key(neighbors, order, states, window_size):
    n = len(order)
    pos = {v: i for i, v in enumerate(order)}
    inds = sorted(pos[u] for u in neighbors)
    if len(inds) != window_size or window_size < 1 or window_size % 2 == 0:
        return None
    pos_set = set(inds)
    # find the start of the contiguous arc on the cycle
    start = None
    for s in inds:
        if (s - 1) % n not in pos_set:
            start = s
            break
    if start is None:
        return None
    ordered = [(start + j) % n for j in range(window_size)]
    if not all(p in pos_set for p in ordered):
        return None
    # Orientation is fixed by increasing cycle position at this rank; the reconstructed
    # order of each rank is used consistently for all targets at the adjacent rank.
    return tuple(states[order[p]] for p in ordered)

def determinism_ring_structured(N, edges, states, rank_info, min_overlap, window_size=3):
    out_adj, in_adj = adjacency(N, edges)
    rank = rank_info["rank"]
    orders = cycle_orders_by_rank(N, edges, rank_info, min_overlap=min_overlap)
    method = ("cycle-reconstructed ordered in/out-neighbour triples" if window_size == 3 else
              "cycle-reconstructed ordered in/out-neighbour windows (size %d)" % window_size)
    def ambiguity(direction):
        groups = collections.defaultdict(set)
        occurs = collections.Counter()
        skipped = 0
        for v in range(N):
            r = rank[v]
            if direction == "forward":
                if not in_adj[v]:
                    continue
                nr = r - 1
                neigh = in_adj[v]
            else:
                if not out_adj[v]:
                    continue
                nr = r + 1
                neigh = out_adj[v]
            if nr not in orders:
                skipped += 1
                continue
            key = _ordered_window_key(neigh, orders[nr], states, window_size)
            if key is None:
                skipped += 1
                continue
            # group within rank: cycle orientation is arbitrary up to reversal per rank
            key = (r, key)
            occurs[key] += 1
            groups[key].add(states[v])
        repeated = [k for k, c in occurs.items() if c >= 2]
        amb = [k for k in repeated if len(groups[k]) > 1]
        return {"contexts_observed": len(groups), "repeated_contexts": len(repeated),
                "ambiguous_repeated_contexts": len(amb),
                "ambiguity_rate_repeated": round(len(amb) / len(repeated), 6) if repeated else None,
                "ambiguous_all_contexts": sum(1 for k, s in groups.items() if len(s) > 1),
                "functional_on_observed_support": all(len(s) == 1 for s in groups.values()),
                "skipped_events": skipped,
                "method": method}
    return {"forward": ambiguity("forward"), "reverse": ambiguity("reverse")}

def determinism_block_structured(N, edges, states, rank_info, block_size):
    out_adj, in_adj = adjacency(N, edges)
    rank = rank_info["rank"]
    in_sets = [set(a) for a in in_adj]

    def block_center_score(elements):
        # For a set of same-rank cells forming a local block, identify its spatial center
        # via pairwise overlap of their predecessor blocks.
        scores = {}
        for x in elements:
            sx = in_sets[x]
            scores[x] = sum(len(sx & in_sets[y]) for y in elements if y != x)
        return scores

    def ambiguity(direction):
        groups = collections.defaultdict(set)
        occurs = collections.Counter()
        skipped = 0
        for v in range(N):
            r = rank[v]
            if direction == "forward":
                if r < 2 or len(in_adj[v]) != block_size:
                    skipped += 1
                    continue
                B = list(in_adj[v])
                sc = block_center_score(B)
                center = max(B, key=lambda u: sc[u])
                key = (states[center], sum(states[u] for u in B if u != center))
                key = (r, key)
            else:
                if r < 1 or len(out_adj[v]) != block_size:
                    skipped += 1
                    continue
                W = list(out_adj[v])
                # find which successor w has v as the spatial center of its predecessor block B_w
                w_center = None
                for w in W:
                    Bw = list(in_adj[w])
                    sc = block_center_score(Bw)
                    if max(sc, key=lambda x: sc[x]) == v:
                        w_center = w
                        break
                if w_center is None:
                    skipped += 1
                    continue
                key = (states[w_center], sum(states[w] for w in W if w != w_center))
                key = (r, key)
            occurs[key] += 1
            groups[key].add(states[v])
        repeated = [k for k, c in occurs.items() if c >= 2]
        amb = [k for k in repeated if len(groups[k]) > 1]
        return {"contexts_observed": len(groups), "repeated_contexts": len(repeated),
                "ambiguous_repeated_contexts": len(amb),
                "ambiguity_rate_repeated": round(len(amb) / len(repeated), 6) if repeated else None,
                "ambiguous_all_contexts": sum(1 for k, s in groups.items() if len(s) > 1),
                "functional_on_observed_support": all(len(s) == 1 for s in groups.values()),
                "skipped_events": skipped,
                "method": "structurally identified block center (predecessor-block overlap) plus neighbour count; contexts grouped per rank"}
    return {"forward": ambiguity("forward"), "reverse": ambiguity("reverse")}

def analyze_fabric(fab):
    """Name-free analysis of one anonymous fabric.

    Reads only event ids, state bits and directed template edges.  No filename,
    generator/rule label, supplied coordinate, threshold or max_h selected by
    label enters: the structural detector chooses the dispatch and parameters.
    """
    N = len(fab["events"])
    states = [e["state"] for e in fab["events"]]
    edges = [tuple(e) for e in fab["edges"]]
    out_adj, in_adj = adjacency(N, edges)
    ri = rank_and_graded(N, in_adj, out_adj)
    reach = transitive_reach(N, out_adj, ri["topo"])
    deg = degree_histogram(N, edges)
    wl_causal = wl_signature(N, edges, states=None)
    wl_state = wl_signature(N, edges, states=states, state_gauge_complement=True)
    dispatch = overlap_and_dispatch(N, edges, ri, in_adj)
    if dispatch["detector"] == "ring_cycle":
        det = determinism_ring_structured(N, edges, states, ri,
                                          min_overlap=dispatch["derived_threshold"],
                                          window_size=dispatch["bulk_in_degree"])
    elif dispatch["detector"] == "block_2d":
        det = determinism_block_structured(N, edges, states, ri,
                                           block_size=dispatch["bulk_in_degree"])
    else:
        det = determinism_forward_reverse(N, edges, states)
    dim = dimension_estimate(reach, ri, max_h=8)
    lvl_widths = sorted(ri["levels"].values())
    fabric_entry = {
        "n_events": N,
        "n_causal_template_edges": len(edges),
        "in_degree_hist": deg["in_degree_hist"],
        "out_degree_hist": deg["out_degree_hist"],
        "rank": {"graded": ri["graded"], "height": ri["height"],
                 "num_rank_levels": len(ri["levels"]),
                 "level_width_multiset": lvl_widths,
                 "level_widths_min_max": [min(lvl_widths), max(lvl_widths)]},
        "comparability_pairs_template_reach": comparability_count(reach),
        "wl_causal_only": wl_causal,
        "wl_state_colored_mod_complement": wl_state,
        "common_predecessor_overlap": dispatch,
        "determinism": det,
        "dimension_estimate_from_anonymous_fabric": dim,
        "reconstructed_cycle_order_available": dispatch["reconstructed_cycle"],
    }
    reconstruction_entry = {
        "recovered_rank_levels": len(ri["levels"]),
        "recovered_height": ri["height"],
        "recovered_graded": ri["graded"],
        "recovered_in_degree_hist": deg["in_degree_hist"],
        "recovered_dimension_estimate": dim,
        "recovered_temporal_direction_from_local_determinism":
            "forward functional / reverse non-functional" if (det["forward"]["functional_on_observed_support"] and not det["reverse"]["functional_on_observed_support"]) else
            ("both directions functional (no local determinism arrow)" if (det["forward"]["functional_on_observed_support"] and det["reverse"]["functional_on_observed_support"]) else
             ("neither direction functional on observed support" if not det["forward"]["functional_on_observed_support"] else "ambiguous")),
        "overlap_cycle_reconstruction": dispatch["reconstructed_cycle"],
        "structural_detector": dispatch["detector"],
        "structural_dispatch": dispatch["dispatch"],
        "structural_rationale": dispatch["rationale"],
    }
    return {"fabric_entry": fabric_entry, "reconstruction_entry": reconstruction_entry,
            "rank_info": ri, "reach": reach, "states": states, "edges": edges,
            "out_adj": out_adj, "in_adj": in_adj, "dispatch": dispatch,
            "determinism": det, "dimension": dim, "degree": deg}

# ---------- explicit isomorphism / counterexample checks ----------

def mapping_isomorphism(gt1, gt2, mapping, complement=False):
    # mapping: dict old_id_1 -> old_id_2
    st1 = {e["id"]: e["state"] for e in gt1["events"]}
    st2 = {e["id"]: e["state"] for e in gt2["events"]}
    states_ok = all(st2[mapping[i]] == (1 - st1[i] if complement else st1[i]) for i in st1)
    e2 = set(gt2["edges_template"])
    edges_ok = all((mapping[u], mapping[v]) in e2 for u, v in gt1["edges_template"])
    return {"states_ok": states_ok, "edges_ok": edges_ok, "n_mapped": len(mapping)}

def transitivity_structure_check(N, edges):
    # check template edge set invariant under (t,x)->(T-t,x) for 1D cylinder fabrics
    return None  # handled in main with known mapping

# ---------- main ----------

def main():
    out = {"experiment": "L1_ca_spacetime", "generated_utc": None,
           "runtime_seconds": None, "parameters": {}, "fabrics": {},
           "order_invariants": {}, "effective_dependence": {},
           "reconstruction": {}, "non_identifiability": {},
           "checks": {}, "definitions": {}}

    # ---- build ground truths ----
    n1, T1 = 61, 40
    init90 = _init_bits(n1, seed=901, p=0.5)
    init110 = _init_bits(n1, seed=110, p=0.5)
    gt90 = build_1d("rule90", 90, n1, T1, init90)
    gt110 = build_1d("rule110", 110, n1, T1, init110)

    nx, ny, TL = 16, 16, 12
    rngL = random.Random(2027)
    initL = [[1 if rngL.random() < 0.35 else 0 for _ in range(nx)] for _ in range(ny)]
    if not any(any(r) for r in initL):
        initL[0][0] = 1
    gtLife = build_life(nx, ny, TL, initL)

    nB, TB = 40, 24
    initB = _init_bits(nB, seed=404, p=0.5)
    gtBlock = build_block_cnot(nB, TB, initB)

    # extra causal-only template with local in-degree 9 but 1 spatial dimension
    gtR4 = build_1d_template("radius4_1d_template", 4, 81, 10)

    gts = {"rule90": gt90, "rule110": gt110, "life": gtLife,
           "block_cnot": gtBlock, "radius4_1d_template": gtR4}

    out["parameters"] = {
        "rule90": {"n": n1, "T": T1, "init_seed": 901, "initial_density": round(sum(init90) / n1, 4)},
        "rule110": {"n": n1, "T": T1, "init_seed": 110, "initial_density": round(sum(init110) / n1, 4)},
        "life": {"nx": nx, "ny": ny, "T": TL, "init_seed": 2027, "initial_density": round(sum(sum(r) for r in initL) / (nx * ny), 4)},
        "block_cnot": {"n": nB, "T": TB, "init_seed": 404, "initial_density": round(sum(initB) / nB, 4)},
        "radius4_1d_template": {"n": 81, "T": 10, "radius": 4},
    }

    # ---- anonymize and save fabrics ----
    fabrics_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fabrics")
    os.makedirs(fabrics_dir, exist_ok=True)
    anon_checks = {}
    anon_objs = {}
    perms = {}
    for idx, (name, gt) in enumerate(gts.items()):
        fab, perm = anonymize(gt, seed=7000 + idx)
        anon_checks[name] = check_anonymous(fab)
        anon_objs[name] = fab
        perms[name] = perm
        with open(os.path.join(fabrics_dir, name + ".json"), "w") as f:
            json.dump(fab, f, separators=(",", ":"))
    out["checks"]["anonymization"] = anon_checks

    # ---- per-fabric anonymous invariants + determinism + reconstruction ----
    # Name-free: analyze_fabric(obj) sees only event ids/states/edges; the structural
    # detector chooses determinism routine, overlap threshold, sample rank and H budget.
    analyses = {}
    for name, gt in gts.items():
        analyses[name] = analyze_fabric(anon_objs[name])
        out["fabrics"][name] = analyses[name]["fabric_entry"]
        out["reconstruction"][name] = analyses[name]["reconstruction_entry"]

    # ---- labelled vs anonymous causal-order invariants ----
    for name, gt in gts.items():
        fab = anon_objs[name]
        N = len(fab["events"])
        states = [e["state"] for e in fab["events"]]
        edges = [tuple(e) for e in fab["edges"]]
        out_adj, in_adj = adjacency(N, edges)
        ri = rank_and_graded(N, in_adj, out_adj)
        reach = transitive_reach(N, out_adj, ri["topo"])
        # labelled (ground-truth coordinate) invariants
        coord_info = {}
        if "nx" in gt:
            coord_info = {"spatial_shape": [gt["nx"], gt["ny"]], "space_dimension": 2,
                          "T": gt["T"], "events_per_rank": gt["nx"] * gt["ny"]}
        else:
            coord_info = {"spatial_shape": [gt["n"]], "space_dimension": 1,
                          "T": gt["T"], "events_per_rank": gt["n"]}
        labelled = {
            "supplied_spatial_shape": coord_info["spatial_shape"],
            "supplied_space_dimension": coord_info["space_dimension"],
            "supplied_time_extent_T": coord_info["T"],
            "supplied_events_per_time_slice": coord_info["events_per_rank"],
            "supplied_rule_identity": gt["rule"],
            "template_edges_per_event_bulk": (len(edges) // (coord_info["events_per_rank"] * (coord_info["T"] if gt["T"] else 1))) if gt["T"] else 0,
            "template_comparability_pairs": comparability_count(reach),
        }
        # anonymous invariants from fabric only
        anonymous = {
            "n_events": N,
            "rank_levels": len(ri["levels"]),
            "height": ri["height"],
            "graded": ri["graded"],
            "level_width_multiset": sorted(ri["levels"].values()),
            "comparability_pairs": comparability_count(reach),
            "in_degree_hist": out["fabrics"][name]["in_degree_hist"],
            "out_degree_hist": out["fabrics"][name]["out_degree_hist"],
            "wl_causal_only_hash": out["fabrics"][name]["wl_causal_only"]["sig_hash"],
            "wl_state_colored_mod_complement_hash": out["fabrics"][name]["wl_state_colored_mod_complement"]["sig_hash"],
            "dimension_estimate": out["fabrics"][name]["dimension_estimate_from_anonymous_fabric"].get("dimension_estimate"),
        }
        out["order_invariants"][name] = {"coordinate_labelled": labelled, "anonymous": anonymous}

    # ---- syntactic vs effective dependence ----
    # Rule 90
    sup90 = support_1d(90)
    syn_edges90, syn_reach90, _ = syntactic_reach_1d(90, n1, T1)
    eff90 = effective_sets_1d(90, n1, T1, gt90["states_layers"])
    # exact Lucas-theorem check for Rule 90
    N90 = len(gt90["events"])
    expected_pairs = 0
    observed_pairs = 0
    mismatch = 0
    for u, s in eff90.items():
        t0, x0 = divmod(u, n1)
        for t in range(t0 + 1, T1 + 1):
            for x in range(n1):
                v = t * n1 + x
                dt = t - t0
                dx = (x - x0) % n1
                # sum contributions of all periodic images of the target (exact on torus)
                pred = 0
                for kk in range(-3, 4):
                    d = dx + kk * n1
                    if abs(d) <= dt and (dt + d) % 2 == 0:
                        step = (dt + d) // 2
                        pred ^= (math.comb(dt, step) & 1)
                obs = (v in s)
                observed_pairs += obs
                expected_pairs += pred
                if obs != pred:
                    mismatch += 1
    out["effective_dependence"]["rule90"] = {
        "syntactic_support_slots_left_center_right": sup90,
        "syntactic_cover_edges": len(syn_edges90),
        "syntactic_cover_edges_per_step": len(syn_edges90) // T1,
        "realized_direct_single_step": realized_direct_1d(90, n1, T1, gt90["states_layers"]),
        "multi_step_perturbation": relation_stats(eff90, N90, reach_gt(gt90), syn_reach90),
        "lucas_binomial_mod2_check": {
            "observed_effective_pairs": observed_pairs,
            "predicted_by_lucas_binomial_parity": expected_pairs,
            "mismatches_over_all_event_pairs": mismatch,
            "note": "single-event flip propagation in linear Rule 90 over GF(2) equals the mod-2 sum of binomial(dt,k) over all periodic images with |dx + k*n| <= dt; exact agreement over all ordered event pairs with dt>=1 on the n=61 torus",
        },
        "center_template_edge_effective_directly": False,
        "center_edge_effective_fraction": 0.0,
    }
    # Rule 110
    sup110 = support_1d(110)
    syn_edges110, syn_reach110, _ = syntactic_reach_1d(110, n1, T1)
    eff110 = effective_sets_1d(110, n1, T1, gt110["states_layers"])
    reach110 = reach_gt(gt110)
    out["effective_dependence"]["rule110"] = {
        "syntactic_support_slots_left_center_right": sup110,
        "syntactic_cover_edges": len(syn_edges110),
        "syntactic_cover_edges_per_step": len(syn_edges110) // T1,
        "realized_direct_single_step": realized_direct_1d(110, n1, T1, gt110["states_layers"]),
        "multi_step_perturbation": relation_stats(eff110, n1 * (T1 + 1), reach110, syn_reach110),
    }
    # Life
    effLife, life_sources = effective_sets_life(nx, ny, TL, gtLife["states_layers"], sample_stride=8, t_cut=4)
    reachLife = reach_gt(gtLife)
    synEdgesLife, synReachLife = syntactic_reach_life(nx, ny, TL)
    out["effective_dependence"]["life"] = {
        "syntactic_support": support_life(),
        "realized_direct_single_step": realized_direct_life(nx, ny, TL, gtLife["states_layers"]),
        "multi_step_perturbation": relation_stats(effLife, nx * ny * (TL + 1), reachLife, synReachLife,
            sample_note=f"sources sampled at t<4, every 8th cell ({len(effLife)} sources); transitivity only among sampled sources"),
    }
    # Block CNOT
    effBlock = effective_sets_block(nB, TB, gtBlock["states_layers"], gtBlock["pairings"])
    reachBlock = reach_gt(gtBlock)
    out["effective_dependence"]["block_cnot"] = {
        "syntactic_support_template_pairs": realized_direct_block(nB, TB, gtBlock["states_layers"], gtBlock["pairings"]),
        "multi_step_perturbation": relation_stats(effBlock, nB * (TB + 1), reachBlock, None),
        "reversibility_check": {},
    }

    # ---- explicit non-identifiability counterexamples ----
    ni = {}

    # 1. causal-only graph cannot identify rule: same template graph for rule90 and rule110
    fab90, fab110 = anon_objs["rule90"], anon_objs["rule110"]
    same_edges_after_seed_perm = None
    # compare canonical edge set under ground-truth identity (template is rule-independent)
    ni["causal_graph_ignores_rule"] = {
        "claim": "Rule 90 and Rule 110 have identical causal-template edge sets (same n,T) and identical causal-only WL signature; the state coloring is the only carrier of dynamics.",
        "rule90_template_edges": len(gt90["edges_template"]),
        "rule110_template_edges": len(gt110["edges_template"]),
        "identical_template_edge_set": set(gt90["edges_template"]) == set(gt110["edges_template"]),
        "wl_causal_only_rule90": out["fabrics"]["rule90"]["wl_causal_only"]["sig_hash"],
        "wl_causal_only_rule110": out["fabrics"]["rule110"]["wl_causal_only"]["sig_hash"],
        "state_colored_wl_rule90": out["fabrics"]["rule90"]["wl_state_colored_mod_complement"]["sig_hash"],
        "state_colored_wl_rule110": out["fabrics"]["rule110"]["wl_state_colored_mod_complement"]["sig_hash"],
        "state_colored_signatures_differ": out["fabrics"]["rule90"]["wl_state_colored_mod_complement"]["sig_hash"] != out["fabrics"]["rule110"]["wl_state_colored_mod_complement"]["sig_hash"],
    }

    # 2. complement gauge: Rule 90 with complement states == Rule 165 on complemented initial condition
    init165 = [1 - b for b in init90]
    gt165 = build_1d("rule165", 165, n1, T1, init165)
    map_id = {t * n1 + x: t * n1 + x for t in range(T1 + 1) for x in range(n1)}
    iso90_165 = mapping_isomorphism(gt90, gt165, map_id, complement=True)
    fab165, _ = anonymize(gt165, seed=1)
    wl165 = wl_signature(len(fab165["events"]), [tuple(e) for e in fab165["edges"]],
                         states=[e["state"] for e in fab165["events"]], state_gauge_complement=True)
    ni["complement_gauge_rule90_vs_rule165"] = {
        "claim": "Rule 165(l,c,r) = 1 - Rule 90(l,c,r). Complementing every event state in a Rule 90 fabric gives a Rule 165 fabric (and vice versa), so unrestricted bit relabeling makes the two rules non-identifiable.",
        "isomorphism_with_state_complement": iso90_165,
        "rule90_state_colored_wl_mod_complement": out["fabrics"]["rule90"]["wl_state_colored_mod_complement"]["sig_hash"],
        "rule165_state_colored_wl_mod_complement": wl165["sig_hash"],
        "state_rule_165_check": all(
            eca(165, *((1 - gt90["states_layers"][e["t"] - 1][(e["x"] - 1) % n1]),
                       1 - gt90["states_layers"][e["t"] - 1][e["x"]],
                       1 - gt90["states_layers"][e["t"] - 1][(e["x"] + 1) % n1])) == e["state"]
            for e in gt165["events"] if e["t"] >= 1),
    }

    # 3. mirror gauge: Rule 110 reflected == Rule 124
    init124 = [init110[(-x) % n1] for x in range(n1)]
    gt124 = build_1d("rule124", 124, n1, T1, init124)
    map_reflect = {t * n1 + x: t * n1 + ((-x) % n1) for t in range(T1 + 1) for x in range(n1)}
    iso110_124 = mapping_isomorphism(gt110, gt124, map_reflect, complement=False)
    ni["mirror_gauge_rule110_vs_rule124"] = {
        "claim": "Rule 124 is the left-right mirror of Rule 110: 124(l,c,r)=110(r,c,l). Reflecting space maps a Rule 110 fabric to a Rule 124 fabric, so spatial orientation/rule identity is non-identifiable without an external orientation gauge.",
        "isomorphism_under_spatial_reflection": iso110_124,
        "mirror_identity_checked": all(eca(124, l, c, r) == eca(110, r, c, l) for l in (0, 1) for c in (0, 1) for r in (0, 1)),
    }

    # 4. local degree 9 does not imply dimension 2
    dim_r4 = out["fabrics"]["radius4_1d_template"]["dimension_estimate_from_anonymous_fabric"]
    dim_life = out["fabrics"]["life"]["dimension_estimate_from_anonymous_fabric"]
    ni["local_degree_9_ambiguity"] = {
        "claim": "A 1D radius-4 causal template has in-degree 9, identical to 2D Life's 3x3 template, yet its cone-growth dimension is 1, not 2. Local in-degree alone cannot identify spatial dimension.",
        "radius4_1d_template_in_degree_hist": out["fabrics"]["radius4_1d_template"]["in_degree_hist"],
        "life_in_degree_hist": out["fabrics"]["life"]["in_degree_hist"],
        "radius4_dimension_estimate": dim_r4,
        "life_dimension_estimate": dim_life,
    }

    # 5. bounded causal access cannot identify global circumference
    h = 6
    nA, nB2 = 101, 61
    # same initial patch on [-2h,2h] = [-12,12] around x=0 (length 4h+1 = 25,
    # covering the initial offsets reached by the depth-h forward diamond);
    # different elsewhere and different widths
    initA = _init_bits(nA, seed=555, p=0.5)
    initB2 = _init_bits(nB2, seed=556, p=0.5)
    patch = _init_bits(4 * h + 1, seed=557, p=0.5)
    for i, x in enumerate(range(-2 * h, 2 * h + 1)):
        initA[x % nA] = patch[i]
        initB2[x % nB2] = patch[i]
    gtA = build_1d("r90_n101", 90, nA, h, initA)
    gtB = build_1d("r90_n61", 90, nB2, h, initB2)
    # causal future of root (0,0): events (x,t) with t<=h, |x|<=t (no wrap since t<=6)
    def causal_diamond(gt, n):
        layers = gt["states_layers"]
        return {(t, x): layers[t][x % n] for t in range(h + 1) for x in range(-t, t + 1, 2)}
    # Rule 90 only even offsets reachable from root via template? template includes center so all x with |x|<=t reachable
    def causal_diamond_full(gt, n):
        layers = gt["states_layers"]
        return {(t, x): layers[t][x % n] for t in range(h + 1) for x in range(-t, t + 1)}
    dA = causal_diamond_full(gtA, nA)
    dB = causal_diamond_full(gtB, nB2)
    ni["bounded_access_circumference"] = {
        "claim": "Two Rule 90 tori of different widths (101 vs 61) with the same initial patch on [-12,12] (length 4h+1 = 25, the initial offsets reached by the depth-6 forward diamond) have identical state-labeled causal diamonds of depth 6 around the root; global circumference/topology is not identifiable from bounded causal access.",
        "depth_h": h,
        "widths": [nA, nB2],
        "patch_offsets": [-2 * h, 2 * h],
        "patch_length": 4 * h + 1,
        "diamond_events": len(dA),
        "diamonds_equal": dA == dB,
        "diamond_states_sha256": hashlib.sha256(repr(sorted(dA.items())).encode()).hexdigest()[:16],
    }

    # 6. temporal direction: causal-only graph is time-reversal symmetric; reversible block CA is deterministic both ways
    # time-reversal map (t,x)->(T-t,x) preserves template edges as an undirected structure reversed
    rev_map = {t * n1 + x: (T1 - t) * n1 + x for t in range(T1 + 1) for x in range(n1)}
    e90 = set(gt90["edges_template"])
    rev_edges_ok = all((rev_map[v], rev_map[u]) in e90 for u, v in e90)
    # block CA: reverse trajectory from final layer using same gate and reversed pairing order
    layers_rev = [gtBlock["states_layers"][-1][:]]
    for t in range(TB - 1, -1, -1):
        pairs = gtBlock["pairings"][t]
        prev = layers_rev[-1]
        cur = prev[:]
        # G is involution; inverse of step t uses same pairs and gate
        for a, b in pairs:
            cur[a] = prev[a]
            cur[b] = prev[a] ^ prev[b]
        layers_rev.append(cur)
    rev_matches = all(layers_rev[TB - t] == gtBlock["states_layers"][t] for t in range(TB + 1))
    detB = out["fabrics"]["block_cnot"]["determinism"]
    out["effective_dependence"]["block_cnot"]["reversibility_check"] = {
        "gate_involution": all(((a, a ^ b)[0], (a, a ^ b)[0] ^ (a, a ^ b)[1]) == (a, b) for a in (0, 1) for b in (0, 1)),
        "reverse_trajectory_reproduces_forward": rev_matches,
        "pairing_phase_reversed": True,
    }
    ni["temporal_direction"] = {
        "claim": "The causal-only template graph of the 1D cylinder is isomorphic to its edge-reversed version under (t,x)->(T-t,x), so causal order alone carries no arrow. In Rule 90, Rule 110 and Life the state coloring selects a unique functional direction (forward deterministic with ambiguity 0; reverse ambiguous). In the reversible block CNOT CA the reversed state-labeled trajectory is itself an exact trajectory of the same rule (reverse reproduces forward), while anonymous local template determinism fails in both orientations because swapping the two cells of a pair is a template automorphism; only the global bijectivity (not an anonymous local tuple) establishes reversibility.",
        "causal_only_time_reversal_edge_isomorphism": rev_edges_ok,
        "block_cnot_reverse_trajectory_reproduces_forward": rev_matches,
        "block_cnot_arbitrary_tuple_determinism_forward": detB["forward"],
        "block_cnot_arbitrary_tuple_determinism_reverse": detB["reverse"],
        "block_cnot_note": "local template pair is symmetric under swapping its two cells, so anonymous local determinism fails in both orientations even though the global transition is bijective and reversed state trajectory is exact",
        "rule90_forward_ambiguity_rate": out["fabrics"]["rule90"]["determinism"]["forward"]["ambiguity_rate_repeated"],
        "rule90_reverse_ambiguity_rate": out["fabrics"]["rule90"]["determinism"]["reverse"]["ambiguity_rate_repeated"],
        "rule110_forward_ambiguity_rate": out["fabrics"]["rule110"]["determinism"]["forward"]["ambiguity_rate_repeated"],
        "rule110_reverse_ambiguity_rate": out["fabrics"]["rule110"]["determinism"]["reverse"]["ambiguity_rate_repeated"],
        "life_forward_ambiguity_rate": out["fabrics"]["life"]["determinism"]["forward"]["ambiguity_rate_repeated"],
        "life_reverse_ambiguity_rate": out["fabrics"]["life"]["determinism"]["reverse"]["ambiguity_rate_repeated"],
    }
    out["non_identifiability"] = ni

    # ---- rule 90 cycle reconstruction vs ground truth (gauge check) ----
    ord90 = out["fabrics"]["rule90"]["common_predecessor_overlap"]
    out["checks"]["rule90_cycle_reconstruction"] = {
        "reconstructed_cycle": ord90["reconstructed_cycle"],
        "degree_histogram": ord90["overlap_graph_degree_histogram"],
    }
    out["checks"]["anonymous_output_scan"] = {
        "all_fabrics_pass": all(v["anonymous_check"] for v in anon_checks.values()),
        "forbidden_keys": sorted({"x", "y", "t", "time", "timestamp", "coord", "cell", "rule"}),
    }
    out["checks"]["name_free_structural_dispatch"] = {
        "selection_inputs": "anonymous event ids, state bits, directed edges only",
        "detectors": {name: out["fabrics"][name]["common_predecessor_overlap"]["detector"] for name in gts},
        "dispatches": {name: out["fabrics"][name]["common_predecessor_overlap"]["dispatch"] for name in gts},
        "derived_thresholds": {name: out["fabrics"][name]["common_predecessor_overlap"]["derived_threshold"] for name in gts},
        "sample_ranks": {name: out["fabrics"][name]["common_predecessor_overlap"]["sample_rank"] for name in gts},
        "dimension_H": {name: out["fabrics"][name]["dimension_estimate_from_anonymous_fabric"]["H"] for name in gts},
        "rationale_steps_recorded": {name: len(out["fabrics"][name]["common_predecessor_overlap"]["rationale"]) for name in gts},
    }
    out["definitions"] = {
        "event_fabric": "Finite DAG: anonymous event ids colored by state bit; directed edges are the local causal-template cover relations (radius-1 1D, 3x3 2D, pair-block reversible). Coordinates, timestamps, cell labels, update schedules and rule names are not present in fabric files.",
        "causal_template_order": "Transitive closure of the fabric's directed causal-template edges.",
        "syntactic_dependency": "Rule-table support: an input slot is syntactically used iff flipping it in some rule-table context changes the output; syntactic reach is transitive closure of support edges.",
        "realized_direct_effective": "On the realized baseline trajectory, flip one input slot at one event and evaluate the rule; record whether the immediate target state changes (do-intervention, one step).",
        "multi_step_effective": "Flip the state at a source event, evolve the CA forward to the horizon, and record all later events whose states differ from baseline. Background- and rule-dependent; not transitive in general.",
        "dimension_estimate": "Shell-growth estimator from minimal-rank events: S(h) = mean reachable events at exact rank difference h; local exponents d_h = log(S(h+1)/S(h)) / log((2h+3)/(2h+1)); report the mean over h>=2. H is min(8, height) reduced before a shell fills the whole rank level (level saturations are finite-size artifacts, not local cone growth).",
        "rank": "Longest directed path from minimal events; graded if equal to shortest-path rank for every event.",
        "structural_overlap_dispatch": "Name-free reconstruction dispatch. At the first non-minimal rank, compute the full threshold-free shared-predecessor overlap multiplicity histogram and each candidate threshold's graph profile. Priority: (1) ring_cycle if some observed threshold makes the overlap graph a single connected 2-regular cycle (>2 nodes), using ordered-cycle-window local determinism with window size = bulk in-degree; (2) block_2d otherwise if some threshold makes the overlap graph regular with closed neighbourhood size = bulk in-degree and every rank-2 in-neighbourhood has a unique predecessor-overlap centre, using block-centre determinism; (3) generic_local otherwise, using plain ordered in/out-neighbour tuple determinism. Every derived threshold, rank and rationale is stored per fabric in common_predecessor_overlap; no generator name, supplied coordinate, pre-set threshold or name-selected max_h enters.",
        "temporal_direction_test": "Compare state ambiguity of in-neighbour vs out-neighbour tuples on the anonymous fabric (both orientations); an exact function in one direction only indicates a dynamical arrow.",
    }
    out["external_references_checked"] = [
        {"citation": "Matthew Cook, 'Universality in Elementary Cellular Automata', Complex Systems 15(1):1-40 (2004), DOI 10.25088/ComplexSystems.15.1.1.",
         "url": "https://content.wolfram.com/sites/13/2023/02/15-1-1.pdf",
         "checked": "Read pp.1-12 (PDF extract). p.1 defines Rule 110 F table (8 entries) and states proof of Wolfram's 1985 conjecture that Rule 110 is computationally universal; Sec.3 discusses gliders."},
        {"citation": "Sumati Surya, 'The causal set approach to quantum gravity', Living Reviews in Relativity 22:5 (2019), arXiv:1903.11544v2.",
         "url": "https://arxiv.org/html/1903.11544v2",
         "checked": "Read abstract, Sec.1-2, and queried Sec.4.1. Theorem 2.1 (HKMM): a chronological bijection between future-and-past-distinguishing d>2 spacetimes implies conformal isometry. Sec.4.1 Eq.(14) defines ordering fraction r=2R/(n(n-1)); Eqs.(17)-(18) give Myrheim-Meyer estimator <R>/<n>^2 = Gamma(d+1)Gamma(d/2)/(4 Gamma(3d/2)) = f0(d); midpoint-scaling estimator attributed to Bombelli (1987) and Reid (2003)."},
        {"citation": "Luca Bombelli, Joe Henson, Rafael D. Sorkin, 'Discreteness without symmetry breaking: a theorem', Mod.Phys.Lett. A24:2579-2587 (2009), arXiv:gr-qc/0605006.",
         "url": "https://arxiv.org/abs/gr-qc/0605006",
         "checked": "Read arXiv abstract: no equivariant measurable map from Poisson sprinklings to spacetime directions (even locally); no finite-valency graph consistently with Lorentz invariance."},
        {"citation": "James P. Rupe and James P. Crutchfield, 'Local causal states and discrete coherent structures', Chaos 28, 075304 (2018), arXiv:1801.00515.",
         "url": "https://arxiv.org/abs/1801.00515",
         "checked": "Read arXiv abstract: behavior-driven local causal-state reconstruction of coherent structures from spatiotemporal fields without direct equation analysis, illustrated on ECA."},
    ]

    out["runtime_seconds"] = round(time.time() - START, 2)
    out["generated_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2, sort_keys=True)
    print(json.dumps({"runtime_seconds": out["runtime_seconds"],
                      "fabrics": {k: {"N": v["n_events"], "E": v["n_causal_template_edges"],
                                      "dim_est": v["dimension_estimate_from_anonymous_fabric"].get("dimension_estimate"),
                                      "graded": v["rank"]["graded"],
                                      "cycle": v["common_predecessor_overlap"]["reconstructed_cycle"]}
                                  for k, v in out["fabrics"].items()},
                      "effective_pairs": {k: v.get("multi_step_perturbation", {}).get("effective_pairs")
                                          for k, v in out["effective_dependence"].items()},
                      "results_path": out_path}, indent=2))

# helper used above: reachability in ground-truth id ordering (for perturbation comparisons)
def reach_gt(gt):
    N = len(gt["events"])
    edges = gt["edges_template"]
    out_adj, in_adj = adjacency(N, edges)
    ri = rank_and_graded(N, in_adj, out_adj)
    return transitive_reach(N, out_adj, ri["topo"])

if __name__ == "__main__":
    main()
