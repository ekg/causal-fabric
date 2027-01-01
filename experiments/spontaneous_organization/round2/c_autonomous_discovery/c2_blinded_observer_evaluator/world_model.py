"""Round 2 Program C2: homogeneous world model (PRIVATE generator side).

This module is used only by the generator/evaluator/measurement scripts, never
by the blinded observer.  It defines a declared finite class of homogeneous
worlds:

* a finite vertex-transitive supplied interaction fabric (potential
  connectivity) on sites 0..n-1: a cycle, a complete graph, or a circulant
  graph with offsets {1,2} for n >= 7;
* binary local alphabet Q = {0,1};
* ONE permutation-equivariant local rule applied uniformly at every site: the
  rule output at a site is a symmetric function of the active-neighbour count
  and (for two rules) the site's own state;
* asynchronous single-site local events: action i writes only site i;
* a site-permutation-invariant initial state: all-0 or all-1.

No root, privileged site, prescribed shape, installed role, target set, or
site-specific rule parameter is supplied.  Every world's transition table is
deterministic and total.  The public observer must discover organization from
that table alone.
"""
from __future__ import annotations

from collections import deque
from itertools import product
from typing import Any, Dict, List, Tuple

FABRIC_IDS = ("fabric_cycle", "fabric_complete", "fabric_circulant")
TRAIN_RULE_IDS = (
    "rule_const0",
    "rule_const1",
    "rule_identity",
    "rule_negate",
    "rule_or_neighbors",
    "rule_anti_majority_neighbors",
)
HELDOUT_RULE_IDS = (
    "rule_parity_neighbors",
    "rule_not_all_neighbors",
    "rule_exact_half_neighbors",
)
ALL_RULE_IDS = TRAIN_RULE_IDS + HELDOUT_RULE_IDS
INITIAL_IDS = ("init_all0", "init_all1")

TRAIN_SIZES = (5, 6)
QUERY_SIZES = (7, 8)
ALL_SIZES = (5, 6, 7, 8)

FABRIC_CLASS = {
    "fabric_cycle": "class_geometric_low_dim",
    "fabric_circulant": "class_geometric_low_dim",
    "fabric_complete": "class_low_diameter_non_geometric",
}

ORGANIZATION_CLASSES = (
    "extinct",
    "active_noncore",
    "persistent_static",
    "persistent_generative",
)


# ---------------------------------------------------------------------------
# Fabrics (declared supplied potential connectivity, vertex-transitive)
# ---------------------------------------------------------------------------

def adjacency(fabric: str, n: int) -> List[List[int]]:
    """Return a symmetric adjacency list for a declared vertex-transitive fabric."""
    if fabric == "fabric_cycle":
        if n < 3:
            raise ValueError("cycle needs n>=3")
        adj = [[(i - 1) % n, (i + 1) % n] for i in range(n)]
    elif fabric == "fabric_complete":
        if n < 2:
            raise ValueError("complete needs n>=2")
        adj = [[j for j in range(n) if j != i] for i in range(n)]
    elif fabric == "fabric_circulant":
        if n < 7:
            # Defined only for held-out sizes n in {7,8}; lower n would duplicate
            # smaller fabrics (n=5 circulant {1,2} equals K5).
            raise ValueError("circulant only declared for n>=7")
        offsets = (1, 2)
        adj = []
        for i in range(n):
            nbrs = set()
            for off in offsets:
                nbrs.add((i + off) % n)
                nbrs.add((i - off) % n)
            nbrs.discard(i)
            adj.append(sorted(nbrs))
    else:
        raise ValueError(f"unknown fabric id: {fabric}")
    for i in range(n):
        if i in adj[i]:
            raise ValueError("loops are not allowed in supplied fabrics")
        adj[i] = sorted(adj[i])
    return adj


def _is_automorphism(adj: List[List[int]], perm: List[int]) -> bool:
    n = len(adj)
    if sorted(perm) != list(range(n)):
        return False
    for i in range(n):
        mapped = sorted(perm[j] for j in adj[i])
        if mapped != adj[perm[i]]:
            return False
    return True


