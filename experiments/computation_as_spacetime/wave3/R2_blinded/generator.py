"""Generator for the Wave-3 R2 blinded reconstruction experiment.

Extends the Wave-2 L5 generator without changing the public schema: an
unlabelled local fabric is serialized as

    {"format": "unlabelled_local_fabric_v1",
     "events": [{"id": int, "label": 0|1, "preds": [int, ...]}, ...]}

Event ids are randomly permuted; `preds` is the ordered local input interface.
No family, rule, seed, coordinate, timestamp, orbit, rank or truth field is
written to the public object.

New relative to L5:
  * larger fabrics (N=12, T=7 / 64 asynchronous steps);
  * four initial-condition orbits: uniform, single defect, two defects, sparse;
  * an orbit-consistency diagnostic (which rule-level essential arities are
    consistent with the realized local transitions);
  * reversible pair-swap fabrics and asynchronous pair-swap fabrics;
  * reversed-presentation fabrics for arrow-identifiability controls;
  * larger/more held-out controls (period-2, duplication, noise).
"""

from __future__ import annotations

import itertools
import random
from typing import Callable, Dict, List, Tuple

PUBLIC_FORMAT = "unlabelled_local_fabric_v1"
ORBITS = ("uniform", "single", "two", "sparse")
FORBIDDEN_PUBLIC_KEYS = {
    "family", "rule", "seed", "truth", "ground_truth", "effective_arity",
    "object_present", "dimension", "arrow", "coordinate", "timestamp",
    "rank", "orbit", "identifiable", "consistent_rule_arities",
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


def _table_arity_lookup(scope: int) -> List[int]:
    out = []
    for table in range(1 << (1 << scope)):
        if scope == 2:
            def f(a, b, t=table):
                return (t >> ((a << 1) | b)) & 1
        else:
            def f(a, b, c, t=table):
                return (t >> ((a << 2) | (b << 1) | c)) & 1
        out.append(essential_arity(f, scope))
    return out


_TABLE_ARITY = {2: _table_arity_lookup(2), 3: _table_arity_lookup(3)}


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
    if orbit == "sparse":
        state = [1 if rng.random() < 0.25 else 0 for _ in range(n)]
        if sum(state) == 0:
            state[0] = 1
        if sum(state) == n:
            state[0] = 0
        return state
    raise ValueError(f"unknown orbit {orbit!r}")


def _role_aware_arrow(events: List[dict], hidden_site: List[int], ring_size: int) -> str:
    """Ground-truth arrow identifiability on the realized orbit (unchanged from L5)."""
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


def _serialize_public(events: List[dict], rng: random.Random) -> dict:
    uids = [e["uid"] for e in events]
    shuffled = uids[:]
    rng.shuffle(shuffled)
    mapping = {uid: new_id for new_id, uid in enumerate(shuffled)}
    public_events = []
    for e in sorted(events, key=lambda x: mapping[x["uid"]]):
        public_events.append({
            "id": mapping[e["uid"]],
            "label": int(e["label"]),
            "preds": [mapping[p] for p in e["preds"]],
        })
    return {"format": PUBLIC_FORMAT, "events": public_events}


def _orbit_consistency(events: List[dict], scope: int = 3) -> dict:
    """Exact set of rule-level essential arities consistent with realized transitions.

    Enumerates all Boolean functions on `scope` ordered ports.  If realized
    transitions conflict (should not happen for deterministic generators),
    returns an empty list.  This is a generator-side/analysis diagnostic: it
    uses the supplied ordered port interface and realized event labels only.
    """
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
        return {
            "consistent_rule_arities": [],
            "n_observed_tuples": len(observed),
            "n_transitions": n_trans,
            "n_possible_tuples": 1 << scope,
            "conflicting_transitions": conflicts,
        }
    arities = set()
    for table, ar in zip(range(1 << (1 << scope)), _TABLE_ARITY[scope]):
        ok = True
        for bits, out in observed.items():
            if scope == 2:
                pred = (table >> ((bits[0] << 1) | bits[1])) & 1
            else:
                pred = (table >> ((bits[0] << 2) | (bits[1] << 1) | bits[2])) & 1
            if pred != out:
                ok = False
                break
        if ok:
            arities.add(ar)
    return {
        "consistent_rule_arities": sorted(arities),
        "n_observed_tuples": len(observed),
        "n_transitions": n_trans,
        "n_possible_tuples": 1 << scope,
        "conflicting_transitions": 0,
    }


def _truth_base(family: str, rule: str, seed: int, orbit: str, events: List[dict],
                arity: int, obj: bool, dim: str, arrow: str,
                extra: dict | None = None) -> dict:
    out = {
        "family": family,
        "rule": rule,
        "seed": seed,
        "orbit": orbit,
        "n_events": len(events),
        "effective_arity": None if arity is None else int(arity),
        "object_present": bool(obj),
        "dimension": dim,
        "arrow": arrow,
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
# Family 1: elementary cellular automaton (synchronous spacetime fabric)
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


def generate_ca(rule: int, seed: int, orbit: str = "single", N: int = 12, T: int = 7):
    events, hidden_site, final_state, rule_name, func = _ca_internal(rule, seed, orbit, N, T)
    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    consistency = _orbit_consistency(events, 3)
    extra = {
        "localized": orbit != "uniform",
        "orbit_identifiable": consistency["consistent_rule_arities"] == [arity],
        "orbit_consistency": consistency,
    }
    truth = _truth_base("ca", rule_name, seed, orbit, events, arity, obj, "1+1", arrow, extra)
    public = _serialize_public(events, random.Random(seed ^ 0x5A5A5A))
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


def generate_async(rule: str, seed: int, orbit: str = "single", N: int = 12, steps: int = 64):
    func, rule_name = ASYNC_SPECS[rule]
    events, hidden_site, final_state = _async_events(func, seed, orbit, N, steps)
    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    consistency = _orbit_consistency(events, 3)
    extra = {
        "localized": orbit != "uniform",
        "orbit_identifiable": consistency["consistent_rule_arities"] == [arity],
        "orbit_consistency": consistency,
    }
    truth = _truth_base("async_rewrite", rule_name, seed, orbit, events, arity, obj, "1+1", arrow, extra)
    public = _serialize_public(events, random.Random(seed ^ 0xA5A5A5))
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


def generate_constraint(rule: str, seed: int, orbit: str = "single", N: int = 12, steps: int = 64):
    func, rule_name = CONSTRAINT_SPECS[rule]
    events, hidden_site, final_state = _async_events(func, seed, orbit, N, steps)
    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, final_state, N)
    consistency = _orbit_consistency(events, 3)
    extra = {
        "localized": orbit != "uniform",
        "orbit_identifiable": consistency["consistent_rule_arities"] == [arity],
        "orbit_consistency": consistency,
    }
    truth = _truth_base("constraint_network", rule_name, seed, orbit, events, arity, obj, "1+1", arrow, extra)
    public = _serialize_public(events, random.Random(seed ^ 0x3C3C3C))
    return public, truth


# ---------------------------------------------------------------------------
# Reversing tasks
# ---------------------------------------------------------------------------

def generate_reversible_pairs(seed: int, orbit: str = "single", N: int = 12, T: int = 7):
    """Synchronous reversible block swap of adjacent pairs (N even).

    Each non-initial event reads both sites of its pair in the order
    (self_old, partner_old) and outputs the partner's old label: effective
    arity 1 (projection onto slot 1).  Because both new events of a pair read
    both old events, the reverse local read-out is also deterministic.
    """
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
    arrow = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, state[T], N)
    consistency = _orbit_consistency(events, 2)
    extra = {
        "localized": orbit != "uniform",
        "orbit_identifiable": consistency["consistent_rule_arities"] == [arity],
        "orbit_consistency": consistency,
    }
    truth = _truth_base("ca_reversible", "swap_pairs", seed, orbit, events, arity, obj, "1+1", arrow, extra)
    public = _serialize_public(events, random.Random(seed ^ 0x6B6B6B))
    return public, truth


