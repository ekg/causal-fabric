"""Reservoir-Closure Rewriting (RCR): exact finite core.

This module implements a finite multiset-rewriting (place/transition Petri net)
foundation for self-maintaining causal organization.  It is the H3 Round-3
foundation, disjoint from the Round-2 H1/OCS and H2/CSM artifacts.

No primitive global clock, spatial lattice, metric, dimension or graph topology
is assumed: a world is a finite set of distinction places, a finite set of
elementary multiset-rewriting events, and an initial marking.  Event order is
the only temporal order.  Standard definitions of traps, siphons, incidence
matrices and P-invariants are used with citations in the accompanying note.

All arithmetic is exact (integers and fractions.Fraction).  The module has no
third-party dependencies.
"""

from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import combinations


# ---------------------------------------------------------------------------
# Exact linear algebra helpers (small rational systems)
# ---------------------------------------------------------------------------

def _to_fraction_matrix(A):
    return [[Fraction(x) for x in row] for row in A]


def _rref_augmented(A, b):
    """RREF of [A | b].

    Returns (M, pivots) or None if the augmented system is inconsistent.
    M is reduced row echelon form; pivots lists the pivot column for each
    nonzero row in order.
    """
    nrows = len(A)
    ncols = len(A[0]) if nrows else 0
    M = [
        [Fraction(A[r][c]) for c in range(ncols)] + [Fraction(b[r])]
        for r in range(nrows)
    ]
    pivots = []
    row = 0
    for col in range(ncols):
        sel = None
        for r in range(row, nrows):
            if M[r][col] != 0:
                sel = r
                break
        if sel is None:
            continue
        M[row], M[sel] = M[sel], M[row]
        pv = M[row][col]
        M[row] = [x / pv for x in M[row]]
        for r in range(nrows):
            if r != row and M[r][col] != 0:
                fac = M[r][col]
                M[r] = [M[r][c] - fac * M[row][c] for c in range(ncols + 1)]
        pivots.append(col)
        row += 1
        if row == nrows:
            break
    for r in range(row, nrows):
        if all(M[r][c] == 0 for c in range(ncols)) and M[r][ncols] != 0:
            return None
    return M, pivots


def _rank_matrix(A):
    if not A:
        return 0
    if not A[0]:
        return 0
    res = _rref_augmented(A, [0] * len(A))
    if res is None:  # homogeneous system is always consistent; defensive
        return -1
    M, piv = res
    return len(piv)


def _solve_full_column_rank(A, b):
    """Solve A z = b for z with exact rationals.

    Returns z (list of Fractions) when A has full column rank and the system
    is consistent, otherwise None.  Used to enumerate independent columns of a
    nonnegative cone representation (conic Caratheodory).
    """
    if not A:
        return [] if all(Fraction(x) == 0 for x in b) else None
    ncols = len(A[0])
    res = _rref_augmented(A, b)
    if res is None:
        return None
    M, piv = res
    if len(piv) != ncols:
        return None
    z = [Fraction(0)] * ncols
    for i, col in enumerate(piv):
        z[col] = M[i][-1]
    return z


def _nullspace_one_vector(rows, ncols):
    """Return a one-dimensional nullspace basis vector (or None).

    Rows are rational equations in ncols unknowns.  Returns the unique basis
    vector of the nullspace when its dimension is exactly one.
    """
    if not rows:
        # Full space; one-dimensional only for ncols == 1
        if ncols == 1:
            return [Fraction(1)]
        return None
    M, piv = _rref_augmented(rows, [0] * len(rows))
    free = [c for c in range(ncols) if c not in piv]
    if len(free) != 1:
        return None
    fc = free[0]
    v = [Fraction(0)] * ncols
    v[fc] = Fraction(1)
    for i, pc in enumerate(piv):
        v[pc] = -M[i][fc]
    return v


# ---------------------------------------------------------------------------
# World
# ---------------------------------------------------------------------------