def fabric_automorphism_witnesses(fabric: str, n: int) -> Dict[str, Any]:
    """Constructive witnesses that the fabric is vertex-transitive.

    For cycle/circulant, rotations r_v(i) = (i+v) mod n are automorphisms and
    map site 0 to every site v.  For complete, transpositions (0 v) are
    automorphisms mapping 0 to v.  Returns exact checks, not an asserted claim.
    """
    adj = adjacency(fabric, n)
    witnesses = []
    for v in range(n):
        if fabric in ("fabric_cycle", "fabric_circulant"):
            perm = [(i + v) % n for i in range(n)]
        else:
            perm = list(range(n))
            perm[0], perm[v] = perm[v], perm[0]
        ok = _is_automorphism(adj, perm) and perm[0] == v
        witnesses.append({"from_site": 0, "to_site": v, "perm": perm, "is_automorphism": ok})
    return {
        "fabric": fabric,
        "n_sites": n,
        "degree_sequence": sorted({len(a) for a in adj}),
        "regular": len({len(a) for a in adj}) == 1,
        "witness_count": len(witnesses),
        "witnesses_all_valid_map_0_to_each_site": all(w["is_automorphism"] for w in witnesses),
        "all_permutations_verified": all(w["is_automorphism"] for w in witnesses),
    }


# ---------------------------------------------------------------------------
# Uniform permutation-equivariant local rules
# ---------------------------------------------------------------------------

USES_OWN_STATE = {
    "rule_const0": False,
    "rule_const1": False,
    "rule_identity": True,
    "rule_negate": True,
    "rule_or_neighbors": False,
    "rule_anti_majority_neighbors": False,
    "rule_parity_neighbors": False,
    "rule_not_all_neighbors": False,
    "rule_exact_half_neighbors": False,
}


def rule_value(rule: str, own: int, active_neighbors: int, degree: int) -> int:
    """Symmetric local Boolean rule f(own, count_active_neighbours, degree)."""
    k = active_neighbors
    d = degree
    if rule == "rule_const0":
        return 0
    if rule == "rule_const1":
        return 1
    if rule == "rule_identity":
        return own
    if rule == "rule_negate":
        return 1 - own
    if rule == "rule_or_neighbors":
        return 1 if k >= 1 else 0
    if rule == "rule_anti_majority_neighbors":
        return 1 if 2 * k < d else 0
    if rule == "rule_parity_neighbors":
        return k % 2
    if rule == "rule_not_all_neighbors":
        return 1 if k < d else 0
    if rule == "rule_exact_half_neighbors":
        return 1 if 2 * k == d else 0
    raise ValueError(f"unknown rule id: {rule}")


def rule_neighbor_only_table(rule: str, degree: int) -> List[int]:
    """Truth table f(k) for k=0..degree with own state ignored (private metadata)."""
    if USES_OWN_STATE[rule]:
        raise ValueError("rule depends on own state; no neighbor-only table")
    return [rule_value(rule, 0, k, degree) for k in range(degree + 1)]


def step_state(state: Tuple[int, ...], action: int, adj: List[List[int]], rule: str) -> Tuple[int, ...]:
    """One asynchronous local event: action i writes only site i."""
    i = action
    k = 0
    for j in adj[i]:
        k += state[j]
    out = list(state)
    out[i] = rule_value(rule, state[i], k, len(adj[i]))
    return tuple(out)


def permute_state(state: Tuple[int, ...], perm: List[int]) -> Tuple[int, ...]:
    """Apply site permutation: new[perm[i]] = old[i]."""
    n = len(state)
    out = [0] * n
    for i in range(n):
        out[perm[i]] = state[i]
    return tuple(out)


def equivariance_check(fabric: str, n: int, rule: str) -> Dict[str, Any]:
    """Verify exact site-permutation equivariance on all 2^n states.

    Generators:
      * cycle/circulant: rotation by 1 (cyclic group);
      * complete: adjacent transpositions (generate S_n).
    The rule depends only on the active-neighbour count (and own state), and
    each generator is a graph automorphism; this is checked exhaustively.
    """
    adj = adjacency(fabric, n)
    if fabric in ("fabric_cycle", "fabric_circulant"):
        generators = [[(i + 1) % n for i in range(n)]]
    else:
        generators = []
        for i in range(n - 1):
            p = list(range(n))
            p[i], p[i + 1] = p[i + 1], p[i]
            generators.append(p)
    checked = 0
    failures = 0
    for x in product((0, 1), repeat=n):
        for perm in generators:
            px = permute_state(x, perm)
            for action in range(n):
                lhs = permute_state(step_state(x, action, adj, rule), perm)
                rhs = step_state(px, perm[action], adj, rule)
                checked += 1
                if lhs != rhs:
                    failures += 1
    inv0 = permute_state((0,) * n, generators[0]) == (0,) * n
    inv1 = permute_state((1,) * n, generators[0]) == (1,) * n
    return {
        "fabric": fabric,
        "n_sites": n,
        "rule": rule,
        "generator_count": len(generators),
        "checked_state_action_permutation_triples": checked,
        "equivariance_failures": failures,
        "initial_all0_generator_invariant": inv0,
        "initial_all1_generator_invariant": inv1,
    }


