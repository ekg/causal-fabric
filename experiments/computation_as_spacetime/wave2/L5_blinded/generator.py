"""Generator for the L5 blinded generation-reconstruction-evaluation experiment.

Generates small causal fabrics from three local rule families (elementary CA,
asynchronous local rewriting, constraint-network propagation) and three
negative controls (period-2 persistence, pure duplication, random noise).

The generator is the only module that knows the hidden family, rule,
coordinates/timestamps, initial conditions and ground-truth targets.  Its
public output is deliberately minimal and unlabelled:

    {"format": "unlabelled_local_fabric_v1",
     "events": [{"id": int, "label": 0|1, "preds": [int, ...]}, ...]}

`preds` is the ordered local input interface of an event (no global
coordinate, rank or timestamp).  Event ids are randomly permuted.  Nothing
else is serialized.  Ground truth is returned separately and never included
in the public fabric.
"""

from __future__ import annotations

import itertools
import random
from typing import Callable, Dict, List, Tuple

PUBLIC_FORMAT = "unlabelled_local_fabric_v1"
FORBIDDEN_PUBLIC_KEYS = {
    "family",
    "rule",
    "seed",
    "truth",
    "ground_truth",
    "effective_arity",
    "object_present",
    "dimension",
    "arrow",
    "coordinate",
    "timestamp",
    "rank",
}


# ---------------------------------------------------------------------------
# basic helpers
# ---------------------------------------------------------------------------

def essential_arity(func: Callable[..., int], arity: int) -> int:
    """Number of input positions on which `func` essentially depends."""
    essential = 0
    for i in range(arity):
        essential_i = False
        for bits in itertools.product((0, 1), repeat=arity):
            flipped = list(bits)
            flipped[i] ^= 1
            if func(*bits) != func(*flipped):
                essential_i = True
                break
        essential += int(essential_i)
    return essential


def eca_bit(rule: int, left: int, center: int, right: int) -> int:
    """Wolfram elementary CA rule table bit for neighbourhood (left, center, right)."""
    index = (left << 2) | (center << 1) | right
    return (rule >> index) & 1


def _rel_offset(site_a: int, site_b: int, size: int) -> int:
    """Signed cyclic offset from site_a to site_b, in [-size//2, size//2]."""
    d = (site_b - site_a) % size
    if d > size // 2:
        d -= size
    return d


def _role_aware_arrow(events: List[dict], hidden_site: List[int], ring_size: int) -> str:
    """Ground-truth arrow identifiability on the realized orbit.

    Forward: group events by the ordered tuple of predecessor labels (the true
    local port order).  Reverse: group events by the ordered tuple of successor
    labels, ordering successors by hidden (relative site, input slot) roles.
    'ambiguous' iff both directions admit a single-valued local read-out,
    'directional' iff only the forward direction does, 'reversed' iff only the
    reverse direction does, 'none' iff neither does.
    """
    label = {e["uid"]: e["label"] for e in events}

    fwd_groups: Dict[Tuple[int, ...], set] = {}
    for e in events:
        if not e["preds"]:
            continue
        key = tuple(label[p] for p in e["preds"])
        fwd_groups.setdefault(key, set()).add(e["label"])
    fwd_ok = all(len(v) == 1 for v in fwd_groups.values()) and bool(fwd_groups)

    # build successor edges with hidden ordering keys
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
    """Anonymize ids and emit only the unlabelled local fabric."""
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


def _truth_base(family: str, rule: str, seed: int, events: List[dict],
                arity: int, obj: bool, dim: str, arrow: str) -> dict:
    return {
        "family": family,
        "rule": rule,
        "seed": seed,
        "n_events": len(events),
        "effective_arity": int(arity),
        "object_present": bool(obj),
        "dimension": dim,
        "arrow": arrow,
    }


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


def generate_ca(rule: int, seed: int, localized: bool, N: int = 8, T: int = 5) -> Tuple[dict, dict]:
    func, rule_name = CA_RULES[rule]
    rng = random.Random(seed)
    # state[t][i]
    state = [[0] * N for _ in range(T + 1)]
    if localized:
        state[0][0] = 1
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
                # ordered local interface: left, center, right
                preds = [uid_of[(t - 1, (i - 1) % N)],
                         uid_of[(t - 1, i)],
                         uid_of[(t - 1, (i + 1) % N)]]
            events.append({"uid": u, "label": state[t][i], "preds": preds})
            hidden_site.append(i)

    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    # localized-object ground truth: seeded localized defect persists locally
    nonbg_events = sum(1 for e in events if e["label"] != 0)
    nonbg_final = sum(1 for x in state[T] if x != 0)
    if localized and T >= 1:
        obj = (0 < nonbg_final < N) and (nonbg_events >= 2) and (nonbg_events / len(events) <= 0.45)
    else:
        obj = False
    truth = _truth_base("ca", rule_name, seed, events, arity, obj, "1+1", arrow)

    # serialization uses an independent RNG stream so labels/ids cannot leak seed mapping
    ser_rng = random.Random(seed ^ 0x5A5A5A)
    public = _serialize_public(events, ser_rng)
    return public, truth


# ---------------------------------------------------------------------------
# Family 2: asynchronous local rewriting
# ---------------------------------------------------------------------------

