"""Generator for the Wave-4 R4 blinded reconstruction experiment (no supplied port order).

Public schema v2:

    {"format": "unlabelled_local_fabric_v2_no_ports",
     "events": [{"id": int, "label": 0|1, "preds": [int, ...]}, ...]}

Event ids are randomly permuted.  In the main `noports` block each event's `preds`
list is independently randomly permuted: the list is an *anonymous unordered set*
of predecessor events and its order carries no semantics.  No family, rule, seed,
coordinate, timestamp, orbit, rank, port-role or truth field is serialized.

The internal (private) event records retain the true ordered role arguments, which
are used only to compute rule-level truth (essential arity, rule symmetry flag,
role-aware ordered arrow) and the ordered-port reference block.  Nothing private
is written to the public object.
"""

from __future__ import annotations

import itertools
import random
from typing import Callable, Dict, List, Tuple

PUBLIC_FORMAT = "unlabelled_local_fabric_v2_anonymous"
ORBITS = ("uniform", "single", "two", "three", "sparse", "alternating")
FORBIDDEN_PUBLIC_KEYS = {
    "family", "rule", "seed", "truth", "ground_truth", "effective_arity",
    "object_present", "dimension", "arrow", "arrow_ordered", "coordinate",
    "timestamp", "rank", "orbit", "identifiable", "consistency",
    "consistent_rule_arities", "consistent_symmetric_arities", "positional_rule",
    "symmetric_identifiable", "symmetric_consistent", "port", "ports", "slot",
}


# ---------------------------------------------------------------------------
# basic helpers
# ---------------------------------------------------------------------------

def essential_arity(func: Callable[..., int], arity: int) -> int:
    essential = 0
    for i in range(arity):
        for bits in itertools.product((0, 1), repeat=arity):
            flipped = list(bits)
            flipped[i] ^= 1
            if func(*bits) != func(*flipped):
                essential += 1
                break
    return essential


def is_symmetric(func: Callable[..., int], arity: int) -> bool:
    """True iff the generating function is invariant under all role permutations."""
    for perm in itertools.permutations(range(arity)):
        for bits in itertools.product((0, 1), repeat=arity):
            if func(*bits) != func(*[bits[i] for i in perm]):
                return False
    return True


def _table_arity_lookup(scope: int) -> List[int]:
    out = []
    for table in range(1 << (1 << scope)):
        def f(*bits, t=table, s=scope):
            index = 0
            for b in bits[:s]:
                index = (index << 1) | b
            return (t >> index) & 1
        out.append(essential_arity(f, scope))
    return out


_TABLE_ARITY = {1: _table_arity_lookup(1), 2: _table_arity_lookup(2), 3: _table_arity_lookup(3)}


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    index = (left << 2) | (center << 1) | right
    return (rule >> index) & 1


def _rel_offset(site_a: int, site_b: int, size: int) -> int:
    d = (site_b - site_a) % size
    if d > size // 2:
        d -= size
    return d