# ---------------------------------------------------------------------------
# Reachable transition table
# ---------------------------------------------------------------------------

def build_transition_table(
    fabric: str, n: int, rule: str, init_kind: str
) -> Tuple[List[Tuple[int, ...]], List[List[int]], int]:
    """BFS reachable states from a uniform initial state; returns sorted table.

    States are sorted lexicographically.  Action i writes site i and is total.
    """
    if init_kind == "init_all0":
        initial = (0,) * n
    elif init_kind == "init_all1":
        initial = (1,) * n
    else:
        raise ValueError(init_kind)
    adj = adjacency(fabric, n)
    order: List[Tuple[int, ...]] = [initial]
    seen = {initial}
    q = deque([initial])
    while q:
        x = q.popleft()
        for a in range(n):
            y = step_state(x, a, adj, rule)
            if y not in seen:
                seen.add(y)
                order.append(y)
                q.append(y)
    states = sorted(order)
    idx = {s: i for i, s in enumerate(states)}
    transitions: List[List[int]] = []
    for s in states:
        row = [idx[step_state(s, a, adj, rule)] for a in range(n)]
        transitions.append(row)
    return states, transitions, idx[initial]


# ---------------------------------------------------------------------------
# Independent truth profile (bitset transitive closure; distinct from both
# observer Tarjan and evaluator Kosaraju)
# ---------------------------------------------------------------------------

def _terminal_sccs_bitset(
    m: int, transitions: List[List[int]]
) -> List[List[int]]:
    adj_sets = [set(row) for row in transitions]
    reach = []
    for i in range(m):
        mask = 1 << i
        for j in adj_sets[i]:
            mask |= 1 << j
        reach.append(mask)
    # Bitset Warshall transitive closure.
    for k in range(m):
        bit = 1 << k
        rk = reach[k]
        for i in range(m):
            if reach[i] & bit:
                reach[i] |= rk
    assigned = [False] * m
    comps: List[List[int]] = []
    for i in range(m):
        if assigned[i]:
            continue
        comp = [j for j in range(m) if (reach[i] >> j) & 1 and (reach[j] >> i) & 1]
        for j in comp:
            assigned[j] = True
        comps.append(sorted(comp))
    terminal: List[List[int]] = []
    for comp in comps:
        member = set(comp)
        closed = True
        for i in comp:
            for j in adj_sets[i]:
                if j not in member:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(comp)
    return terminal


def truth_profile_from_table(
    n_sites: int,
    states: List[Tuple[int, ...]] | List[List[int]],
    transitions: List[List[int]],
    initial_index: int,
) -> Dict[str, Any]:
    """Operational profile computed only from a public transition table."""
    states_t = [tuple(int(v) for v in s) for s in states]
    m = len(states_t)
    initial_active = sum(states_t[initial_index])
    terminal = _terminal_sccs_bitset(m, transitions)
    records: List[Dict[str, Any]] = []
    for comp in terminal:
        comp_states = [states_t[i] for i in comp]
        core_sites = [j for j in range(n_sites) if all(s[j] == 1 for s in comp_states)]
        union_sites = [j for j in range(n_sites) if any(s[j] == 1 for s in comp_states)]
        counts = [sum(s) for s in comp_states]
        records.append(
            {
                "size": len(comp),
                "core_sites": core_sites,
                "union_sites": union_sites,
                "core_size": len(core_sites),
                "union_size": len(union_sites),
                "min_active": min(counts),
                "max_active": max(counts),
                "states": [list(s) for s in comp_states],
            }
        )
    records.sort(
        key=lambda r: (-r["max_active"], -r["core_size"], -r["size"], r["states"])
    )
    max_core = max((r["core_size"] for r in records), default=0)
    max_union = max((r["union_size"] for r in records), default=0)
    max_active = max((r["max_active"] for r in records), default=0)
    min_active = min((r["min_active"] for r in records), default=0)
    persistent = any(r["core_size"] > 0 for r in records)
    generative = any(
        r["core_size"] > 0 and r["max_active"] > initial_active for r in records
    )
    recurrent_activity = any(r["max_active"] > 0 for r in records)
    if not recurrent_activity:
        org_class = "extinct"
    elif not persistent:
        org_class = "active_noncore"
    elif not generative:
        org_class = "persistent_static"
    else:
        org_class = "persistent_generative"
    signature = sorted(
        [
            r["size"],
            r["core_size"],
            r["union_size"],
            r["min_active"],
            r["max_active"],
        ]
        for r in records
    )
    return {
        "n_sites": n_sites,
        "initial_active": initial_active,
        "reachable_state_count": m,
        "terminal_scc_count": len(records),
        "max_terminal_state_count": max((r["size"] for r in records), default=0),
        "terminal_total_states": sum(r["size"] for r in records),
        "max_terminal_core_size": max_core,
        "max_terminal_union_support": max_union,
        "min_terminal_active": min_active,
        "max_terminal_active": max_active,
        "persistent_org": bool(persistent),
        "generative": bool(generative),
        "recurrent_activity": bool(recurrent_activity),
        "organization_class": org_class,
        "organization_signature": signature,
        "terminal_records": records,
    }