ASYNC_SPECS = {
    # every asynchronous rewrite event exposes the full radius-1 syntactic window
    # (left, center, right); the rule may ignore slots (effective vs syntactic).
    "set1": (lambda l, c, r: 1, "async_set1"),
    "toggle": (lambda l, c, r: 1 - c, "async_toggle"),
    "xor_pair": (lambda l, c, r: l ^ c, "async_xor_pair"),
    "and_pair": (lambda l, c, r: l & c, "async_and_pair"),
    "maj3": (lambda l, c, r: 1 if (l + c + r) >= 2 else 0, "async_maj3"),
    "xor3": (lambda l, c, r: l ^ c ^ r, "async_xor3"),
}


def generate_async(rule: str, seed: int, localized: bool, N: int = 8, steps: int = 32) -> Tuple[dict, dict]:
    func, rule_name = ASYNC_SPECS[rule]
    rng = random.Random(seed)
    state = [0] * N
    if localized:
        state[0] = 1
        state[1 % N] = 1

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
        # syntactic interface always exposes the full radius-1 window; the rule may ignore slots
        preds = [latest[s] for s in read_sites]
        vals = [state[s] for s in read_sites]
        new_val = int(func(*vals))
        events.append({"uid": uid, "label": new_val, "preds": preds})
        hidden_site.append(site)
        latest[site] = uid
        state[site] = new_val
        uid += 1

    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    nonbg_events = sum(1 for e in events if e["label"] != 0)
    nonbg_final = sum(1 for x in state if x != 0)
    if localized:
        obj = (0 < nonbg_final < N) and (nonbg_events >= 2) and (nonbg_events / len(events) <= 0.45)
    else:
        obj = False
    truth = _truth_base("async_rewrite", rule_name, seed, events, arity, obj, "1+1", arrow)
    ser_rng = random.Random(seed ^ 0xA5A5A5)
    public = _serialize_public(events, ser_rng)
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


def generate_constraint(rule: str, seed: int, localized: bool, N: int = 8, steps: int = 32) -> Tuple[dict, dict]:
    func, rule_name = CONSTRAINT_SPECS[rule]
    rng = random.Random(seed)
    state = [0] * N
    if localized:
        state[0] = 1
        state[1 % N] = 1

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
        left, center, right = (site - 1) % N, site, (site + 1) % N
        # full 3-slot syntactic scope is exposed for every propagation event
        preds = [latest[left], latest[center], latest[right]]
        vals = (state[left], state[center], state[right])
        new_val = int(func(*vals))
        events.append({"uid": uid, "label": new_val, "preds": preds})
        hidden_site.append(site)
        latest[site] = uid
        state[site] = new_val
        uid += 1

    arity = essential_arity(func, 3)
    arrow = _role_aware_arrow(events, hidden_site, N)
    nonbg_events = sum(1 for e in events if e["label"] != 0)
    nonbg_final = sum(1 for x in state if x != 0)
    if localized:
        obj = (0 < nonbg_final < N) and (nonbg_events >= 2) and (nonbg_events / len(events) <= 0.45)
    else:
        obj = False
    truth = _truth_base("constraint_network", rule_name, seed, events, arity, obj, "1+1", arrow)
    ser_rng = random.Random(seed ^ 0x3C3C3C)
    public = _serialize_public(events, ser_rng)
    return public, truth


# ---------------------------------------------------------------------------
# Negative controls
# ---------------------------------------------------------------------------

def generate_period2(seed: int, N: int = 4, layers: int = 9) -> Tuple[dict, dict]:
    """N disconnected 0/1 chains, each alternating with period 2 (no spatial coupling)."""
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
    truth = _truth_base("control_period2", "period2_toggle", seed, events,
                        1, False, "0+1", arrow)
    public = _serialize_public(events, random.Random(seed ^ 0x111111))
    return public, truth


def generate_duplication(seed: int, depth: int = 5) -> Tuple[dict, dict]:
    """Binary copy tree: every internal node spawns two children with the same label."""
    events: List[dict] = []
    hidden_site: List[int] = []
    uid = 0
    frontier = [(uid, 0)]  # (uid, level)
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
    truth = _truth_base("control_duplication", "copy_tree", seed, events,
                        1, False, "branching", arrow)
    public = _serialize_public(events, random.Random(seed ^ 0x222222))
    return public, truth


def generate_noise(seed: int, n: int = 48, edge_prob: float = 0.08) -> Tuple[dict, dict]:
    """Random independent labels on a random DAG (no deterministic local rule)."""
    rng = random.Random(seed)
    events: List[dict] = []
    hidden_site: List[int] = []
    for v in range(n):
        if v == 0:
            preds: List[int] = []
        else:
            # each earlier event is a candidate parent with probability edge_prob;
            # keep at most 3 syntactic slots so the observer's slot masks apply
            pool = [u for u in range(v) if rng.random() < edge_prob]
            rng.shuffle(pool)
            preds = pool[:3]
            rng.shuffle(preds)  # arbitrary local interface order
        events.append({"uid": v, "label": rng.randrange(2), "preds": preds})
        hidden_site.append(v % 8)
    # Mechanism has no deterministic local rule: arrow ground truth is 'none'.
    truth = _truth_base("control_noise", "iid_noise", seed, events,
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
    return False
