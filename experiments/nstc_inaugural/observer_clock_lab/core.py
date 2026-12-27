"""Exact finite asynchronous event systems and operational observer clocks.

No global clock, tick, coordinate, or metric is primitive.  A system is a
finite set of site-local commitment chains plus explicit cross-site signal
edges.  Causal order is the transitive closure of those two relations.
All arithmetic is integer/Fraction arithmetic.  Enumeration orders are
computational devices only; they are not physical time.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
import hashlib
import json

KINDS = ("L", "S", "R", "B")  # local, send, receive, both(relay)


@dataclass(frozen=True)
class EventSystem:
    """Finite closed asynchronous event system.

    labels are flat site-major strings: kind in L/S/R/B plus payload 0/1.
    messages are (source_event, target_event) global integer ids.
    """

    name: str
    lengths: tuple[int, ...]
    labels: tuple[str, ...]
    messages: tuple[tuple[int, int], ...] = ()n
    def __post_init__(self):
        if not self.name:
            raise ValueError("name required")
        if not self.lengths or any(n <= 0 for n in self.lengths):
            raise ValueError("lengths must be positive")
        n = sum(self.lengths)
        if len(self.labels) != n:
            raise ValueError("label count mismatch")
        for lab in self.labels:
            if len(lab) != 2 or lab[0] not in KINDS or lab[1] not in "01":
                raise ValueError(f"bad label {lab!r}")
        starts = []
        total = 0
        for n_s in self.lengths:
            starts.append(total)
            total += n_s
        object.__setattr__(self, "starts", tuple(starts))
        object.__setattr__(self, "n", n)
        msgs = tuple(sorted(self.messages))
        if len(set(msgs)) != len(msgs):
            raise ValueError("duplicate message")
        object.__setattr__(self, "messages", msgs)
        for a, b in msgs:
            if not (0 <= a < n and 0 <= b < n):
                raise ValueError("message endpoint out of range")
            if a == b:
                raise ValueError("self message")
            if self.site(a) == self.site(b):
                raise ValueError("same-site message")
            if self.labels[a][0] not in "SB":
                raise ValueError("message source is not send-capable")
            if self.labels[b][0] not in "RB":
                raise ValueError("message target is not receive-capable")
        if self.has_cycle():
            raise ValueError("causal cycle")
        # Closed-system convention: every send/receive-capable event is used.
        out_deg = {e: 0 for e in range(n)}
        in_deg = {e: 0 for e in range(n)}
        for a, b in msgs:
            out_deg[a] += 1
            in_deg[b] += 1
        for e, lab in enumerate(self.labels):
            k = lab[0]
            if k in "SB" and out_deg[e] < 1:
                raise ValueError(f"open send at {e}")
            if k in "RB" and in_deg[e] < 1:
                raise ValueError(f"open receive at {e}")
            if k == "L" and (out_deg[e] or in_deg[e]):
                raise ValueError(f"local event {e} has message")

    def site(self, e: int) -> int:
        for s in range(len(self.lengths) - 1, -1, -1):
            if e >= self.starts[s]:
                return s
        raise IndexError(e)

    def index(self, e: int) -> int:
        return e - self.starts[self.site(e)]

    def event(self, s: int, i: int) -> int:
        if not (0 <= s < len(self.lengths) and 0 <= i < self.lengths[s]):
            raise IndexError((s, i))
        return self.starts[s] + i

    def local_pred(self, e: int):
        i = self.index(e)
        return e - 1 if i else None

    def local_succ(self, e: int):
        i = self.index(e)
        return e + 1 if i + 1 < self.lengths[self.site(e)] else None

    def msg_srcs(self, e: int):
        return tuple(a for a, b in self.messages if b == e)

    def msg_dsts(self, e: int):
        return tuple(b for a, b in self.messages if a == e)

    def direct_preds(self, e: int):
        p = self.msg_srcs(e)
        lp = self.local_pred(e)
        return ((lp,) if lp is not None else ()) + p

    def has_cycle(self) -> bool:
        adj = [[] for _ in range(self.n)]
        indeg = [0] * self.n
        for s in range(len(self.lengths)):
            for i in range(self.lengths[s] - 1):
                a, b = self.event(s, i), self.event(s, i + 1)
                adj[a].append(b)
                indeg[b] += 1
        for a, b in self.messages:
            adj[a].append(b)
            indeg[b] += 1
        stack = [e for e in range(self.n) if indeg[e] == 0]
        seen = 0
        while stack:
            a = stack.pop()
            seen += 1
            for b in adj[a]:
                indeg[b] -= 1
                if indeg[b] == 0:
                    stack.append(b)
        return seen != self.n

    def code(self) -> str:
        lens = ",".join(map(str, self.lengths))
        labs = "".join(self.labels)
        msgs = ",".join(f"{a}>{b}" for a, b in self.messages)
        return f"{lens}|{labs}|{msgs}"

    @staticmethod
    def parse(code: str, name: str = "parsed") -> "EventSystem":
        lens_s, labs_s, msgs_s = code.split("|")
        lengths = tuple(int(x) for x in lens_s.split(","))
        labels = tuple(labs_s[i:i + 2] for i in range(0, len(labs_s), 2))
        messages = []
        if msgs_s:
            for item in msgs_s.split(","):
                a, b = item.split(">")
                messages.append((int(a), int(b)))
        return EventSystem(name, lengths, labels, tuple(messages))


@lru_cache(maxsize=None)
def closure(sys: EventSystem):
    """Strict causal future as bitsets (independent of any clock)."""
    reach = [0] * sys.n
    for s in range(len(sys.lengths)):
        for i in range(sys.lengths[s] - 1):
            reach[sys.event(s, i)] |= 1 << sys.event(s, i + 1)
    for a, b in sys.messages:
        reach[a] |= 1 << b
    for k in range(sys.n):
        bit = 1 << k
        rk = reach[k]
        for i in range(sys.n):
            if reach[i] & bit:
                reach[i] |= rk
    return tuple(reach)


def leq(sys: EventSystem, a: int, b: int) -> bool:
    return a == b or bool((closure(sys)[a] >> b) & 1)


def lt(sys: EventSystem, a: int, b: int) -> bool:
    return a != b and leq(sys, a, b)


def past_mask(sys: EventSystem, e: int, include_self: bool = False) -> int:
    mask = 0
    for f in range(sys.n):
        if leq(sys, f, e) and (include_self or f != e):
            mask |= 1 << f
    return mask


def past_events(sys: EventSystem, e: int, include_self: bool = False):
    m = past_mask(sys, e, include_self)
    return tuple(f for f in range(sys.n) if (m >> f) & 1)


def topo_order(sys: EventSystem):
    indeg = [len(sys.direct_preds(e)) for e in range(sys.n)]
    succ = [[] for _ in range(sys.n)]
    for e in range(sys.n):
        for p in sys.direct_preds(e):
            succ[p].append(e)
    stack = sorted(e for e in range(sys.n) if indeg[e] == 0)
    out = []
    while stack:
        a = stack.pop(0)
        out.append(a)
        for b in succ[a]:
            indeg[b] -= 1
            if indeg[b] == 0:
                stack.append(b)
                stack.sort()
    assert len(out) == sys.n
    return tuple(out)


@lru_cache(maxsize=None)
def depths(sys: EventSystem):
    d = [0] * sys.n
    for e in topo_order(sys):
        ps = sys.direct_preds(e)
        if ps:
            d[e] = 1 + max(d[p] for p in ps)
    return tuple(d)


@lru_cache(maxsize=None)
def lamport(sys: EventSystem):
    val = [0] * sys.n
    for e in topo_order(sys):
        ps = sys.direct_preds(e)
        val[e] = 1 + max([0] + [val[p] for p in ps])
    return tuple(val)


@lru_cache(maxsize=None)
def vector_clock(sys: EventSystem):
    m = len(sys.lengths)
    vec = [None] * sys.n
    for e in topo_order(sys):
        v = [0] * m
        lp = sys.local_pred(e)
        if lp is not None:
            v = list(vec[lp])
        for p in sys.msg_srcs(e):
            pv = vec[p]
            for s in range(m):
                if pv[s] > v[s]:
                    v[s] = pv[s]
        v[sys.site(e)] += 1
        vec[e] = tuple(v)
    return tuple(vec)


def vec_leq(a, b):
    return all(x <= y for x, y in zip(a, b))


def vec_lt(a, b):
    return vec_leq(a, b) and a != b


@lru_cache(maxsize=None)
def consistent_cuts(sys: EventSystem):
    """All down-sets.  A cut is an asynchronous history, not a tick."""
    out = []
    for mask in range(1 << sys.n):
        ok = True
        for e in range(sys.n):
            if (mask >> e) & 1:
                for p in sys.direct_preds(e):
                    if not ((mask >> p) & 1):
                        ok = False
                        break
            if not ok:
                break
        if ok:
            out.append(mask)
    return tuple(out)


def cut_events(mask: int):
    return tuple(e for e in range(mask.bit_length()) if (mask >> e) & 1)


def frontier(sys: EventSystem, mask: int):
    ev = cut_events(mask)
    return tuple(e for e in ev if not any(lt(sys, e, f) for f in ev))


@lru_cache(maxsize=None)
def linear_extensions(sys: EventSystem) -> int:
    cuts = set(consistent_cuts(sys))
    full = (1 << sys.n) - 1
    dp = {0: 1}
    for mask in range(full + 1):
        if mask not in cuts:
            continue
        ways = dp.get(mask, 0)
        if not ways:
            continue
        for e in range(sys.n):
            if (mask >> e) & 1:
                continue
            if all((mask >> p) & 1 for p in sys.direct_preds(e)):
                nxt = mask | (1 << e)
                dp[nxt] = dp.get(nxt, 0) + ways
    return dp.get(full, 0)


@lru_cache(maxsize=None)
def width(sys: EventSystem) -> int:
    """Exact width via minimum chain decomposition (Dilworth), small n."""
    # Maximum antichain by brute force; n <= 9 in the atlas.
    best = 1
    for r in range(sys.n, 0, -1):
        found = False
        for comb in combinations(range(sys.n), r):
            if all(not leq(sys, a, b) for a, b in permutations(comb, 2)):
                best = r
                found = True
                break
        if found:
            break
    return best


@lru_cache(maxsize=None)
def longest_distance(sys: EventSystem, a: int, b: int):
    """Longest directed path a -> b, or None if a not <= b."""
    if not leq(sys, a, b):
        return None
    if a == b:
        return 0
    dist = {a: 0}
    for e in topo_order(sys):
        if e == a or e not in dist:
            continue
        best = None
        for p in sys.direct_preds(e):
            if p in dist:
                cand = dist[p] + 1
                if best is None or cand > best:
                    best = cand
        if best is not None:
            dist[e] = best
    return dist.get(b)


def observer_past(sys: EventSystem, observers) -> int:
    mask = 0
    for o in observers:
        mask |= past_mask(sys, sys.event(o, sys.lengths[o] - 1), include_self=True)
    return mask


def invisible_events(sys: EventSystem, observers):
    vis = observer_past(sys, observers)
    return tuple(e for e in range(sys.n) if not ((vis >> e) & 1))


def first_seen(sys: EventSystem, observer: int):
    """First local pass index at which each event enters the observer's past."""
    out = []
    for e in range(sys.n):
        seen = None
        for k in range(sys.lengths[observer]):
            if leq(sys, e, sys.event(observer, k)):
                seen = k
                break
        out.append(seen)
    return tuple(out)