class World:
    """Finite multiset-rewriting world (ordinary or weighted place/transition net).

    places: iterable of place names (distinction kinds).
    events: dict event_name -> (inputs, outputs), where inputs/outputs are dicts
            place -> nonnegative int multiplicity.
    m0: dict place -> nonnegative int initial tokens.
    """

    def __init__(self, name, places, events, m0, description="", enumerate_reach=True):
        self.name = name
        self.places = tuple(places)
        self.place_set = set(self.places)
        if len(self.place_set) != len(self.places):
            raise ValueError(f"{name}: duplicate places")
        self.events = {}
        for e, (inp, out) in events.items():
            inp2 = {p: int(v) for p, v in inp.items() if int(v) != 0}
            out2 = {p: int(v) for p, v in out.items() if int(v) != 0}
            for p, v in list(inp2.items()) + list(out2.items()):
                if p not in self.place_set:
                    raise ValueError(f"{name}: event {e} uses unknown place {p}")
                if v < 0:
                    raise ValueError(f"{name}: negative multiplicity in event {e}")
            self.events[e] = (inp2, out2)
        self.event_names = tuple(sorted(self.events))
        self.event_set = set(self.event_names)
        self.m0 = tuple(int(m0.get(p, 0)) for p in self.places)
        if any(v < 0 for v in self.m0):
            raise ValueError(f"{name}: negative initial token")
        if set(m0) - self.place_set:
            raise ValueError(f"{name}: m0 uses unknown place")
        self.description = description
        self.enumerate_reach = bool(enumerate_reach)
        self.index = {p: i for i, p in enumerate(self.places)}

    # -- markings ---------------------------------------------------------
    def dict_to_tuple(self, d):
        return tuple(int(d.get(p, 0)) for p in self.places)

    def tuple_to_dict(self, m, positive_only=True):
        if positive_only:
            return {p: m[i] for i, p in enumerate(self.places) if m[i] > 0}
        return {p: m[i] for i, p in enumerate(self.places)}

    def m0_dict(self):
        return self.tuple_to_dict(self.m0)

    def support_tuple(self, m):
        return frozenset(p for i, p in enumerate(self.places) if m[i] > 0)

    # -- incidence matrix -------------------------------------------------
    def incidence_rows(self):
        """Rows indexed by places, columns in self.event_names order."""
        rows = []
        for p in self.places:
            row = []
            for e in self.event_names:
                inp, out = self.events[e]
                row.append(out.get(p, 0) - inp.get(p, 0))
            rows.append(row)
        return rows

    def incidence_json(self):
        rows = self.incidence_rows()
        return {
            "places": list(self.places),
            "events": list(self.event_names),
            "matrix": rows,
        }

    # -- dynamics ---------------------------------------------------------
    def enabled(self, m, event):
        inp, _ = self.events[event]
        for p, v in inp.items():
            if m[self.index[p]] < v:
                return False
        return True

    def fire(self, m, event):
        inp, out = self.events[event]
        vals = list(m)
        for p, v in inp.items():
            vals[self.index[p]] -= v
        for p, v in out.items():
            vals[self.index[p]] += v
        if any(v < 0 for v in vals):
            raise ValueError("fire called on disabled event")
        return tuple(vals)

    def successors(self, m):
        return [(e, self.fire(m, e)) for e in self.event_names if self.enabled(m, e)]

    # -- structural sets --------------------------------------------------
    def is_trap(self, Q):
        Q = set(Q)
        if not Q:
            return False
        for e in self.event_names:
            inp, out = self.events[e]
            consumes = any(inp.get(q, 0) > 0 for q in Q)
            produces = any(out.get(q, 0) > 0 for q in Q)
            if consumes and not produces:
                return False
        return True

    def is_siphon(self, Q):
        Q = set(Q)
        if not Q:
            return False
        for e in self.event_names:
            inp, out = self.events[e]
            consumes = any(inp.get(q, 0) > 0 for q in Q)
            produces = any(out.get(q, 0) > 0 for q in Q)
            if produces and not consumes:
                return False
        return True

    def _ordered_subset(self, Q):
        return tuple(p for p in self.places if p in Q)

    def all_subsets(self):
        # single-place naming for readability; deterministic in self.places order
        for r in range(1, len(self.places) + 1):
            for Q in combinations(self.places, r):
                yield tuple(Q)

    def all_traps(self):
        return [Q for Q in self.all_subsets() if self.is_trap(Q)]

    def all_siphons(self):
        return [Q for Q in self.all_subsets() if self.is_siphon(Q)]

    @staticmethod
    def minimal_subsets(family):
        fam = [tuple(q) for q in family]
        sets = [set(q) for q in fam]
        out = []
        for i, q in enumerate(fam):
            if not any(j != i and sets[j] < sets[i] for j in range(len(fam))):
                out.append(q)
        return sorted(set(out), key=lambda x: (len(x), x))

    @staticmethod
    def maximal_subsets(family):
        fam = [tuple(q) for q in family]
        sets = [set(q) for q in fam]
        out = []
        for i, q in enumerate(fam):
            if not any(j != i and sets[i] < sets[j] for j in range(len(fam))):
                out.append(q)
        return sorted(set(out), key=lambda x: (len(x), x))

    def marked(self, Q, m=None):
        if m is None:
            m = self.m0
        return sum(m[self.index[q]] for q in Q) > 0

    # -- P-invariants -----------------------------------------------------
    def feasible_positive_invariant(self, Q):
        """Decide whether there is y > 0 exactly on Q with y^T C = 0.

        Writes y_q = 1 + z_q, z_q >= 0, and asks whether the resulting linear
        system M z = b has a nonnegative solution.  By conic Caratheodory a
        nonnegative solution (when b != 0) can be chosen on at most rank(M)
        linearly independent columns; those subsets are enumerated exactly.
        """
        qlist = [p for p in self.places if p in set(Q)]
        if not qlist:
            return False, None
        Crows = self.incidence_rows()
        events = self.event_names
        M = []
        b = []
        for ei, _e in enumerate(events):
            row = [Fraction(Crows[self.index[q]][ei]) for q in qlist]
            M.append(row)
            b.append(-sum(row))
        if all(v == 0 for v in b):
            wit = {q: Fraction(1) for q in qlist}
            return True, wit
        if not M:
            return False, None
        rank = _rank_matrix(M)
        max_k = min(rank, len(qlist))
        for k in range(1, max_k + 1):
            for S in combinations(range(len(qlist)), k):
                A = [[M[ri][ci] for ci in S] for ri in range(len(M))]
                z = _solve_full_column_rank(A, b)
                if z is not None and all(x >= 0 for x in z):
                    wit = {q: Fraction(1) for q in qlist}
                    for cj, val in zip(S, z):
                        wit[qlist[cj]] += val
                    return True, wit
        return False, None

    def p_invariant_supports(self):
        """All supports Q of positive P-invariants, with one exact witness."""
        out = []
        for Q in self.all_subsets():
            ok, wit = self.feasible_positive_invariant(Q)
            if ok:
                out.append({
                    "support": list(Q),
                    "weights": {p: str(wit[p]) for p in Q},
                })
        out.sort(key=lambda rec: (len(rec["support"]), rec["support"]))
        return out

    def minimal_p_invariant_supports(self):
        supps = [tuple(r["support"]) for r in self.p_invariant_supports()]
        return [list(q) for q in self.minimal_subsets(supps)]

    def check_p_invariant(self, weights):
        """Verify y^T C = 0 exactly for a dict weights (missing places = 0)."""
        Crows = self.incidence_rows()
        for ei, _e in enumerate(self.event_names):
            total = Fraction(0)
            for p, w in weights.items():
                total += Fraction(w) * Fraction(Crows[self.index[p]][ei])
            if total != 0:
                return False
        return True

    # -- product closure (COT-style) -------------------------------------
    def product_closed(self, Q):
        """Every event all of whose inputs lie in Q has all outputs in Q."""
        Q = set(Q)
        for e in self.event_names:
            inp, out = self.events[e]
            if set(inp) <= Q:
                if not set(out) <= Q:
                    return False
        return True

    # -- reachability graph ----------------------------------------------
    def reachable_graph(self, max_states=5000):
        """Exact bounded exploration of the marking reachability graph.

        For finite-state worlds e.g. all one-token or P-invariant-bounded
        worlds, the exploration is complete; the returned status is
        'complete'.  For worlds flagged enumerate_reach=False no exploration is
        attempted (they are unbounded by construction and only structural or
        finite-prefix facts are claimed in the note/data).
        """
        if not self.enumerate_reach:
            return {
                "status": "not_enumerated",
                "reason": "world is unbounded; only structural and finite-prefix facts are claimed",
                "num_states": None,
                "states": [],
                "edges": [],
                "sccs": [],
                "terminal_sccs": [],
            }
        m0 = self.m0
        seen = {m0}
        queue = deque([m0])
        edges = []
        truncated = False
        while queue:
            m = queue.popleft()
            for e, m2 in self.successors(m):
                if m2 not in seen and len(seen) >= max_states:
                    truncated = True
                    continue
                edges.append((m, e, m2))
                if m2 not in seen:
                    seen.add(m2)
                    queue.append(m2)
        states = sorted(seen)
        sccs, terminal = _sccs(states, edges)
        state_index = {m: i for i, m in enumerate(states)}
        edges_json = [
            {"from": state_index[u], "event": e, "to": state_index[v]}
            for (u, e, v) in sorted(edges, key=lambda x: (state_index[x[0]], x[1], state_index[x[2]]))
        ]
        sccs_idx = [[state_index[m] for m in comp] for comp in sccs]
        terminal_idx = [[state_index[m] for m in comp] for comp in terminal]
        term_info = []
        for comp in terminal:
            comp_set = set(comp)
            evs = sorted({e for (u, e, v) in edges if u in comp_set and v in comp_set})
            always_marked = sorted(set.intersection(*[set(self.support_tuple(m)) for m in comp])) if comp else []
            union_marked = sorted(set.union(*[set(self.support_tuple(m)) for m in comp])) if comp else []
            internal_edges = [
                {"from": state_index[u], "event": e, "to": state_index[v]}
                for (u, e, v) in edges if u in comp_set and v in comp_set
            ]
            term_info.append({
                "states": [state_index[m] for m in comp],
                "enabled_or_internal_events": evs,
                "always_marked_places": always_marked,
                "union_marked_places": union_marked,
                "internal_edges": internal_edges,
            })
        return {
            "status": "truncated" if truncated else "complete",
            "num_states": len(states),
            "states": [self.tuple_to_dict(m) for m in states],
            "edges": edges_json,
            "sccs": sccs_idx,
            "terminal_sccs": terminal_idx,
            "terminal_scc_info": term_info,
        }

    # -- cycle / fairness profiles ---------------------------------------
    def cycle_profile(self, start, events_seq):
        """Check a finite event word and, if periodic, classify fairness.

        start may be a dict or tuple.  The word must return to start for a
        periodic profile.  Fairness of the infinite periodic repetition:
        - weakly fair iff every not-fired event is not enabled at *every*
          visited marking (so it is not eventually permanently enabled);
        - strongly fair iff every not-fired event is not enabled at *any*
          visited marking (so it is not enabled infinitely often).
        """
        m = self.dict_to_tuple(start) if isinstance(start, dict) else tuple(start)
        start_t = m
        visited = []
        fired = []
        for e in events_seq:
            if e not in self.events:
                raise ValueError(f"unknown event {e}")
            if not self.enabled(m, e):
                return {"legal": False, "reason": f"event {e} disabled"}
            visited.append(m)
            fired.append(e)
            m = self.fire(m, e)
        periodic = (m == start_t)
        if not periodic:
            return {"legal": True, "periodic": False, "final_marking": self.tuple_to_dict(m)}
        enabled_sets = []
        for s in visited:
            enabled_sets.append({e for e in self.event_names if self.enabled(s, e)})
        union_enabled = set().union(*enabled_sets) if enabled_sets else set()
        always_enabled = set.intersection(*enabled_sets) if enabled_sets else set()
        fired_set = set(fired)
        weak_fair = not any(e in always_enabled and e not in fired_set for e in self.event_names)
        strong_fair = not any(e in union_enabled and e not in fired_set for e in self.event_names)
        # nondegenerate: at least one event changes the marking
        changes = [i for i, s in enumerate(visited) if self.fire(s, fired[i]) != s]
        return {
            "legal": True,
            "periodic": True,
            "start": self.tuple_to_dict(start_t),
            "events": list(events_seq),
            "visited_states": [self.tuple_to_dict(s) for s in visited],
            "final_marking": self.tuple_to_dict(m),
            "fired_events": sorted(fired_set),
            "enabled_union": sorted(union_enabled),
            "enabled_always": sorted(always_enabled),
            "weak_fair": weak_fair,
            "strong_fair": strong_fair,
            "marking_changes": len(changes),
            "nondegenerate": len(changes) > 0,
        }

    # -- state equation ---------------------------------------------------
    def state_equation_target(self, firing_vector):
        """Return m0 + C x for a dict x event -> nonnegative int."""
        Crows = self.incidence_rows()
        target = []
        for i, _p in enumerate(self.places):
            val = self.m0[i]
            for ei, e in enumerate(self.event_names):
                val += Crows[i][ei] * int(firing_vector.get(e, 0))
            target.append(val)
        return target

    def state_equation_witness(self, target, firing_vector):
        """Check a proposed state-equation solution exactly."""
        target_t = self.dict_to_tuple(target) if isinstance(target, dict) else tuple(target)
        computed = self.state_equation_target(firing_vector)
        return {
            "firing_vector": {e: int(firing_vector.get(e, 0)) for e in self.event_names},
            "target": self.tuple_to_dict(target_t),
            "computed": self.tuple_to_dict(tuple(computed)),
            "nonnegative_integer_vector": all(int(v) >= 0 for v in firing_vector.values()),
            "satisfies_state_equation": tuple(computed) == target_t,
        }