def generate_async_swap(seed: int, orbit: str = "single", N: int = 12, steps: int = 64):
    """Asynchronous adjacent-pair swap with conserved token count.

    At each step a random adjacent pair is refreshed; both new site events read
    the two previous site events and each outputs the other slot (effective
    arity 1).  The schedule is asynchronous and the local mapping is invertible
    on the pair, so this is an asynchronous/reversing test family.
    """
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
        # New event at i reads (old i, old j) and outputs old j (slot 1).
        events.append({"uid": uid, "label": vj, "preds": [pi, pj]})
        hidden_site.append(i)
        uid_i = uid
        uid += 1
        # New event at j reads (old j, old i) and outputs old i (slot 1).
        events.append({"uid": uid, "label": vi, "preds": [pj, pi]})
        hidden_site.append(j)
        uid_j = uid
        uid += 1
        latest[i], latest[j] = uid_i, uid_j
        state[i], state[j] = vj, vi
    func = lambda a, b: b
    arity = essential_arity(func, 2)
    arrow = _role_aware_arrow(events, hidden_site, N)
    obj = _object_truth(orbit, events, state, N)
    consistency = _orbit_consistency(events, 2)
    extra = {
        "localized": orbit != "uniform",
        "orbit_identifiable": consistency["consistent_rule_arities"] == [arity],
        "orbit_consistency": consistency,
    }
    truth = _truth_base("async_swap", "async_swap_pairs", seed, orbit, events, arity, obj, "1+1", arrow, extra)
    public = _serialize_public(events, random.Random(seed ^ 0x7C7C7C))
    return public, truth