def knowledge_frontier(sys: EventSystem, observer: int):
    out = []
    for k in range(sys.lengths[observer]):
        o_e = sys.event(observer, k)
        mask = past_mask(sys, o_e, include_self=True)
        out.append(frontier(sys, mask))
    return tuple(out)


@lru_cache(maxsize=None)
def echo_estimates(sys: EventSystem, observer: int):
    """Passive Einstein-convention estimates (t1+t2)/2 for remote events.

    A bracket is a causal path o_i < b < o_k with the remote event b between
    two observer commitments.  Using such a path as a probe/echo is an
    additional protocol assumption, not a consequence of causal order.
    """
    out = []
    for b in range(sys.n):
        if sys.site(b) == observer:
            out.append(tuple())
            continue
        vals = set()
        for i in range(sys.lengths[observer]):
            a = sys.event(observer, i)
            if not lt(sys, a, b):
                continue
            for k in range(i + 1, sys.lengths[observer]):
                c = sys.event(observer, k)
                if lt(sys, b, c):
                    vals.add(Fraction(i + k, 2))
        out.append(tuple(sorted(vals)))
    return tuple(out)


FEATURES = (
    "src_site", "src_pass", "src_label", "lamport", "depth", "vector",
    "past_sites", "past_labels", "past_order", "past_events", "frontier",
)

