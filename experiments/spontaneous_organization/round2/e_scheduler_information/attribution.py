"""Round 2 Program E2 -- exact selection/attribution examples.

Scope: small finite event worlds only.  All probabilities are exact
``fractions.Fraction``; integer branch products are exact.  Floating point
appears only in fields/functions named ``*_approx`` or ``*_bits`` and is never
used in an assertion.  Logs are used only for display; every load-bearing
comparison is an exact rational identity or an exact comparison of binary KL
to log2(r) for rational r.

Run:  python3 -B experiments/spontaneous_organization/round2/e_scheduler_information/attribution.py
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from fractions import Fraction as F
import json
import math


# --------------------------------------------------------------------------
# Finite event worlds
# --------------------------------------------------------------------------

@dataclass
class World:
    name: str
    states: tuple
    start: tuple
    actions: tuple
    enabled: dict          # state -> tuple of enabled actions
    step: dict             # (state, action) -> next state
    goal: frozenset        # goal states (all terminal in these examples)
    note: str = ""

    def en(self, x):
        return self.enabled.get(x, ())

    def terminal(self, x):
        return len(self.en(x)) == 0


def make_world(name, states, start, actions, enabled, step, goal, note=""):
    return World(name, tuple(states), start, tuple(actions),
                 {s: tuple(v) for s, v in enabled.items()},
                 dict(step), frozenset(goal), note)


# --------------------------------------------------------------------------
# Exact basic quantities
# --------------------------------------------------------------------------

def terminal_histories(w: World, start=None, max_depth=64):
    """Enumerate maximal histories of an acyclic world; return list of
    (word, endpoint, branch_product, P_E).  Raises on a cycle."""
    start = w.start if start is None else start
    out = []

    def dfs(x, word, prod):
        if len(word) > max_depth:
            raise ValueError(f"{w.name}: possible cycle; depth exceeded")
        en = w.en(x)
        if not en:
            out.append((tuple(word), x, prod, F(1, prod)))
            return
        for a in en:
            y = w.step[(x, a)]
            dfs(y, word + [a], prod * len(en))

    dfs(start, [], 1)
    return out


def branch_product_to_state(w: World, start, target, max_depth=64):
    """Minimum branch product over paths from start to target (exact int)."""
    start = start
    best = {}
    q = deque([(start, 1)])
    best[start] = 1
    while q:
        x, prod = q.popleft()
        if len(best) > 0 and x == target and best.get(target) == prod:
            # continue: a cheaper path could still appear
            pass
        en = w.en(x)
        if not en:
            continue
        for a in en:
            y = w.step[(x, a)]
            np = prod * len(en)
            if y not in best or np < best[y]:
                best[y] = np
                q.append((y, np))
    return best.get(target)


def goal_stats_acyclic(w: World, start=None):
    """Exact terminal-history statistics for an acyclic world."""
    start = w.start if start is None else start
    hs = terminal_histories(w, start)
    n_words = len(hs)
    goal_hs = [h for h in hs if h[1] in w.goal]
    n_goal = len(goal_hs)
    q_e = sum((h[3] for h in goal_hs), F(0))
    b_min = min((h[2] for h in goal_hs), default=None)
    return {
        "start": start,
        "n_words": n_words,
        "n_goal_words": n_goal,
        "q_e": q_e,
        "q_w": F(n_goal, n_words) if n_words else F(0),
        "b_min": b_min,
        "b_min_times_q": (F(b_min) * q_e) if b_min is not None else None,
        "histories": hs,
    }


def min_plan_product_to_goal(w: World, start=None):
    start = w.start if start is None else start
    st = goal_stats_acyclic(w, start)
    return st["b_min"]


# --------------------------------------------------------------------------
# Log helpers (display only) and exact binary-KL comparison
# --------------------------------------------------------------------------

def log2_frac(x: F) -> float:
    return math.log2(x.numerator) - math.log2(x.denominator)


def log2_int(n: int) -> float:
    return math.log2(n)


def binary_kl_compare(p: F, q: F, r: F) -> int:
    """Compare d2(p||q) with log2(r) EXACTLY.

    p,q in (0,1) (or p in {0,1}); r > 0 rational.  Returns -1, 0, +1 according
    as d2(p||q) <, =, > log2(r).  For 0<p,q<1:

        2**d2 = (p/q)**p * ((1-p)/(1-q))**(1-p).

    With p=c/d, q=a/b, raising 2**d2 and r to the positive integer d*b gives a
    rational comparison with integer powers.  For p=1, d2 = log2(1/q).
    """
    assert 0 <= p <= 1 and 0 < q < 1 and r > 0
    if p == 0:
        # d2(0||q) = log2(1/(1-q))
        lhs_factor = F(1, 1) / (1 - q)
        return _cmp_frac(lhs_factor, r)
    if p == 1:
        # d2(1||q) = log2(1/q)
        return _cmp_frac(F(1, 1) / q, r)
    c, d = p.numerator, p.denominator
    a, b = q.numerator, q.denominator
    base1 = F(c * b, d * a)                  # p/q
    base2 = F((d - c) * b, d * (b - a))      # (1-p)/(1-q)
    exp1 = c * b
    exp2 = (d - c) * b
    lhs = (base1 ** exp1) * (base2 ** exp2)
    rhs = r ** (d * b)
    return _cmp_frac(lhs, rhs)


def _cmp_frac(x: F, y: F) -> int:
    return (x > y) - (x < y)


# --------------------------------------------------------------------------
# Trace soundness / causal histories vs linearizations
# --------------------------------------------------------------------------

def reachable_states(w: World, start=None):
    start = w.start if start is None else start
    seen = {start}
    dq = deque([start])
    while dq:
        x = dq.popleft()
        for a in w.en(x):
            y = w.step[(x, a)]
            if y not in seen:
                seen.add(y)
                dq.append(y)
    return seen


def commutes_at(w: World, x, a, b) -> bool:
    """Enabledness+commutativity at the actual state x (Clarke et al. p.281)."""
    if a == b or a not in w.en(x) or b not in w.en(x):
        return False
    ya = w.step[(x, a)]
    yb = w.step[(x, b)]
    if b not in w.en(ya) or a not in w.en(yb):
        return False
    return w.step[(ya, b)] == w.step[(yb, a)]


def enabling_stable_pair(w: World, a, b, reach) -> bool:
    """True iff neither a nor b enables or disables the other at any
    reachable state, in either direction."""
    for x in reach:
        ea = a in w.en(x)
        eb = b in w.en(x)
        if ea:
            y = w.step[(x, a)]
            if (b in w.en(y)) != eb:
                return False
        if eb:
            y = w.step[(x, b)]
            if (a in w.en(y)) != ea:
                return False
    return True


def global_independence(w: World, non_vacuous=True):
    """Conservative sound global independence relation.

    A pair (a,b) is included iff it is co-enabled at least once (when
    non_vacuous=True), neither enables nor disables the other at any reachable
    state, and commutes at every reachable state where both are enabled.
    With non_vacuous=False and no enabling-stability check, this reproduces the
    vacuously-unsound Round-1 B2 Definition 1.2 for comparison.
    """
    reach = reachable_states(w)
    rel = set()
    for i, a in enumerate(w.actions):
        for b in w.actions[i + 1:]:
            co = [x for x in reach if a in w.en(x) and b in w.en(x)]
            if not co:
                if not non_vacuous:
                    rel.add(tuple(sorted((a, b))))
                continue
            if non_vacuous and not enabling_stable_pair(w, a, b, reach):
                continue
            if all(commutes_at(w, x, a, b) for x in co):
                rel.add(tuple(sorted((a, b))))
    return rel


def legal_words(w: World, start, length):
    start = start
    out = []

    def rec(x, word):
        if len(word) == length:
            out.append(tuple(word))
            return
        for a in w.en(x):
            rec(w.step[(x, a)], word + [a])

    rec(start, [])
    return out


def word_endpoint(w: World, start, word):
    x = start
    prod = 1
    for a in word:
        if a not in w.en(x):
            raise ValueError("illegal word")
        prod *= len(w.en(x))
        x = w.step[(x, a)]
    return x, prod


def trace_classes_from_relation(w: World, words, rel):
    """Union legal words by adjacent swaps of relation pairs, verifying that
    every unioned swap is legal and endpoint preserving."""
    words = [tuple(x) for x in words]
    idx = {x: i for i, x in enumerate(words)}
    parent = list(range(len(words)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj

    for i, x in enumerate(words):
        x = list(x)
        for k in range(len(x) - 1):
            pair = tuple(sorted((x[k], x[k + 1])))
            if pair not in rel:
                continue
            y = list(x)
            y[k], y[k + 1] = y[k + 1], y[k]
            y = tuple(y)
            j = idx.get(y)
            if j is None:
                continue
            endx, _ = word_endpoint(w, w.start, tuple(x))
            endy, _ = word_endpoint(w, w.start, y)
            if endx != endy:
                raise AssertionError(f"unsound independence pair {pair}")
            union(i, j)
    groups = defaultdict(list)
    for i, x in enumerate(words):
        groups[find(i)].append(x)
    return sorted((sorted(v) for v in groups.values()))


def class_mass_e(w: World, words):
    tot = F(0)
    for x in words:
        _, prod = word_endpoint(w, w.start, x)
        tot += F(1, prod)
    return tot


# --------------------------------------------------------------------------
# Doob h-transform (exact linear solve)
# --------------------------------------------------------------------------

def solve_linear(A, b):
    """Exact Gaussian elimination for A x = b (lists of Fractions)."""
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for col in range(n):
        piv = None
        for row in range(col, n):
            if M[row][col] != 0:
                piv = row
                break
        if piv is None:
            raise ValueError("singular system")
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        M[col] = [v / pv for v in M[col]]
        for row in range(n):
            if row == col:
                continue
            fac = M[row][col]
            if fac != 0:
                M[row] = [M[row][j] - fac * M[col][j] for j in range(n + 1)]
    return [M[i][n] for i in range(n)]


def doob_analysis(w: World, start=None):
    """Exact hitting probabilities h(x)=P_E(hit goal from x) and the Doob
    policy pi_h(a|x)=P_E(a|x) h(delta(x,a))/h(x).  Requires goal states
    terminal and finite state graph."""
    start = w.start if start is None else start
    reach = reachable_states(w, start)
    goals = set(w.goal) & reach

    # Reverse reachability to any goal state in the full graph.
    rev = defaultdict(set)
    for x in reach:
        for a in w.en(x):
            y = w.step[(x, a)]
            rev[y].add(x)
    can = set(goals)
    dq = deque(goals)
    while dq:
        y = dq.popleft()
        for x in rev[y]:
            if x not in can:
                can.add(x)
                dq.append(x)

    T = sorted(x for x in reach if x in can and x not in goals)
    idx = {x: i for i, x in enumerate(T)}
    A = [[F(0) for _ in T] for _ in T]
    b = [F(0) for _ in T]
    for x in T:
        i = idx[x]
        n = len(w.en(x))
        A[i][i] = F(1)
        for a in w.en(x):
            y = w.step[(x, a)]
            if y in goals:
                b[i] += F(1, n)
            elif y in idx:
                A[i][idx[y]] -= F(1, n)
            # else h(y)=0
    sol = solve_linear(A, b) if T else []
    h = {x: sol[idx[x]] for x in T}
    for g in goals:
        h[g] = F(1)
    for x in reach:
        h.setdefault(x, F(0))

    # Verify harmonic equations on every reachable non-goal state.
    for x in reach:
        if x in goals:
            continue
        en = w.en(x)
        if not en:
            assert h[x] == 0
            continue
        avg = sum((h[w.step[(x, a)]] for a in en), F(0)) / len(en)
        assert avg == h[x], f"h not harmonic at {x}"

    # Doob policy on reachable non-goal states.
    pi = {}
    for x in reach:
        if x in goals:
            continue
        en = w.en(x)
        if not en:
            continue
        if h[x] == 0:
            continue
        row = {}
        for a in en:
            y = w.step[(x, a)]
            row[a] = F(1, len(en)) * h[y] / h[x]
        assert sum(row.values(), F(0)) == 1
        assert all(v >= 0 for v in row.values())
        pi[x] = row

    # Under pi_h, check no reachable closed class outside the goal:
    # every reachable-under-pi state can reach a goal in the positive graph.
    if h[start] > 0:
        seen = {start}
        dq = deque([start])
        pedges = defaultdict(list)
        while dq:
            x = dq.popleft()
            for a, pr in pi.get(x, {}).items():
                if pr > 0:
                    y = w.step[(x, a)]
                    pedges[x].append(y)
                    if y not in seen:
                        seen.add(y)
                        dq.append(y)
        revp = defaultdict(set)
        for x, ys in pedges.items():
            for y in ys:
                revp[y].add(x)
        good = set(goals)
        dq = deque(goals)
        while dq:
            y = dq.popleft()
            for x in revp[y]:
                if x not in good:
                    good.add(x)
                    dq.append(x)
        assert all(x in good for x in seen), "Doob policy has non-goal sink"

    return {
        "h": h,
        "q": h.get(start, F(0)),
        "policy": pi,
        "T": T,
        "reach": reach,
    }


# --------------------------------------------------------------------------
# Arbitrary baseline / history policy odds and ends
# --------------------------------------------------------------------------

def terminal_prob_under_policy(w: World, start, policy):
    """policy: dict state -> dict action->Fraction (or None for P_E).
    Exact distribution over terminal histories for an acyclic world."""
    start = start
    out = []

    def dfs(x, word, pr):
        en = w.en(x)
        if not en:
            out.append((tuple(word), x, pr))
            return
        row = policy[x] if policy is not None else {a: F(1, len(en)) for a in en}
        for a in en:
            p = row[a]
            if p > 0:
                dfs(w.step[(x, a)], word + [a], pr * p)

    dfs(start, [], F(1))
    return out


def policy_kl_to_pe(w: World, start, policy):
    hs = terminal_prob_under_policy(w, start, policy)
    assert sum((p for _, _, p in hs), F(0)) == 1
    # Return exact ratio list and approximate D_KL.
    kl = 0.0
    ratios = []
    for word, x, p in hs:
        _, prod = word_endpoint(w, start, word)
        ratio = p * prod
        ratios.append((word, x, p, F(prod), ratio))
        kl += float(p) * math.log2(float(ratio))
    return {"histories": ratios, "kl_bits_approx": kl}


# --------------------------------------------------------------------------
# Worlds used in the note
# --------------------------------------------------------------------------

def world_choice(m=2, g=2):
    """R: build (1 of m) -> S, m-1 poisons -> Z.  S: g goal events -> G."""
    states = ["R", "S", "Z", "G"]
    actions = ["build"] + [f"poison{i}" for i in range(1, m)] + \
              [f"c{i}" for i in range(1, g + 1)]
    enabled = {
        "R": ["build"] + [f"poison{i}" for i in range(1, m)],
        "S": [f"c{i}" for i in range(1, g + 1)],
        "Z": [],
        "G": [],
    }
    step = {("R", "build"): "S"}
    for i in range(1, m):
        step[("R", f"poison{i}")] = "Z"
    for i in range(1, g + 1):
        step[("S", f"c{i}")] = "G"
    return make_world(f"choice(m={m},g={g})", states, "R", actions,
                      enabled, step, {"G"})


def world_trace():
    """Two-site tiny world for causal history vs linearization.

    State (s1,s2).  a: s1 0->1; b: s2 0->1; c: s1=1,s2=0 -> s2 1.
    a and b commute at (0,0); a,c are never co-enabled (the vacuity trap);
    b,c are co-enabled at (1,0) but do not commute.
    """
    states = [(0, 0), (1, 0), (0, 1), (1, 1)]
    actions = ["a", "b", "c"]
    enabled = {}
    step = {}
    for s1 in (0, 1):
        for s2 in (0, 1):
            en = []
            if s1 == 0:
                en.append("a")
            if s2 == 0:
                en.append("b")
            if s1 == 1 and s2 == 0:
                en.append("c")
            enabled[(s1, s2)] = en
            if s1 == 0:
                step[((s1, s2), "a")] = (1, s2)
            if s2 == 0:
                step[((s1, s2), "b")] = (s1, 1)
            if s1 == 1 and s2 == 0:
                step[((s1, s2), "c")] = (1, 1)
    return make_world("trace_world", states, (0, 0), actions,
                      enabled, step, {(1, 1)})


def world_forced(L=4):
    states = [f"x{i}" for i in range(L + 1)]
    actions = [f"a{i}" for i in range(L)]
    enabled = {f"x{i}": ([] if i == L else [f"a{i}"]) for i in range(L + 1)}
    step = {(f"x{i}", f"a{i}"): f"x{i+1}" for i in range(L)}
    return make_world(f"forced(L={L})", states, "x0", actions,
                      enabled, step, {f"x{L}"})


def world_branching(L=4, b=2):
    states = [f"x{i}" for i in range(L + 1)] + ["Z"]
    actions = []
    enabled = {}
    step = {}
    for i in range(L):
        good = f"good{i}"
        bads = [f"bad{i}_{j}" for j in range(1, b)]
        actions += [good] + bads
        enabled[f"x{i}"] = [good] + bads
        step[(f"x{i}", good)] = f"x{i+1}"
        for bad in bads:
            step[(f"x{i}", bad)] = "Z"
    enabled[f"x{L}"] = []
    enabled["Z"] = []
    return make_world(f"branching(L={L},b={b})", states, "x0", actions,
                      enabled, step, {f"x{L}"})


def world_structure():
    """Raw R: build->S or direct->D1 (one branch each).  S: grow->G forced.
    D1,D2: two branches each (good continues, bad -> Z).  G,Z terminal."""
    states = ["R", "S", "D1", "D2", "G", "Z"]
    actions = ["build", "direct", "grow", "good1", "bad1", "good2", "bad2"]
    enabled = {
        "R": ["build", "direct"],
        "S": ["grow"],
        "D1": ["good1", "bad1"],
        "D2": ["good2", "bad2"],
        "G": [],
        "Z": [],
    }
    step = {
        ("R", "build"): "S",
        ("R", "direct"): "D1",
        ("S", "grow"): "G",
        ("D1", "good1"): "D2",
        ("D1", "bad1"): "Z",
        ("D2", "good2"): "G",
        ("D2", "bad2"): "Z",
    }
    return make_world("structure_world", states, "R", actions,
                      enabled, step, {"G"})


def world_cyclic():
    """Cyclic Doob example: R has loop->R, build->S, poison->Z; S forced->G."""
    states = ["R", "S", "Z", "G"]
    actions = ["loop", "build", "poison", "c"]
    enabled = {"R": ["loop", "build", "poison"], "S": ["c"], "Z": [], "G": []}
    step = {
        ("R", "loop"): "R",
        ("R", "build"): "S",
        ("R", "poison"): "Z",
        ("S", "c"): "G",
    }
    return make_world("cyclic_world", states, "R", actions,
                      enabled, step, {"G"})


# --------------------------------------------------------------------------
# Analysis routines
# --------------------------------------------------------------------------

def report_choice():
    out = {}
    for m, g in ((2, 2), (3, 1)):
        w = world_choice(m, g)
        st = goal_stats_acyclic(w)
        q = st["q_e"]
        nmax = st["n_goal_words"]
        bmin = st["b_min"]
        # exact sandwich 1 <= bmin*q <= N_G
        prod = st["b_min_times_q"]
        assert F(1) <= prod <= F(nmax)
        # deterministic plan cost and conditional-baseline policy
        goal_hist = [h for h in st["histories"] if h[1] in w.goal]
        # conditional P_E(.|G): each ratio P/P_E = 1/q exactly
        cond = {}
        for word, x, prod_h, p_e in goal_hist:
            cond[word] = p_e / q
            assert cond[word] / p_e == 1 / q
        assert sum(cond.values(), F(0)) == 1
        out[f"choice_m{m}_g{g}"] = {
            "q": str(q),
            "q_W": str(st["q_w"]),
            "selection_info_bits_approx": log2_frac(F(1, 1) / q),
            "N_G": nmax,
            "b_min": bmin,
            "min_plan_bits_approx": log2_int(bmin),
            "sandwich_product_bmin_q": str(prod),
            "sandwich_exact_ok": bool(F(1) <= prod <= F(nmax)),
            "forced_goal_histories": {str(h[0]): str(h[3]) for h in goal_hist},
        }
    # deterministic plan waste example m=2,g=2 (two goal leaves)
    w = world_choice(2, 2)
    plan = ("build", "c1")
    pplan = terminal_prob_under_policy(
        w, "R", {"R": {"build": F(1), "poison1": F(0)},
                 "S": {"c1": F(1), "c2": F(0)}})
    row = pplan[0]
    word, x, p = row
    _, prod_h = word_endpoint(w, w.start, word)
    assert word == plan and p == 1 and prod_h == 4
    ratio = p * prod_h
    assert ratio == 4
    out["det_plan_build_c1"] = {
        "b": prod_h,
        "kl_bits_approx": log2_int(prod_h),
        "q": "1/2",
        "I_sel_bits_approx": 1.0,
        "identity_exact_multiplicative": "D_KL = log2(1/q) + D_KL(pi||P_E(.|G)); ratio 4 = 2*2",
    }
    return out


def report_trace():
    w = world_trace()
    H = legal_words(w, w.start, 2)
    # All length-2 words here are terminal? check
    assert all(not w.en(word_endpoint(w, w.start, x)[0]) for x in H)
    Icorr = global_independence(w, non_vacuous=True)
    Iold = global_independence(w, non_vacuous=False)
    assert ("a", "b") in Icorr and ("a", "c") not in Icorr
    assert ("a", "c") in Iold  # vacuity bug reproduced
    # swap 'a','c' would give illegal 'ca'
    try:
        word_endpoint(w, w.start, ("c", "a"))
        illegal_ca = False
    except ValueError:
        illegal_ca = True
    assert illegal_ca
    classes = trace_classes_from_relation(w, H, Icorr)
    classes_indexed = trace_classes_from_relation(w, H, {
        (a, b) for a in w.actions for b in w.actions
        if any(commutes_at(w, x, a, b)
               for x in reachable_states(w) if a in w.en(x) and b in w.en(x))
    })
    assert classes == classes_indexed
    masses = {}
    for cl in classes:
        m_e = class_mass_e(w, cl)
        masses["+".join("".join(wd) for wd in cl)] = {
            "words": ["".join(wd) for wd in cl],
            "size": len(cl),
            "P_E": str(m_e),
            "P_W": str(F(len(cl), len(H))),
            "P_T": str(F(1, len(classes))),
        }
    # Event E = trace class of ab
    E = next(cl for cl in classes if ("a", "b") in cl)
    pE = class_mass_e(w, E)
    pW = F(len(E), len(H))
    pT = F(1, len(classes))
    bmin_E = min(word_endpoint(w, w.start, x)[1] for x in E)
    excess = F(bmin_E) * pE  # = 3/2
    return {
        "I_corrected": sorted(map(list, Icorr)),
        "I_old_vacuous": sorted(map(list, Iold)),
        "ca_illegal_under_old_relation": illegal_ca,
        "classes": classes,
        "class_masses": masses,
        "event_trace_ab": {
            "P_E": str(pE), "P_W": str(pW), "P_T": str(pT),
            "I_sel_E_bits_approx": log2_frac(F(1, 1) / pE),
            "I_sel_W_bits_approx": log2_frac(F(1, 1) / pW),
            "I_sel_T_bits_approx": log2_frac(F(1, 1) / pT),
            "b_min_trace": bmin_E,
            "ordering_excess_b_min_times_PE": str(excess),
            "ordering_excess_bits_approx": log2_frac(excess),
        },
        "single_word_costs_bits_approx": {
            "ab": log2_int(word_endpoint(w, w.start, ("a", "b"))[1]),
            "ba": log2_int(word_endpoint(w, w.start, ("b", "a"))[1]),
            "ac": log2_int(word_endpoint(w, w.start, ("a", "c"))[1]),
        },
    }


def report_forced_branching():
    wf = world_forced(4)
    wb = world_branching(4, 2)
    sf = goal_stats_acyclic(wf)
    sb = goal_stats_acyclic(wb)
    return {
        "forced": {
            "q": str(sf["q_e"]), "n_words": sf["n_words"],
            "N_G": sf["n_goal_words"], "b_min": sf["b_min"],
            "selection_bits_approx": log2_frac(F(1, 1) / sf["q_e"]),
            "min_plan_bits_approx": log2_int(sf["b_min"]),
        },
        "branching": {
            "q": str(sb["q_e"]), "n_words": sb["n_words"],
            "N_G": sb["n_goal_words"], "b_min": sb["b_min"],
            "selection_bits_approx": log2_frac(F(1, 1) / sb["q_e"]),
            "min_plan_bits_approx": log2_int(sb["b_min"]),
        },
    }


def report_structure():
    w = world_structure()
    st = goal_stats_acyclic(w)
    q = st["q_e"]
    assert q == F(5, 8)
    # goal histories
    gh = [h for h in st["histories"] if h[1] in w.goal]
    assert {tuple(h[0]): h[3] for h in gh} == {
        ("build", "grow"): F(1, 2),
        ("direct", "good1", "good2"): F(1, 8),
    }
    # ablated/damaged R with build disabled: only direct path
    wd = world_structure()
    wd.enabled["R"] = ("direct",)  # damage: build pathway unavailable
    sd = goal_stats_acyclic(wd, "R")
    qd = sd["q_e"]
    assert qd == F(1, 4)
    # structure S is goal-forced
    ws = world_structure()
    ss = goal_stats_acyclic(ws, "S")
    qs = ss["q_e"]
    assert qs == F(1, 1)
    build_prod = branch_product_to_state(w, "R", "S")
    assert build_prod == 2
    # credits
    credit_damaged_prob = qs / qd                 # 4
    credit_damaged_bits = log2_frac(credit_damaged_prob)
    build_bits = log2_int(build_prod)
    net_damaged_bits = credit_damaged_bits - build_bits
    assert credit_damaged_prob == F(4, 1) and F(4) > F(build_prod)
    # versus undamaged R (rebuild option exists)
    credit_undamaged_prob = qs / q
    plan_credit_damaged = log2_int(sd["b_min"]) - log2_int(ss["b_min"])
    plan_credit_undamaged = log2_int(st["b_min"]) - log2_int(ss["b_min"])
    net_prob_factor_undamaged = credit_undamaged_prob / F(build_prod)
    net_prob_factor_damaged = credit_damaged_prob / F(build_prod)
    assert net_prob_factor_damaged == F(2, 1)   # +1 bit
    assert net_prob_factor_undamaged == F(4, 5)  # -log2(5/4) bits
    # support-level ablation: disable both build and direct
    wu = world_structure()
    wu.enabled["R"] = ()
    support_abl = goal_stats_acyclic(wu, "R")
    assert support_abl["n_goal_words"] == 0 and support_abl["n_words"] == 1
    return {
        "q": str(q),
        "min_plan_bits_approx": log2_int(st["b_min"]),
        "N_G": st["n_goal_words"],
        "goal_histories": {str(k): str(v) for k, v in
                           ((tuple(h[0]), h[3]) for h in gh)},
        "damaged_R_q": str(qd),
        "damaged_R_min_plan_bits_approx": log2_int(sd["b_min"]),
        "S_q": str(qs),
        "build_product_R_to_S": build_prod,
        "build_bits_approx": build_bits,
        "credit_prob_factor_damaged": str(credit_damaged_prob),
        "credit_bits_damaged_approx": credit_damaged_bits,
        "net_prob_factor_damaged": str(net_prob_factor_damaged),
        "net_bits_damaged_approx": log2_frac(net_prob_factor_damaged),
        "credit_prob_factor_undamaged_R": str(credit_undamaged_prob),
        "credit_bits_undamaged_R_approx": log2_frac(credit_undamaged_prob),
        "net_prob_factor_undamaged_R": str(net_prob_factor_undamaged),
        "net_bits_undamaged_R_approx": log2_frac(net_prob_factor_undamaged),
        "plan_credit_bits_damaged_approx": plan_credit_damaged,
        "net_plan_bits_damaged_approx": plan_credit_damaged - build_bits,
        "plan_credit_bits_undamaged_R_approx": plan_credit_undamaged,
        "net_plan_bits_undamaged_R_approx": plan_credit_undamaged - build_bits,
        "support_necessary_when_build_and_direct_disabled": True,
    }


def report_cyclic_doob():
    w = world_cyclic()
    d = doob_analysis(w)
    q = d["q"]
    assert q == F(1, 2)
    assert d["policy"]["R"]["build"] == F(2, 3)
    assert d["policy"]["R"]["loop"] == F(1, 3)
    assert d["policy"]["R"]["poison"] == F(0)
    assert d["policy"]["S"]["c"] == F(1)
    # deterministic shortest plan: R->S->G, product 3
    plan_prod = branch_product_to_state(w, "R", "G")
    assert plan_prod == 3
    # expected visits to R under pi_h: geometric success 2/3 -> 3/2
    visit_R = F(3, 2)
    per_step_kl_R_bits = F(2, 3)  # (2/3) log2 2 + (1/3) log2 1 = 2/3 bits
    assert visit_R * per_step_kl_R_bits == F(1, 1)  # log2(1/q)=1 bit
    return {
        "q": str(q),
        "h_R": str(d["h"]["R"]),
        "h_S": str(d["h"]["S"]),
        "policy_R": {k: str(v) for k, v in d["policy"]["R"].items()},
        "policy_S": {k: str(v) for k, v in d["policy"]["S"].items()},
        "selection_info_bits_approx": log2_frac(F(1, 1) / q),
        "shortest_plan_product": plan_prod,
        "shortest_plan_bits_approx": log2_int(plan_prod),
        "expected_visits_R": str(visit_R),
        "per_step_kl_R_bits_exact_here": str(per_step_kl_R_bits),
        "total_kl_bits_exact_here": "1 = log2(1/q)",
    }


def report_prior_and_baseline():
    # use choice m=2, g=1: q_R=1/2, q_S=1
    w = world_choice(2, 1)
    stR = goal_stats_acyclic(w, "R")
    stS = goal_stats_acyclic(w, "S")
    assert stR["q_e"] == F(1, 2) and stS["q_e"] == F(1, 1)
    mu = {"R": F(2, 3), "S": F(1, 3)}
    # total cost as log2 of a rational factor
    factor_S = (F(1, 1) / mu["S"]) * (F(1, 1) / stS["q_e"])  # 3
    factor_R = (F(1, 1) / mu["R"]) * (F(1, 1) / stR["q_e"])  # (3/2)*2 = 3
    assert factor_S == factor_R == F(3, 1)
    # uniform prior does not give the same total in this accounting
    mu_u = {"R": F(1, 2), "S": F(1, 2)}
    factor_S_u = (F(1, 1) / mu_u["S"]) * (F(1, 1) / stS["q_e"])
    factor_R_u = (F(1, 1) / mu_u["R"]) * (F(1, 1) / stR["q_e"])
    assert factor_S_u == F(2, 1) and factor_R_u == F(4, 1)
    # biased full-support baseline Q at R: 3/4 build, 1/4 poison
    q_pol = {"R": {"build": F(3, 4), "poison1": F(1, 4)}, "S": {"c1": F(1, 1)}}
    hs = terminal_prob_under_policy(w, "R", q_pol)
    qQ = sum((p for _, x, p in hs if x in w.goal), F(0))
    assert qQ == F(3, 4)
    # exact comparisons
    assert binary_kl_compare(F(3, 4), F(1, 2), F(6, 5)) == -1
    assert binary_kl_compare(F(4, 5), F(1, 2), F(6, 5)) == +1
    assert binary_kl_compare(F(1, 1), F(1, 2), F(6, 5)) == +1
    assert binary_kl_compare(F(1, 1), F(1, 2), F(2, 1)) == 0
    assert binary_kl_compare(F(1, 2), F(1, 2), F(1, 1)) == 0
    return {
        "prior_2_3_1_3": {
            "factor_start_S": str(factor_S),
            "factor_start_R_init_times_sel": str(factor_R),
            "total_bits_approx": log2_frac(factor_S),
            "exact_identity": "log2(3) = log2(3/2) + log2(2)",
        },
        "prior_uniform": {
            "factor_start_S": str(factor_S_u),
            "factor_start_R": str(factor_R_u),
            "not_equal": True,
        },
        "biased_baseline_Q": {
            "q_Q": str(qQ),
            "I_sel_Q_bits_approx": log2_frac(F(1, 1) / qQ),
            "I_sel_uniform_bits_approx": 1.0,
        },
        "budget_q_half_B_log2_6_5": {
            "p=3/4_feasible": True,
            "p=4/5_infeasible": True,
            "bracket": "3/4 < p_max(log2(6/5)) < 4/5",
            "p=1_feasible_at_B=1bit": False,
            "p=1_feasible_at_B=log2(2)=1bit": binary_kl_compare(F(1, 1), F(1, 2), F(2, 1)) == 0,
        },
    }


def report_rule_ablation():
    # choice m=2,g=2: delete build -> unreachable; delete poison -> q=1
    w = world_choice(2, 2)
    w_no_build = world_choice(2, 2)
    w_no_build.enabled["R"] = ("poison1",)
    st_nb = goal_stats_acyclic(w_no_build)
    assert st_nb["q_e"] == 0 and st_nb["n_goal_words"] == 0
    w_no_poison = world_choice(2, 2)
    w_no_poison.enabled["R"] = ("build",)
    st_np = goal_stats_acyclic(w_no_poison)
    assert st_np["q_e"] == 1
    # forced vs branching
    wf = world_forced(4)
    wb = world_branching(4, 2)
    sf = goal_stats_acyclic(wf)
    sb = goal_stats_acyclic(wb)
    assert sf["q_e"] == 1 and sb["q_e"] == F(1, 16)
    return {
        "choice_delete_build": {"goal_reachable": False, "q": "0"},
        "choice_delete_poison": {"q": str(st_np["q_e"]),
                                  "selection_bits_approx": 0.0},
        "choice_uniform_baseline_q": str(goal_stats_acyclic(w)["q_e"]),
        "forced_L4": {"q": str(sf["q_e"]),
                      "selection_bits_approx": 0.0,
                      "min_plan_bits_approx": log2_int(sf["b_min"])},
        "branching_L4_b2": {"q": str(sb["q_e"]),
                            "selection_bits_approx": log2_frac(F(1, 1) / sb["q_e"]),
                            "min_plan_bits_approx": log2_int(sb["b_min"])},
    }


def report_doob_acyclic_check():
    # Verify Doob policy equals conditional baseline for choice m=2,g=2
    w = world_choice(2, 2)
    d = doob_analysis(w)
    assert d["q"] == F(1, 2)
    # For every state with positive h, policy probabilities
    assert d["policy"]["R"]["build"] == F(1, 1)
    assert d["policy"]["R"]["poison1"] == F(0)
    assert d["policy"]["S"]["c1"] == F(1, 2)
    assert d["policy"]["S"]["c2"] == F(1, 2)
    # Conditional baseline P_E(.|G) on goal histories: 1/2,1/2
    st = goal_stats_acyclic(w)
    gh = [h for h in st["histories"] if h[1] in w.goal]
    q = st["q_e"]
    cond = {tuple(h[0]): h[3] / q for h in gh}
    assert cond == {("build", "c1"): F(1, 2), ("build", "c2"): F(1, 2)}
    # Under Doob policy, terminal distribution should match cond.
    pol = {"R": {"build": F(1), "poison1": F(0)},
           "S": {"c1": F(1, 2), "c2": F(1, 2)}}
    out = terminal_prob_under_policy(w, "R", pol)
    assert {tuple(wd): p for wd, x, p in out} == cond
    return {"doob_matches_P_E_conditional": True,
            "q": str(q), "kl_bits_approx": log2_frac(F(1, 1) / q)}


def main():
    report = {
        "choice": report_choice(),
        "trace": report_trace(),
        "forced_branching": report_forced_branching(),
        "structure": report_structure(),
        "cyclic_doob": report_cyclic_doob(),
        "doob_acyclic": report_doob_acyclic_check(),
        "prior_baseline_budget": report_prior_and_baseline(),
        "rule_ablation": report_rule_ablation(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