# ---------------------------------------------------------------------------
# SCCs and graph helpers
# ---------------------------------------------------------------------------

def _sccs(states, edges):
    """Kosaraju SCC decomposition, iterative; returns (all_sccs, terminal_sccs)."""
    states = list(states)
    adj = {s: [] for s in states}
    radj = {s: [] for s in states}
    for u, _e, v in edges:
        adj[u].append(v)
        radj[v].append(u)
    visited = set()
    order = []
    for s in states:
        if s in visited:
            continue
        visited.add(s)
        stack = [(s, 0)]
        while stack:
            v, i = stack[-1]
            if i < len(adj[v]):
                w = adj[v][i]
                stack[-1] = (v, i + 1)
                if w not in visited:
                    visited.add(w)
                    stack.append((w, 0))
            else:
                order.append(v)
                stack.pop()
    seen = set()
    comps = []
    for s in reversed(order):
        if s in seen:
            continue
        comp = []
        seen.add(s)
        stack = [s]
        while stack:
            v = stack.pop()
            comp.append(v)
            for w in radj[v]:
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        comps.append(sorted(comp))
    comp_of = {}
    for k, comp in enumerate(comps):
        for s in comp:
            comp_of[s] = k
    terminal = [c for c in comps if all(comp_of[v] == comp_of[u] for u in c for v in adj[u])]
    return comps, terminal