PROTOCOLS = {
    "labels": (),
    "src_site": ("src_site",),
    "src_site_pass": ("src_site", "src_pass"),
    "src_full": ("src_site", "src_pass", "src_label"),
    "lamport": ("lamport",),
    "depth": ("depth",),
    "vector": ("vector",),
    "past_events": ("past_events",),
    "past_order": ("past_order",),
    "all_passive": FEATURES,
}


@lru_cache(maxsize=None)
def _past_order(sys: EventSystem, e: int):
    ps = past_events(sys, e)
    return tuple((a, b) for a in ps for b in ps if a < b and leq(sys, a, b))


@lru_cache(maxsize=None)
def _feature_value(sys: EventSystem, e: int, feature: str):
    if feature == "src_site":
        return tuple(sys.site(p) for p in sys.msg_srcs(e))
    if feature == "src_pass":
        return tuple(sys.index(p) for p in sys.msg_srcs(e))
    if feature == "src_label":
        return tuple(sys.labels[p] for p in sys.msg_srcs(e))
    if feature == "lamport":
        return lamport(sys)[e]
    if feature == "depth":
        return depths(sys)[e]
    if feature == "vector":
        return vector_clock(sys)[e]
    if feature == "past_sites":
        counts = [0] * len(sys.lengths)
        for p in past_events(sys, e):
            counts[sys.site(p)] += 1
        return tuple(counts)
    if feature == "past_labels":
        return tuple(sys.labels[p] for p in past_events(sys, e))
    if feature == "past_order":
        return _past_order(sys, e)
    if feature == "past_events":
        return past_events(sys, e)
    if feature == "frontier":
        ps = past_events(sys, e)
        return tuple(a for a in ps if not any(lt(sys, a, b) for b in ps))
    raise KeyError(feature)