def _reverse_events(events: List[dict], hidden_site: List[int]):
    succ: Dict[int, List[Tuple[int, int]]] = {e["uid"]: [] for e in events}
    for e in events:
        for slot, p in enumerate(e["preds"]):
            succ[p].append((e["uid"], slot))
    reversed_events = []
    for e in events:
        outs = sorted(succ[e["uid"]], key=lambda us: (hidden_site[us[0]], us[1], us[0]))
        reversed_events.append({
            "uid": e["uid"],
            "label": e["label"],
            "preds": [u for u, _slot in outs],
        })
    return reversed_events


def generate_reversed_presentation(rule: int, seed: int, orbit: str = "single",
                                   N: int = 12, T: int = 7):
    """CA fabric with every causal edge reversed and port order role-sorted.

    The truth target is arrow identifiability computed on the reversed event
    graph itself.  This is a reversing-presentation control, reported
    separately from the core structured aggregate.
    """
    events, hidden_site, _final_state, rule_name, _func = _ca_internal(rule, seed, orbit, N, T)
    orig_arrow = _role_aware_arrow(events, hidden_site, N)
    rev_events = _reverse_events(events, hidden_site)
    rev_arrow = _role_aware_arrow(rev_events, hidden_site, N)
    truth = _truth_base(
        "reversed_presentation", rule_name + "_reversed", seed, orbit, rev_events,
        arity=None, obj=False, dim="none", arrow=rev_arrow,
        extra={"original_arrow": orig_arrow, "localized": orbit != "uniform"},
    )
    public = _serialize_public(rev_events, random.Random(seed ^ 0x8D8D8D))
    return public, truth


# ---------------------------------------------------------------------------
# Negative controls
# ---------------------------------------------------------------------------

def generate_period2(seed: int, N: int = 4, layers: int = 11):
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
    arrow = _role_aware_arrow(events, hidden_site, max(N, 2))
    truth = _truth_base("control_period2", "period2_toggle", seed, "control", events,
                        1, False, "0+1", arrow)
    public = _serialize_public(events, random.Random(seed ^ 0x111111))
    return public, truth


def generate_duplication(seed: int, depth: int = 5):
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
    arrow = _role_aware_arrow(events, hidden_site, 2 * depth + 1)
    truth = _truth_base("control_duplication", "copy_tree", seed, "control", events,
                        1, False, "branching", arrow)
    public = _serialize_public(events, random.Random(seed ^ 0x222222))
    return public, truth


def generate_noise(seed: int, n: int = 64, edge_prob: float = 0.08):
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
    truth = _truth_base("control_noise", "iid_noise", seed, "control", events,
                        0, False, "none", "none")
    public = _serialize_public(events, random.Random(seed ^ 0x333333))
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