def simple_directed_cycles(states, edges, exclude_events=(), max_cycles=10000):
    """Enumerate simple directed cycles (as vertex sequences) in a small graph.

    Edges are triples (u, event, v).  Self-loops count as length-1 cycles.
    Returns a list of vertex tuples.  Used only for tiny finite fairness
    checks in the accompanying run/verify scripts.
    """
    adj = {s: [] for s in states}
    for u, e, v in edges:
        if e not in set(exclude_events):
            adj[u].append(v)
    cycles = set()
    nodes = sorted(states)

    def dfs(start, cur, path, path_set):
        if len(cycles) >= max_cycles:
            return
        for nxt in sorted(set(adj[cur])):
            if nxt == start:
                cycles.add(tuple(path))
                if len(cycles) >= max_cycles:
                    return
            elif nxt not in path_set and nxt >= start:
                # canonical start = minimum vertex in cycle
                dfs(start, nxt, path + [nxt], path_set | {nxt})

    for s in nodes:
        dfs(s, s, [s], {s})
    return sorted(cycles)


# ---------------------------------------------------------------------------
# Exact small-class minimality enumeration
# ---------------------------------------------------------------------------

def enumerate_single_token_worlds():
    """Exhaustive class: one token, |P| <= 2, |E| <= 2, ordinary p -> q events.

    Returns counts and all worlds with a reachable marking-changing directed
    cycle (the minimal nondegenerate activity).  Events are distinct labelled
    edges p -> q (self-loops included).  This is a deliberately small declared
    class used only for the exact minimality claim in the note.
    """
    total = 0
    active = []
    for n in (1, 2):
        places = tuple(chr(ord('a') + i) for i in range(n))
        event_types = [(p, q) for p in places for q in places]
        for k in (0, 1, 2):
            if k > len(event_types):
                continue
            for evs in combinations(event_types, k):
                for m0 in places:
                    total += 1
                    adj = {p: [] for p in places}
                    for (p, q) in evs:
                        adj[p].append(q)
                    reachable = {m0}
                    stack = [m0]
                    while stack:
                        x = stack.pop()
                        for y in adj[x]:
                            if y not in reachable:
                                reachable.add(y)
                                stack.append(y)
                    has = [False]

                    def dfs(start, cur, vis, changed):
                        if has[0]:
                            return
                        for nxt in adj[cur]:
                            ch = changed or (nxt != cur)
                            if nxt == start and ch:
                                has[0] = True
                                return
                            if nxt not in vis:
                                dfs(start, nxt, vis | {nxt}, ch)

                    for s in sorted(reachable):
                        dfs(s, s, {s}, False)
                        if has[0]:
                            break
                    if has[0]:
                        active.append({
                            "places": list(places),
                            "events": [[p, q] for (p, q) in evs],
                            "m0": m0,
                        })
    return {"total_worlds": total, "active_marking_changing_worlds": active}