def observer_view(sys: EventSystem, observer: int, features=()):
    feats = tuple(f for f in FEATURES if f in set(features))
    records = []
    for k in range(sys.lengths[observer]):
        e = sys.event(observer, k)
        rec = [sys.labels[e]]
        for f in feats:
            rec.append(_feature_value(sys, e, f))
        records.append(tuple(rec))
    return tuple(records)


def signature(sys: EventSystem, observers, features=()):
    return tuple((o, observer_view(sys, o, features)) for o in observers)


def observer_partition(sys: EventSystem, observers, features=()):
    groups = {}
    for o in observers:
        groups.setdefault(observer_view(sys, o, features), []).append(o)
    return tuple(sorted((tuple(v) for v in groups.values()), key=lambda x: x[0]))


def equivalence_classes(systems, observers, features=()):
    classes = {}
    for sys in systems:
        classes.setdefault(signature(sys, observers, features), []).append(sys)
    return tuple(sorted((tuple(v) for v in classes.values()), key=lambda v: v[0].code()))


def _feature_subsets(max_features=FEATURES):
    for r in range(len(max_features) + 1):
        for comb in combinations(max_features, r):
            yield comb


def distinguishing_feature_sets(a: EventSystem, b: EventSystem, observers,
                                base_features=(), limit=64):
    """All inclusion-minimal passive metadata sets separating a and b."""
    base = tuple(base_features)
    found = []
    for extra in _feature_subsets():
        feats = tuple(sorted(set(base) | set(extra)))
        if signature(a, observers, feats) != signature(b, observers, feats):
            if not any(set(f) <= set(extra) for f in found):
                found = [f for f in found if not set(extra) < set(f)]
                found.append(extra)
                if len(found) >= limit:
                    break
    return tuple(sorted(found, key=lambda x: (len(x), x)))


def class_min_feature_cardinality(systems, observers, base_features=()):
    """Minimum number of extra passive fields making the class discrete."""
    if len(systems) <= 1:
        return 0
    for extra in _feature_subsets():
        feats = tuple(sorted(set(base_features) | set(extra)))
        sigs = [signature(s, observers, feats) for s in systems]
        if len(set(sigs)) == len(systems):
            return len(extra)
    return None


def minimal_extra_observers(a: EventSystem, b: EventSystem, observers,
                            features=()):
    hidden = tuple(s for s in range(len(a.lengths)) if s not in observers)
    if len(a.lengths) != len(b.lengths):
        return tuple()
    out = []
    for r in range(len(hidden) + 1):
        for extra in combinations(hidden, r):
            obs = tuple(sorted(tuple(observers) + extra))
            if signature(a, obs, features) != signature(b, obs, features):
                out.append(extra)
        if out:
            break
    return tuple(out)


def horizon_at(sys: EventSystem, e: int):
    past = past_mask(sys, e)
    future = closure(sys)[e]
    return {
        "event": e,
        "past_count": past.bit_count(),
        "future_count": future.bit_count(),
        "elsewhere_count": sys.n - 1 - past.bit_count() - future.bit_count(),
        "past_is_observer_knowable": True,
    }


@dataclass(frozen=True)
class Calibration:
    """Explicit equal-rate representational convention (NOT foundational).

    t(e_{s,k}) = offset_s + rate_s*k, with rate_s in ticks per local pass,
    and every message has delay >= delay.  Offsets are gauge variables.
    """
    rates: tuple[Fraction, ...]
    delay: Fraction = Fraction(1)

    def scale(self):
        L = self.delay.denominator
        for r in self.rates:
            L = L * r.denominator // _gcd(L, r.denominator)
        return L


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def calibration_constraints(sys: EventSystem, cal: Calibration):
    if len(cal.rates) != len(sys.lengths):
        raise ValueError("rate count mismatch")
    L = cal.scale()
    R = tuple(int(r * L) for r in cal.rates)
    D = int(cal.delay * L)
    edges = []
    for a, b in sys.messages:
        sa, sb = sys.site(a), sys.site(b)
        w = D + R[sa] * sys.index(a) - R[sb] * sys.index(b)
        edges.append((sa, sb, w))
    return L, R, D, tuple(edges)