def public_world_record(
    world_id: str,
    n_sites: int,
    states: List[Tuple[int, ...]],
    transitions: List[List[int]],
    initial_index: int,
) -> Dict[str, Any]:
    """Only generic observable fields; no provenance, labels, or outcome values."""
    return {
        "id": world_id,
        "site_count": int(n_sites),
        "action_count": int(n_sites),
        "initial_index": int(initial_index),
        "states": [list(s) for s in states],
        "transitions": [list(row) for row in transitions],
    }


def world_truth_record(
    public_world: Dict[str, Any],
    *,
    fabric: str,
    rule: str,
    init_kind: str,
    split: str,
) -> Dict[str, Any]:
    """Private evaluator truth record (never copied into public files)."""
    n = int(public_world["site_count"])
    prof = truth_profile_from_table(
        n,
        public_world["states"],
        public_world["transitions"],
        public_world["initial_index"],
    )
    degree = len(adjacency(fabric, n)[0])
    return {
        "id": public_world["id"],
        "split": split,
        "fabric": fabric,
        "fabric_class": FABRIC_CLASS[fabric],
        "rule_family": rule,
        "n_sites": n,
        "initial_kind": init_kind,
        "degree": degree,
        "heldout_size": n in QUERY_SIZES,
        "heldout_rule": rule in HELDOUT_RULE_IDS,
        "heldout_fabric": fabric == "fabric_circulant",
        "rule_uses_own_state": USES_OWN_STATE[rule],
        "rule_neighbor_only_table": (
            None if USES_OWN_STATE[rule] else rule_neighbor_only_table(rule, degree)
        ),
        "truth": {
            k: prof[k]
            for k in (
                "n_sites",
                "initial_active",
                "reachable_state_count",
                "terminal_scc_count",
                "max_terminal_state_count",
                "terminal_total_states",
                "max_terminal_core_size",
                "max_terminal_union_support",
                "min_terminal_active",
                "max_terminal_active",
                "persistent_org",
                "generative",
                "recurrent_activity",
                "organization_class",
                "organization_signature",
            )
        },
        "truth_terminal_records": prof["terminal_records"],
    }


def world_configurations() -> List[Dict[str, Any]]:
    """Full factorial grid; train = seen sizes x train rules x seen fabrics."""
    configs = []
    idx = 0
    for n in ALL_SIZES:
        fabrics = ["fabric_cycle", "fabric_complete"]
        if n >= 7:
            fabrics.append("fabric_circulant")
        for fabric in fabrics:
            for rule in ALL_RULE_IDS:
                for init_kind in INITIAL_IDS:
                    split = (
                        "train"
                        if (
                            n in TRAIN_SIZES
                            and rule in TRAIN_RULE_IDS
                            and fabric in ("fabric_cycle", "fabric_complete")
                        )
                        else "query"
                    )
                    configs.append(
                        {
                            "grid_index": idx,
                            "fabric": fabric,
                            "n_sites": n,
                            "rule": rule,
                            "init_kind": init_kind,
                            "split": split,
                            "heldout_size": n in QUERY_SIZES,
                            "heldout_rule": rule in HELDOUT_RULE_IDS,
                            "heldout_fabric": fabric == "fabric_circulant",
                        }
                    )
                    idx += 1
    return configs