# ---------------------------------------------------------------------------
# The declared H3 world library
# ---------------------------------------------------------------------------

def build_worlds():
    """All exact calibration worlds used in the H3 note; ordered by name."""
    W = {}

    def add(name, places, events, m0, description, enumerate_reach=True):
        W[name] = World(name, places, events, m0, description=description,
                        enumerate_reach=enumerate_reach)

    add("W_static", ("c",), {},
        {"c": 1},
        "One place, no events: marked trap, no activity, no generativity.")
    add("W_noise", ("a",),
        {"e1": ({"a": 1}, {"a": 1}), "e2": ({"a": 1}, {"a": 1})},
        {"a": 1},
        "One place, two self-loop events: endless activity with constant marking.")
    add("W_vanish", ("a",),
        {"r": ({"a": 1}, {})},
        {"a": 1},
        "One place and one annihilating event: total extinction.")
    add("W_die", ("a", "b"),
        {"r": ({"a": 1}, {"b": 1})},
        {"a": 1},
        "Role transfer to dead terminal: conserved total token, no marked minimal trap.")
    add("W_osc", ("a", "b"),
        {"r1": ({"a": 1}, {"b": 1}), "r2": ({"b": 1}, {"a": 1})},
        {"a": 1},
        "Minimal two-place active marked-trap oscillator.")
    add("W_seed_gap", ("a", "b", "c"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "r3": ({"c": 1}, {"c": 1})},
        {"c": 1},
        "Closed trap/siphon pair {a,b} exists structurally but is an empty siphon: grounding gap.")
    add("W_fair", ("a", "b", "c"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "r3": ({"a": 1}, {"c": 1}),
         "r4": ({"c": 1}, {"a": 1})},
        {"a": 1},
        "Weak vs strong fairness separation on a minimal marked trap.")
    add("W_latent", ("p", "q"),
        {"e": ({"p": 1, "q": 1}, {"q": 1})},
        {"p": 1},
        "p persists in every reachable marking although {p} is not a trap (latent persistence).")
    add("W_state_gap", ("x", "y", "r"),
        {"t1": ({"y": 1}, {"x": 2}),
         "t2": ({"x": 1}, {"y": 2})},
        {"r": 1},
        "State equation has a nonnegative integer solution for an unreachable target.")
    add("W_common_no_pinv", ("x", "y", "s"),
        {"p1": ({"y": 1}, {"x": 2}),
         "p2": ({"x": 1}, {"y": 2})},
        {"x": 2, "y": 2, "s": 1},
        "Proper marked minimal trap+siphon {x,y} with no supported P-invariant; inert place s.",
        enumerate_reach=False)
    add("W_add_preserves", ("a", "b", "c"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "grow": ({"a": 1}, {"a": 1, "c": 1})},
        {"a": 1},
        "Trap-preserving extension: grow returns a to {a,b} while producing new place c; not product-closed.",
        enumerate_reach=False)
    add("W_add_destroys", ("a", "b", "c"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "leak": ({"a": 1}, {"c": 1})},
        {"a": 1},
        "Trap-destroying extension: leak consumes a and produces outside {a,b}; terminal c.")
    add("W_product_closed_not_trap", ("a", "b", "c", "x"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"a": 1, "x": 1}, {"c": 1})},
        {"a": 1, "x": 1},
        "Q={a,b} is product-closed (COT-style) but not a trap: external cofactor x enables a drain.")
    add("W_trap_not_siphon", ("a", "b", "s"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "src": ({"s": 1}, {"a": 1})},
        {"a": 1, "s": 1},
        "Trap {a,b} not a siphon: external source s -> a can inject into it.")
    add("W_siph_not_trap", ("a", "b", "c"),
        {"r": ({"a": 1}, {"b": 1}),
         "out": ({"a": 1}, {"c": 1})},
        {"a": 1},
        "Siphon {a,b} not a trap: initially marked, removable by out, then permanently empty.")
    add("W_generate", ("a", "b", "c", "d"),
        {"r1": ({"a": 1}, {"b": 1}),
         "r2": ({"b": 1}, {"a": 1}),
         "g": ({"a": 1, "b": 1}, {"a": 1, "c": 1}),
         "s1": ({"c": 1}, {"d": 1}),
         "s2": ({"d": 1}, {"c": 1})},
        {"a": 2},
        "Generative trap profile growth: Q={a,b} marked; g feeds new trap Q'={c,d}.")
    add("W_trap_intersection", ("x", "a", "b"),
        {"e": ({"x": 1}, {"a": 1, "b": 1})},
        {"x": 1},
        "Traps {x,a} and {x,b} have non-trap intersection {x}.")
    add("W_siphon_intersection", ("x", "a", "b"),
        {"e": ({"a": 1, "b": 1}, {"x": 1})},
        {"x": 1},
        "Siphons {x,a} and {x,b} have non-siphon intersection {x}.")
    return W