def _feasible_difference(n_vars, edges, extra=()):
    """Exact integer feasibility of x_v - x_u >= w.

    Uses a constant zero variable only when extra constraints mention it.
    Longest-path form; positive cycle means infeasible.
    """
    dist = [0] * n_vars
    all_edges = tuple(edges) + tuple(extra)
    for it in range(n_vars):
        changed = False
        for u, v, w in all_edges:
            cand = dist[u] + w
            if cand > dist[v]:
                if it == n_vars - 1:
                    return False, None
                dist[v] = cand
                changed = True
        if not changed:
            break
    return True, tuple(dist)


def calibration_feasible(sys: EventSystem, cal: Calibration):
    L, R, D, edges = calibration_constraints(sys, cal)
    return _feasible_difference(len(sys.lengths), edges)[0]


def calibration_offsets(sys: EventSystem, cal: Calibration):
    L, R, D, edges = calibration_constraints(sys, cal)
    ok, dist = _feasible_difference(len(sys.lengths), edges)
    if not ok:
        return None
    return tuple(Fraction(x, L) for x in dist)


def calibrated_time(sys: EventSystem, cal: Calibration, e: int):
    off = calibration_offsets(sys, cal)
    if off is None:
        return None
    return off[sys.site(e)] + cal.rates[sys.site(e)] * sys.index(e)


def calibrated_relation(sys: EventSystem, cal: Calibration, e: int, f: int):
    """Exact possible/necessary order of t(e), t(f) over all calibrations."""
    L, R, D, edges = calibration_constraints(sys, cal)
    n = len(sys.lengths)
    # constant-zero variable index n; gauge-free comparison of two event times.
    se, sf = sys.site(e), sys.site(f)
    const_e = R[se] * sys.index(e)
    const_f = R[sf] * sys.index(f)
    base_extra = ((n, n, 0),)
    # x_n = 0 via self bound; comparisons encoded as difference constraints.
    def query(kind):
        # kind: 'lt' t(e)<t(f); 'eq'; 'gt'
        extra = list(base_extra)
        if kind == "lt":
            # t(f)-t(e) >= 1/L  -> scaled integer difference >= 1
            extra.append((se, sf, const_e - const_f + 1))
        elif kind == "gt":
            extra.append((sf, se, const_f - const_e + 1))
        else:
            extra.append((se, sf, const_e - const_f))
            extra.append((sf, se, const_f - const_e))
        return _feasible_difference(n + 1, edges, extra)[0]
    return {"lt": query("lt"), "eq": query("eq"), "gt": query("gt")}


def flip_invisible_twin(sys: EventSystem, observers, event: int = None):
    inv = invisible_events(sys, observers)
    if not inv:
        return None
    e = inv[0] if event is None else event
    if e not in inv:
        raise ValueError("event is not invisible")
    labs = list(sys.labels)
    labs[e] = labs[e][0] + ("1" if labs[e][1] == "0" else "0")
    return EventSystem(sys.name + "_twin", sys.lengths, tuple(labs), sys.messages)


def enumerate_atlas(lengths, alphabet="LSR"):
    """Exhaustive closed one-message-per-S/R systems (no B, payload 0).

    Every R has exactly one incoming and every S exactly one outgoing.
    Same-site messages and causal cycles are rejected.  This is a declared
    small specialization, not the general model.
    """
    sites = len(lengths)
    events = [(s, i) for s in range(sites) for i in range(lengths[s])]
    idx = {e: k for k, e in enumerate(events)}
    n = len(events)
    local = []
    for s in range(sites):
        for i in range(lengths[s] - 1):
            local.append((idx[(s, i)], idx[(s, i + 1)]))
    systems = {}
    for types in product(alphabet, repeat=n):
        sends = [k for k, t in enumerate(types) if t == "S"]
        recvs = [k for k, t in enumerate(types) if t == "R"]
        if len(sends) != len(recvs):
            continue
        labels = tuple(t + "0" for t in types)
        for perm in permutations(recvs):
            edges = []
            ok = True
            for a, b in zip(sends, perm):
                if events[a][0] == events[b][0]:
                    ok = False
                    break
                edges.append((a, b))
            if not ok:
                continue
            try:
                sys = EventSystem("tmp", lengths, labels, tuple(edges))
            except ValueError:
                continue
            systems[sys.code()] = sys
    out = []
    for serial, code in enumerate(sorted(systems)):
        out.append(EventSystem(f"A{serial:04d}", lengths, systems[code].labels,
                               systems[code].messages))
    return tuple(out)