def initial_state(orbit: str, n: int, rng: random.Random) -> List[int]:
    if orbit == "uniform":
        return [0] * n
    if orbit == "single":
        state = [0] * n
        state[0] = 1
        return state
    if orbit == "two":
        state = [0] * n
        state[0] = 1
        state[n // 2] = 1
        return state
    if orbit == "three":
        state = [0] * n
        state[0] = 1
        state[n // 3] = 1
        state[(2 * n) // 3] = 1
        return state
    if orbit == "sparse":
        state = [1 if rng.random() < 0.25 else 0 for _ in range(n)]
        if sum(state) == 0:
            state[0] = 1
        if sum(state) == n:
            state[0] = 0
        return state
    if orbit == "alternating":
        return [1 if i % 2 == 0 else 0 for i in range(n)]
    raise ValueError(f"unknown orbit {orbit!r}")


# ---------------------------------------------------------------------------
# arrow truth: ordered (R2 reference) and unordered (R4 primary)
# ---------------------------------------------------------------------------

def _role_aware_arrow(events: List[dict], hidden_site: List[int], ring_size: int) -> str:
    """R2 ordered-port arrow truth (signed-offset role sort); reference only."""
    label = {e["uid"]: e["label"] for e in events}
    fwd_groups: Dict[Tuple[int, ...], set] = {}
    for e in events:
        if not e["preds"]:
            continue
        key = tuple(label[p] for p in e["preds"])
        fwd_groups.setdefault(key, set()).add(e["label"])
    fwd_ok = all(len(v) == 1 for v in fwd_groups.values()) and bool(fwd_groups)

    succ: Dict[int, List[Tuple[tuple, int]]] = {e["uid"]: [] for e in events}
    for e in events:
        v = e["uid"]
        for slot, p in enumerate(e["preds"]):
            key = (_rel_offset(hidden_site[p], hidden_site[v], ring_size), slot, hidden_site[v])
            succ[p].append((key, v))
    rev_groups: Dict[Tuple[int, ...], set] = {}
    for u, outs in succ.items():
        if not outs:
            continue
        outs_sorted = sorted(outs, key=lambda kv: kv[0])
        key = tuple(label[v] for _, v in outs_sorted)
        rev_groups.setdefault(key, set()).add(label[u])
    rev_ok = all(len(v) == 1 for v in rev_groups.values()) and bool(rev_groups)

    if fwd_ok and rev_ok:
        return "ambiguous"
    if fwd_ok and not rev_ok:
        return "directional"
    if rev_ok and not fwd_ok:
        return "reversed"
    return "none"


def _unordered_arrow(events: List[dict]) -> str:
    """Primary arrow truth under anonymous unordered ports.

    Forward: output is a single-valued function of (predecessor count, sorted
    predecessor labels).  Reverse: output is a single-valued function of
    (successor count, sorted successor labels).  No supplied slot order is used.
    """
    label = {e["uid"]: e["label"] for e in events}
    fwd_groups: Dict[Tuple[int, ...], set] = {}
    for e in events:
        if not e["preds"]:
            continue
        key = (len(e["preds"]),) + tuple(sorted(label[p] for p in e["preds"]))
        fwd_groups.setdefault(key, set()).add(e["label"])
    fwd_ok = all(len(v) == 1 for v in fwd_groups.values()) and bool(fwd_groups)

    succ: Dict[int, List[int]] = {e["uid"]: [] for e in events}
    for e in events:
        for p in e["preds"]:
            succ[p].append(e["uid"])
    rev_groups: Dict[Tuple[int, ...], set] = {}
    for u, outs in succ.items():
        if not outs:
            continue
        key = (len(outs),) + tuple(sorted(label[v] for v in outs))
        rev_groups.setdefault(key, set()).add(label[u])
    rev_ok = all(len(v) == 1 for v in rev_groups.values()) and bool(rev_groups)

    if fwd_ok and rev_ok:
        return "ambiguous"
    if fwd_ok and not rev_ok:
        return "directional"
    if rev_ok and not fwd_ok:
        return "reversed"
    return "none"


# ---------------------------------------------------------------------------
# orbit-consistency diagnostics
# ---------------------------------------------------------------------------

def _orbit_consistency(events: List[dict], scope: int = 3) -> dict:
    """R2 ordered-port orbit consistency (reference diagnostic)."""
    label = {e["uid"]: e["label"] for e in events}
    observed: Dict[Tuple[int, ...], int] = {}
    conflicts = 0
    n_trans = 0
    for e in events:
        if len(e["preds"]) != scope:
            continue
        n_trans += 1
        key = tuple(label[p] for p in e["preds"])
        if key in observed and observed[key] != e["label"]:
            conflicts += 1
        observed[key] = e["label"]
    if conflicts:
        return {"consistent_rule_arities": [], "n_observed_tuples": len(observed),
                "n_transitions": n_trans, "n_possible_tuples": 1 << scope,
                "conflicting_transitions": conflicts}
    arities = set()
    for table, ar in zip(range(1 << (1 << scope)), _TABLE_ARITY[scope]):
        ok = True
        for bits, out in observed.items():
            index = 0
            for b in bits:
                index = (index << 1) | b
            if ((table >> index) & 1) != out:
                ok = False
                break
        if ok:
            arities.add(ar)
    return {"consistent_rule_arities": sorted(arities), "n_observed_tuples": len(observed),
            "n_transitions": n_trans, "n_possible_tuples": 1 << scope,
            "conflicting_transitions": 0}


def _sym_table_output(table: int, k: int, count: int) -> int:
    return (table >> count) & 1


def _sym_table_essential_arity(table: int, k: int) -> int:
    vals = [_sym_table_output(table, k, c) for c in range(k + 1)]
    return 0 if len(set(vals)) == 1 else k


def orbit_consistency_symmetric(events: List[dict], scope: int) -> dict:
    """Exact set of essential arities of symmetric functions on `scope`
    anonymous bits consistent with every realized transition.

    A symmetric function on k bits is determined by the count of 1s among its
    inputs (2^(k+1) tables).  A function is consistent iff every realized
    (count -> output) pair agrees with the table.  The essential arity of a
    symmetric function on k bits is 0 (constant) or k.
    """
    label = {e["uid"]: e["label"] for e in events}
    observed: Dict[int, set] = {}
    n_trans = 0
    for e in events:
        if len(e["preds"]) != scope:
            continue
        n_trans += 1
        cnt = sum(int(label[p]) for p in e["preds"])
        observed.setdefault(cnt, set()).add(int(e["label"]))
    conflicts = sum(1 for s in observed.values() if len(s) > 1)
    if conflicts:
        return {"consistent_symmetric_arities": [], "n_observed_counts": len(observed),
                "n_transitions": n_trans, "n_possible_counts": scope + 1,
                "conflicting_counts": conflicts}
    arities = set()
    for table in range(1 << (scope + 1)):
        ok = True
        for cnt, outs in observed.items():
            (out,) = tuple(outs)
            if _sym_table_output(table, scope, cnt) != out:
                ok = False
                break
        if ok:
            arities.add(_sym_table_essential_arity(table, scope))
    return {"consistent_symmetric_arities": sorted(arities),
            "n_observed_counts": len(observed), "n_transitions": n_trans,
            "n_possible_counts": scope + 1, "conflicting_counts": 0}


# ---------------------------------------------------------------------------
# serialization
# ---------------------------------------------------------------------------

def _serialize_public(events: List[dict], rng: random.Random, unordered: bool = True) -> dict:
    uids = [e["uid"] for e in events]
    shuffled = uids[:]
    rng.shuffle(shuffled)
    mapping = {uid: new_id for new_id, uid in enumerate(shuffled)}
    public_events = []
    for e in sorted(events, key=lambda x: mapping[x["uid"]]):
        preds = [mapping[p] for p in e["preds"]]
        if unordered:
            rng.shuffle(preds)  # anonymous ports: list order carries no semantics
        public_events.append({
            "id": mapping[e["uid"]],
            "label": int(e["label"]),
            "preds": preds,
        })
    return {"format": PUBLIC_FORMAT, "events": public_events}


# ---------------------------------------------------------------------------
# truth assembly
# ---------------------------------------------------------------------------

def _truth_base(family: str, rule: str, seed: int, orbit: str, events: List[dict],
                arity: int, obj: bool, dim: str, arrow: str,
                arrow_ordered: str, positional_rule: bool, scope: int,
                extra: dict | None = None) -> dict:
    sym = orbit_consistency_symmetric(events, scope)
    ordc = _orbit_consistency(events, scope)
    out = {
        "family": family,
        "rule": rule,
        "seed": seed,
        "orbit": orbit,
        "localized": orbit not in ("uniform", "control"),
        "n_events": len(events),
        "effective_arity": None if arity is None else int(arity),
        "object_present": bool(obj),
        "dimension": dim,
        "arrow": arrow,
        "arrow_ordered": arrow_ordered,
        "positional_rule": bool(positional_rule),
        "port_scope": scope,
        "symmetric_consistent": bool(sym["consistent_symmetric_arities"]),
        "consistent_symmetric_arities": sym["consistent_symmetric_arities"],
        "symmetric_identifiable": bool(
            arity is not None and sym["consistent_symmetric_arities"] == [int(arity)]),
        "orbit_consistency_symmetric": sym,
        "orbit_consistency_ordered": ordc,
        "orbit_identifiable": bool(
            arity is not None and ordc["consistent_rule_arities"] == [int(arity)]),
    }
    if extra:
        out.update(extra)
    return out


def _object_truth(orbit: str, events: List[dict], final_state: List[int], n: int) -> bool:
    if orbit == "uniform":
        return False
    nonbg_events = sum(1 for e in events if e["label"] != 0)
    nonbg_final = sum(1 for x in final_state if x != 0)
    return bool(0 < nonbg_final < n and nonbg_events >= 2 and
                nonbg_events / len(events) <= 0.45)


# ---------------------------------------------------------------------------
# Family 1: elementary cellular automaton
# ---------------------------------------------------------------------------

CA_RULES = {
    0: (lambda l, c, r: 0, "rule_0_constant"),
    204: (lambda l, c, r: c, "rule_204_identity"),
    170: (lambda l, c, r: r, "rule_170_right_shift"),
    90: (lambda l, c, r: l ^ r, "rule_90_xor_sides"),
    60: (lambda l, c, r: l ^ c, "rule_60_xor_left_center"),
    150: (lambda l, c, r: l ^ c ^ r, "rule_150_xor_all"),
    110: (lambda l, c, r: eca_bit(110, l, c, r), "rule_110"),
}


def _ca_internal(rule: int, seed: int, orbit: str, N: int, T: int):
    func, rule_name = CA_RULES[rule]
    rng = random.Random(seed)
    state = [[0] * N for _ in range(T + 1)]
    state[0] = initial_state(orbit, N, rng)
    for t in range(1, T + 1):
        for i in range(N):
            state[t][i] = func(state[t - 1][(i - 1) % N],
                               state[t - 1][i],
                               state[t - 1][(i + 1) % N])
    events: List[dict] = []
    uid_of: Dict[Tuple[int, int], int] = {}
    hidden_site: List[int] = []
    uid = 0
    for t in range(T + 1):
        for i in range(N):
            uid_of[(t, i)] = uid
            uid += 1
    for t in range(T + 1):
        for i in range(N):
            u = uid_of[(t, i)]
            preds = []
            if t >= 1:
                preds = [uid_of[(t - 1, (i - 1) % N)],
                         uid_of[(t - 1, i)],
                         uid_of[(t - 1, (i + 1) % N)]]
            events.append({"uid": u, "label": state[t][i], "preds": preds})
            hidden_site.append(i)
    return events, hidden_site, state[T], rule_name, func


def generate_ca(rule: int, seed: int, orbit: str = "single", N: int = 16, T: int = 8,
                unordered: bool = True):
    events, hidden_site, final_state, rule_name, func = _ca_internal(rule, seed, orbit, N, T)
    arity = essential_arity(func, 3)
    positional = not is_symmetric(func, 3)
    arrow = _unordered_arrow(events)
    arrow_ordered = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    truth = _truth_base("ca", rule_name, seed, orbit, events, arity, obj, "1+1",
                        arrow, arrow_ordered, positional, 3)
    public = _serialize_public(events, random.Random(seed ^ 0x5A5A5A), unordered=unordered)
    return public, truth


# ---------------------------------------------------------------------------
# Family 2: asynchronous local rewriting
# ---------------------------------------------------------------------------

ASYNC_SPECS = {
    "set1": (lambda l, c, r: 1, "async_set1"),
    "toggle": (lambda l, c, r: 1 - c, "async_toggle"),
    "xor_pair": (lambda l, c, r: l ^ c, "async_xor_pair"),
    "and_pair": (lambda l, c, r: l & c, "async_and_pair"),
    "maj3": (lambda l, c, r: 1 if (l + c + r) >= 2 else 0, "async_maj3"),
    "xor3": (lambda l, c, r: l ^ c ^ r, "async_xor3"),
}


def _async_events(func, seed: int, orbit: str, N: int, steps: int):
    rng = random.Random(seed)
    state = initial_state(orbit, N, rng)
    events: List[dict] = []
    hidden_site: List[int] = []
    latest: List[int] = []
    uid = 0
    for i in range(N):
        events.append({"uid": uid, "label": state[i], "preds": []})
        hidden_site.append(i)
        latest.append(uid)
        uid += 1
    for _ in range(steps):
        site = rng.randrange(N)
        read_sites = [(site - 1) % N, site, (site + 1) % N]
        preds = [latest[s] for s in read_sites]
        vals = [state[s] for s in read_sites]
        new_val = int(func(*vals))
        events.append({"uid": uid, "label": new_val, "preds": preds})
        hidden_site.append(site)
        latest[site] = uid
        state[site] = new_val
        uid += 1
    return events, hidden_site, state


def generate_async(rule: str, seed: int, orbit: str = "single", N: int = 16,
                   steps: int = 96, unordered: bool = True):
    func, rule_name = ASYNC_SPECS[rule]
    events, hidden_site, final_state = _async_events(func, seed, orbit, N, steps)
    arity = essential_arity(func, 3)
    positional = not is_symmetric(func, 3)
    arrow = _unordered_arrow(events)
    arrow_ordered = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    truth = _truth_base("async_rewrite", rule_name, seed, orbit, events, arity, obj, "1+1",
                        arrow, arrow_ordered, positional, 3)
    public = _serialize_public(events, random.Random(seed ^ 0xA5A5A5), unordered=unordered)
    return public, truth


# ---------------------------------------------------------------------------
# Family 3: constraint-network local propagation
# ---------------------------------------------------------------------------

CONSTRAINT_SPECS = {
    "const_set1": (lambda a, b, c: 1, "constraint_set1"),
    "copy_left": (lambda a, b, c: a, "constraint_copy_left"),
    "xor_sides": (lambda a, b, c: a ^ c, "constraint_xor_sides"),
    "and_sides": (lambda a, b, c: a & c, "constraint_and_sides"),
    "majority": (lambda a, b, c: 1 if (a + b + c) >= 2 else 0, "constraint_majority"),
    "xor_all": (lambda a, b, c: a ^ b ^ c, "constraint_xor_all"),
}


def generate_constraint(rule: str, seed: int, orbit: str = "single", N: int = 16,
                        steps: int = 96, unordered: bool = True):
    func, rule_name = CONSTRAINT_SPECS[rule]
    events, hidden_site, final_state = _async_events(func, seed, orbit, N, steps)
    arity = essential_arity(func, 3)
    positional = not is_symmetric(func, 3)
    arrow = _unordered_arrow(events)
    arrow_ordered = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    truth = _truth_base("constraint_network", rule_name, seed, orbit, events, arity, obj, "1+1",
                        arrow, arrow_ordered, positional, 3)
    public = _serialize_public(events, random.Random(seed ^ 0x3C3C3C), unordered=unordered)
    return public, truth


# ---------------------------------------------------------------------------
# Reversing tasks
# ---------------------------------------------------------------------------

def generate_reversible_pairs(seed: int, orbit: str = "single", N: int = 16, T: int = 8,
                              unordered: bool = True):
    if N % 2:
        raise ValueError("reversible_pairs requires even N")
    rng = random.Random(seed)
    state = [[0] * N for _ in range(T + 1)]
    state[0] = initial_state(orbit, N, rng)
    for t in range(1, T + 1):
        for i in range(N):
            state[t][i] = state[t - 1][i ^ 1]
    events: List[dict] = []
    uid_of: Dict[Tuple[int, int], int] = {}
    hidden_site: List[int] = []
    uid = 0
    for t in range(T + 1):
        for i in range(N):
            uid_of[(t, i)] = uid
            uid += 1
    for t in range(T + 1):
        for i in range(N):
            u = uid_of[(t, i)]
            preds = []
            if t >= 1:
                preds = [uid_of[(t - 1, i)], uid_of[(t - 1, i ^ 1)]]
            events.append({"uid": u, "label": state[t][i], "preds": preds})
            hidden_site.append(i)
    func = lambda a, b: b
    arity = essential_arity(func, 2)
    positional = not is_symmetric(func, 2)
    arrow = _unordered_arrow(events)
    arrow_ordered = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, state[T], N)
    truth = _truth_base("ca_reversible", "swap_pairs", seed, orbit, events, arity, obj, "1+1",
                        arrow, arrow_ordered, positional, 2)
    public = _serialize_public(events, random.Random(seed ^ 0x6B6B6B), unordered=unordered)
    return public, truth


def generate_async_swap(seed: int, orbit: str = "single", N: int = 16,
                        steps: int = 96, unordered: bool = True):
    rng = random.Random(seed)
    state = initial_state(orbit, N, rng)
    events: List[dict] = []
    hidden_site: List[int] = []
    latest: List[int] = []
    uid = 0
    for i in range(N):
        events.append({"uid": uid, "label": state[i], "preds": []})
        hidden_site.append(i)
        latest.append(uid)
        uid += 1
    for _ in range(steps):
        i = rng.randrange(N)
        j = (i + 1) % N
        pi, pj = latest[i], latest[j]
        vi, vj = state[i], state[j]
        events.append({"uid": uid, "label": vj, "preds": [pi, pj]})
        hidden_site.append(i)
        uid_i = uid
        uid += 1
        events.append({"uid": uid, "label": vi, "preds": [pj, pi]})
        hidden_site.append(j)
        uid_j = uid
        uid += 1
        latest[i], latest[j] = uid_i, uid_j
        state[i], state[j] = vj, vi
    func = lambda a, b: b
    arity = essential_arity(func, 2)
    positional = not is_symmetric(func, 2)
    arrow = _unordered_arrow(events)
    arrow_ordered = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, state, N)
    truth = _truth_base("async_swap", "async_swap_pairs", seed, orbit, events, arity, obj, "1+1",
                        arrow, arrow_ordered, positional, 2)
    public = _serialize_public(events, random.Random(seed ^ 0x7C7C7C), unordered=unordered)
    return public, truth


# ---------------------------------------------------------------------------
# Negative controls
# ---------------------------------------------------------------------------

def generate_period2(seed: int, N: int = 4, layers: int = 11, unordered: bool = True):
    events: List[dict] = []
    hidden_site: List[int] = []
    uid = 0
    for site in range(N):
        prev = None
        for t in range(layers):
            lbl = t % 2
            preds = [] if prev is None else [prev]
            events.append({"uid": uid, "label": lbl, "preds": preds})
            hidden_site.append(site)
            prev = uid
            uid += 1
    arrow = _unordered_arrow(events)
    arrow_ordered = arrow  # single predecessor: order irrelevant
    truth = _truth_base("control_period2", "period2_toggle", seed, "control", events,
                        1, False, "0+1", arrow, arrow_ordered, False, 1)
    public = _serialize_public(events, random.Random(seed ^ 0x111111), unordered=unordered)
    return public, truth


def generate_duplication(seed: int, depth: int = 5, unordered: bool = True):
    events: List[dict] = []
    hidden_site: List[int] = []
    uid = 0
    frontier = [(uid, 0)]
    events.append({"uid": uid, "label": 1, "preds": []})
    hidden_site.append(0)
    uid += 1
    for level in range(depth):
        next_frontier = []
        for parent, _ in frontier:
            for _child in range(2):
                events.append({"uid": uid, "label": 1, "preds": [parent]})
                hidden_site.append(level + 1)
                next_frontier.append((uid, level + 1))
                uid += 1
        frontier = next_frontier
    arrow = _unordered_arrow(events)
    truth = _truth_base("control_duplication", "copy_tree", seed, "control", events,
                        1, False, "branching", arrow, arrow, False, 1)
    public = _serialize_public(events, random.Random(seed ^ 0x222222), unordered=unordered)
    return public, truth


def generate_noise(seed: int, n: int = 64, edge_prob: float = 0.08, unordered: bool = True):
    rng = random.Random(seed)
    events: List[dict] = []
    hidden_site: List[int] = []
    for v in range(n):
        if v == 0:
            preds: List[int] = []
        else:
            pool = [u for u in range(v) if rng.random() < edge_prob]
            rng.shuffle(pool)
            preds = pool[:3]
            rng.shuffle(preds)
        events.append({"uid": v, "label": rng.randrange(2), "preds": preds})
        hidden_site.append(v % 8)
    arrow = _unordered_arrow(events)
    truth = _truth_base("control_noise", "iid_noise", seed, "control", events,
                        0, False, "none", "none", "none", False, 3)
    public = _serialize_public(events, random.Random(seed ^ 0x333333), unordered=unordered)
    return public, truth


# ---------------------------------------------------------------------------
# introspection helpers (used by blinding tests)
# ---------------------------------------------------------------------------

def public_keys(public: dict) -> set:
    keys = set(public.keys())
    for e in public.get("events", []):
        keys |= set(e.keys())
    return keys


def contains_forbidden_public_metadata(public: dict) -> bool:
    if set(public.keys()) - {"format", "events"}:
        return True
    for e in public.get("events", []):
        if set(e.keys()) - {"id", "label", "preds"}:
            return True
        if any(isinstance(p, str) for p in e["preds"]):
            return True
        if e["label"] not in (0, 1):
            return True
    return False


def known_rule_tokens() -> List[str]:
    tokens = []
    for _f, name in CA_RULES.values():
        tokens.append(name)
    for _f, name in ASYNC_SPECS.values():
        tokens.append(name)
    for _f, name in CONSTRAINT_SPECS.values():
        tokens.append(name)
    tokens += ["swap_pairs", "async_swap_pairs", "period2_toggle", "copy_tree", "iid_noise"]
    return sorted(set(tokens))