def structural_certificates(world):
    """Compute the full structural profile of a world, with exact checks."""
    traps = [list(q) for q in world.all_traps()]
    siphons = [list(q) for q in world.all_siphons()]
    min_traps = [list(q) for q in world.minimal_subsets(traps)]
    min_siphons = [list(q) for q in world.minimal_subsets(siphons)]
    m0 = world.m0
    marked_traps = [q for q in traps if world.marked(q, m0)]
    marked_minimal_traps = [q for q in min_traps if world.marked(q, m0)]
    empty_siphons = [q for q in siphons if not world.marked(q, m0)]
    pinv = world.p_invariant_supports()
    pinv_min = world.minimal_p_invariant_supports()

    # Exact structural theorem checks for this world
    checks = {}

    # Traps/siphons closed under union
    traps_set = {frozenset(q) for q in traps}
    siphons_set = {frozenset(q) for q in siphons}
    checks["traps_union_closed"] = all(
        frozenset(a) | frozenset(b) in traps_set for a in traps for b in traps
    )
    checks["siphons_union_closed"] = all(
        frozenset(a) | frozenset(b) in siphons_set for a in siphons for b in siphons
    )

    # Every siphon contains a unique maximal trap (Heiner et al. 2008 p.237)
    unique_max_ok = True
    for D in siphons:
        contained = [frozenset(T) for T in traps if set(T) <= set(D)]
        if not contained:
            continue
        union = frozenset().union(*contained)
        if union not in traps_set or not all(c <= union for c in contained):
            unique_max_ok = False
            break
    checks["every_siphon_contains_unique_maximal_trap"] = unique_max_ok

    # Every support of a P-invariant is both trap and siphon; every listed
    # witness satisfies y^T C = 0.
    pinv_ok = True
    for rec in pinv:
        Q = frozenset(rec["support"])
        if Q not in traps_set or Q not in siphons_set:
            pinv_ok = False
            break
        wit = {p: Fraction(w) for p, w in rec["weights"].items()}
        if not world.check_p_invariant(wit):
            pinv_ok = False
            break
    checks["pinvariant_support_is_trap_and_siphon"] = pinv_ok

    # Every listed trap/siphon with a P-invariant witness? converse is false;
    # record which trap-siphon intersections are not P-invariant supports.
    both = [q for q in traps if frozenset(q) in siphons_set]
    pinv_support_set = {frozenset(rec["support"]) for rec in pinv}
    checks["trap_and_siphon_but_not_pinv_support"] = [
        q for q in both if frozenset(q) not in pinv_support_set
    ]

    return {
        "traps": traps,
        "minimal_traps": min_traps,
        "maximal_traps": [list(q) for q in world.maximal_subsets(traps)],
        "marked_traps": marked_traps,
        "marked_minimal_traps": marked_minimal_traps,
        "siphons": siphons,
        "minimal_siphons": min_siphons,
        "initial_empty_siphons": empty_siphons,
        "p_invariant_supports": pinv,
        "minimal_p_invariant_supports": pinv_min,
        "product_closed_subsets": [
            {"support": list(q), "product_closed": world.product_closed(q)}
            for q in world.all_subsets()
        ],
        "structural_checks": checks,
    }