def digest_obj(obj) -> str:
    blob = json.dumps(obj, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()


def partition_digest(systems, observers, features=()):
    classes = equivalence_classes(systems, observers, features)
    payload = [[s.name for s in cls] for cls in classes]
    return digest_obj(payload), len(classes), max(map(len, classes))


def make_curated():
    C = []

    def add(name, lengths, labels, messages=()):
        C.append(EventSystem(name, tuple(lengths), tuple(labels), tuple(messages)))

    add("isolated_pair", (2, 2), ("L0", "L0", "L0", "L0"))
    add("one_way", (2, 2), ("S0", "L0", "R0", "L0"), ((0, 2),))
    add("handshake", (2, 2), ("S0", "R0", "R0", "S0"), ((0, 2), (3, 1)))
    add("concurrent_messages", (2, 2), ("S0", "R0", "S0", "R0"), ((0, 3), (2, 1)))
    add("nontransitive", (2, 1), ("L0", "L0", "L0"))
    add("direct_hidden", (1, 2, 1), ("S0", "L0", "L0", "R0"), ((0, 3),))
    add("relay_hidden", (1, 2, 1), ("S0", "R0", "S0", "R0"), ((0, 1), (2, 3)))
    add("broadcast", (1, 1, 1), ("S0", "R0", "R0"), ((0, 1), (0, 2)))
    add("multi_receive", (1, 1, 1), ("S0", "S0", "R0"), ((0, 2), (1, 2)))
    add("chain_relay", (1, 2, 1), ("S0", "R0", "S0", "R0"), ((0, 1), (2, 3)))
    add("chain_plain", (1, 2, 1), ("S0", "R0", "S0", "R0"), ((0, 1), (2, 3)))
    # Same causal order as chain_plain, but an explicit redundant signal.
    add("chain_redundant", (1, 2, 1), ("S0", "R0", "S0", "R0"),
        ((0, 1), (2, 3), (0, 3)))
    add("crossing_a", (3, 3),
        ("S0", "S0", "R0", "R0", "R0", "S0"),
        ((0, 3), (1, 4), (5, 2)))
    add("crossing_b", (3, 3),
        ("S0", "S0", "R0", "R0", "R0", "S0"),
        ((0, 4), (1, 3), (5, 2)))
    add("hidden_label_twin", (1, 2, 1), ("S0", "L0", "L1", "R0"), ((0, 3),))
    return tuple(C)


def system_summary(sys: EventSystem):
    return {
        "name": sys.name,
        "code": sys.code(),
        "sites": len(sys.lengths),
        "events": sys.n,
        "lengths": list(sys.lengths),
        "messages": [list(x) for x in sys.messages],
        "depth": max(depths(sys)),
        "width": width(sys),
        "cut_count": len(consistent_cuts(sys)),
        "linear_extensions": linear_extensions(sys),
        "lamport": list(lamport(sys)),
        "vector": [list(v) for v in vector_clock(sys)],
    }


def build_results():
    checks = []

    def check(cid, ok, detail=""):
        checks.append({"id": cid, "ok": bool(ok), "detail": detail})

    curated = make_curated()
    curated_data = [system_summary(s) for s in curated]
    check("curated-valid", True, f"{len(curated)} systems constructed")

    # Exhaustive small atlas: 16 + 34 + 204 systems.
    specs = [(2, 2), (3, 2), (2, 2, 2)]
    atlas = []
    for lengths in specs:
        atlas.extend(enumerate_atlas(lengths))
    atlas_by_spec = {str(lengths): [s for s in atlas if s.lengths == lengths]
                     for lengths in specs}

    # Clock laws over the whole atlas (exact exhaustive check).
    lamport_violations = []
    vector_violations = []
    for sys in atlas:
        L = lamport(sys)
        V = vector_clock(sys)
        for a in range(sys.n):
            for b in range(sys.n):
                if lt(sys, a, b) and not L[a] < L[b]:
                    lamport_violations.append((sys.name, a, b))
                if vec_lt(V[a], V[b]) != lt(sys, a, b):
                    vector_violations.append((sys.name, a, b))
    check("atlas-lamport-sound", not lamport_violations,
          f"checked {sum(s.n * s.n for s in atlas)} ordered pairs")
    check("atlas-vector-exact", not vector_violations,
          f"{len(atlas)} systems; vector order iff causal order")

    # Cut lattice and linear-extension sanity.
    cut_lattice_bad = []
    for sys in atlas:
        cuts = set(consistent_cuts(sys))
        for a in cuts:
            for b in cuts:
                if (a | b) not in cuts or (a & b) not in cuts:
                    cut_lattice_bad.append((sys.name, a, b))
                    break
        if linear_extensions(sys) < 1:
            cut_lattice_bad.append((sys.name, "no-extension"))
    check("atlas-cut-lattice", not cut_lattice_bad,
          "consistent cuts closed under union/intersection")

    # Protocol partitions.  Compact digests plus readable counts.
    protocol_report = {}
    for spec_key, systems in atlas_by_spec.items():
        protocol_report[spec_key] = {}
        observer_sets = [(0,), tuple(range(len(systems[0].lengths)))]
        if len(systems[0].lengths) == 3:
            observer_sets.append((0, 1))
        for obs in observer_sets:
            obs_key = "observers_" + "_".join(map(str, obs))
            protocol_report[spec_key][obs_key] = {}
            for pname, feats in PROTOCOLS.items():
                dig, nclass, maxsz = partition_digest(systems, obs, feats)
                protocol_report[spec_key][obs_key][pname] = {
                    "classes": nclass, "max_class_size": maxsz,
                    "partition_sha256": dig,
                }

    # Ambiguity certificates: base labels, then exact minimal extra fields.
    def pair_certificate(name, a, b, observers):
        base = signature(a, observers, ())
        base_b = signature(b, observers, ())
        feats = distinguishing_feature_sets(a, b, observers)
        extra_obs = minimal_extra_observers(a, b, observers, ())
        return {
            "name": name,
            "a": a.name,
            "b": b.name,
            "a_code": a.code(),
            "b_code": b.code(),
            "observers": list(observers),
            "base_views_equal": base == base_b,
            "a_invariants": system_summary(a),
            "b_invariants": system_summary(b),
            "minimal_feature_sets": [list(x) for x in feats],
            "minimal_extra_observers_base": [list(x) for x in extra_obs],
        }

    cur = {s.name: s for s in curated}
    certs = [
        pair_certificate("direct-vs-relay", cur["direct_hidden"],
                         cur["relay_hidden"], (0, 2)),
        pair_certificate("redundant-signal", cur["chain_plain"],
                         cur["chain_redundant"], (0, 1, 2)),
        pair_certificate("crossing-matchings", cur["crossing_a"],
                         cur["crossing_b"], (0,)),
        pair_certificate("invisible-label", cur["direct_hidden"],
                         cur["hidden_label_twin"], (0, 2)),
    ]
    check("certificates-base-ambiguous", all(c["base_views_equal"] for c in certs),
          "all four pairs have identical base observer views")

    # Minimal feature cardinality histogram over all non-singleton base classes.
    hist = {}
    unresolved = 0
    class_count = 0
    for spec_key, systems in atlas_by_spec.items():
        for cls in equivalence_classes(systems, (0,), ()):
            if len(cls) <= 1:
                continue
            class_count += 1
            k = class_min_feature_cardinality(cls, (0,))
            if k is None:
                unresolved += 1
            hist[str(k)] = hist.get(str(k), 0) + 1

    # Horizon non-identifiability: passive fields see only the causal past.
    horizon_examples = []
    for sys in curated:
        obs = (0,) if len(sys.lengths) > 1 else (0,)
        inv = invisible_events(sys, obs)
        if not inv:
            continue
        twin = flip_invisible_twin(sys, obs)
        same_all = signature(sys, obs, FEATURES) == signature(twin, obs, FEATURES)
        horizon_examples.append({
            "system": sys.name,
            "observers": list(obs),
            "invisible_events": list(inv),
            "twin": twin.name,
            "same_under_all_passive": same_all,
            "a_code": sys.code(),
            "twin_code": twin.code(),
        })
    check("horizon-twins-passive-identical",
          all(x["same_under_all_passive"] for x in horizon_examples),
          f"{len(horizon_examples)} curated systems with invisible events")

    # Simultaneity: non-transitivity of elsewhere, and echo estimates.
    nt = cur["nontransitive"]]
    e0, e1, b0 = nt.event(0, 0), nt.event(0, 1), nt.event(1, 0)
    nontrans = {
        "system": nt.name,
        "e_lt_g": [e0, e1],
        "f": b0,
        "e_elsewhere_f": not leq(nt, e0, b0) and not leq(nt, b0, e0),
        "f_elsewhere_g": not leq(nt, b0, e1) and not leq(nt, e1, b0),
        "e_lt_g_confirmed": lt(nt, e0, e1),
    }
    check("elsewhere-not-transitive",
          nontrans["e_elsewhere_f"] and nontrans["f_elsewhere_g"]
          and nontrans["e_lt_g_confirmed"],
          "e || f, f || g, but e < g")

    echo_data = {}
    for sys in curated:
        per_obs = []
        for o in range(len(sys.lengths)):
            est = echo_estimates(sys, o)
            per_obs.append({
                "observer": o,
                "estimates": [[str(x) for x in vals] for vals in est],
                "ambiguous_events": [e for e, vals in enumerate(est)
                                     if len(vals) > 1],
                "unbracketed_events": [e for e, vals in enumerate(est)
                                       if not vals and sys.site(e) != o],
            })
        echo_data[sys.name] = per_obs

    # Calibration is an explicit specialization, not a foundational clock.
    unit = Calibration(tuple(Fraction(1) for _ in (0, 0)))
    unit3 = Calibration((Fraction(1),) * 3)
    cal_report = {}
    feasible_count = 0
    for sys in atlas:
        cal = Calibration((Fraction(1),) * len(sys.lengths))
        ok = calibration_feasible(sys, cal)
        feasible_count += int(ok)
    cal_report["unit_rate_feasible_atlas"] = feasible_count
    cal_report["unit_rate_infeasible_atlas"] = len(atlas) - feasible_count
    cal_report["handshake_unit_rate_feasible"] = calibration_feasible(
        cur["handshake"], unit)
    cal_report["handshake_unit_rate_offsets"] = calibration_offsets(
        cur["handshake"], unit)
    alt = Calibration((Fraction(3), Fraction(1)))
    cal_report["handshake_alt_rates"] = [str(x) for x in alt.rates]
    cal_report["handshake_alt_feasible"] = calibration_feasible(
        cur["handshake"], alt)
    cal_report["handshake_alt_offsets"] = [
        str(x) for x in (calibration_offsets(cur["handshake"], alt) or ())]
    cal_report["one_way_relation_A1_B0"] = calibrated_relation(
        cur["one_way"], unit, cur["one_way"].event(0, 1),
        cur["one_way"].event(1, 0))
    check("calibration-handshake-unit-infeasible",
          not cal_report["handshake_unit_rate_feasible"]
          and cal_report["handshake_alt_feasible"],
          "equal-rate integer-delay ansatz is a real restriction")

    # Observer-relative horizon/first-seen tables for curated systems.
    observer_tables = {}
    for sys in curated:
        rows = []
        for o in range(len(sys.lengths)):
            fs = first_seen(sys, o)
            rows.append({
                "observer": o,
                "final_past_count": past_mask(
                    sys, sys.event(o, sys.lengths[o] - 1), True).bit_count(),
                "first_seen": list(fs),
                "knowledge_frontiers": [list(x) for x in knowledge_frontier(sys, o)],
                "horizons": [horizon_at(sys, sys.event(o, k))
                            for k in range(sys.lengths[o])],
            })
        observer_tables[sys.name] = rows

    # Within-system observer equivalence under selected protocols.
    within = {}
    for sys in curated:
        obs = tuple(range(len(sys.lengths)))
        within[sys.name] = {
            p: [list(x) for x in observer_partition(sys, obs, f)]
            for p, f in (("labels", ()), ("lamport", ("lamport",)),
                         ("vector", ("vector",)))
        }

    results = {
        "schema": "nstc-observer-clock-lab/1",
        "conventions": {
            "primitive": "local commitment chains + explicit signal edges",
            "global_clock": False,
            "enumeration_order_is_physical": False,
            "atlas_specialization": "L/S/R only, payload 0, exactly one message per S/R",
            "curated_generalizations": "B relays, fan-out, fan-in, redundant signals",
        },
        "curated": curated_data,
        "atlas": {
            "specs": [list(x) for x in specs],
            "system_count": len(atlas),
            "systems": [{"name": s.name, "code": s.code()} for s in atlas],
            "protocols": protocol_report,
            "base_class_min_feature_histogram": hist,
            "base_nontrivial_classes": class_count,
            "base_classes_unresolved_by_passive_fields": unresolved,
        },
        "ambiguity_certificates": certs,
        "horizon_examples": horizon_examples,
        "nontransitive_elsewhere": nontrans,
        "echo_estimates": echo_data,
        "calibration": cal_report,
        "observer_tables": observer_tables,
        "within_system_observer_partitions": within,
        "checks": checks,
    }
    results["summary"] = {
        "check_count": len(checks),
        "checks_passed": sum(1 for c in checks if c["ok"]),
        "failed_checks": sum(1 for c in checks if not c["ok"]),
        "atlas_systems": len(atlas),
        "curated_systems": len(curated),
    }
    return results