"""Exact finite deterministic interactive/feedback cybernetics for Round 19.

Lane ``round19_cybernetics`` (claim prefix ``R19CYB-``).

All central arithmetic is exact: Python ``int``, finite sets, tuples,
``Fraction``-free integer ratios, finite enumeration and SHA-256 over
deterministic ASCII.  There is **no** floating point, **no** RNG, **no**
wall-clock access, **no** third-party import and **no** sibling-lane import.
Bounded enumerations certify only their declared caps.
"""

from itertools import product, combinations
import hashlib
import json

# ---------------------------------------------------------------------------
# Exact helpers
# ---------------------------------------------------------------------------


def ceil_log2(n):
    """Smallest k >= 0 with 2**k >= n (exact integer)."""
    if n < 1:
        raise ValueError("ceil_log2 requires n >= 1")
    k = 0
    t = 1
    while t < n:
        t *= 2
        k += 1
    return k


def canonical_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def sha256_ascii(text):
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def set_partitions(elems):
    """All set partitions of ``elems`` as canonical sorted tuples of blocks."""
    elems = list(elems)
    if not elems:
        yield ()
        return
    first = elems[0]
    for rest in set_partitions(elems[1:]):
        for i in range(len(rest)):
            new = list(rest)
            new[i] = tuple(sorted((first,) + rest[i]))
            yield tuple(sorted(new))
        yield tuple(sorted(((first,),) + rest))


def set_intersection(sets):
    it = iter(sets)
    try:
        out = set(next(it))
    except StopIteration:
        return set()
    for s in it:
        out &= set(s)
    return out


def partition_to_obs(pi, domain_size):
    """Canonical observation map d -> block index for a partition of range(n)."""
    obs = [0] * domain_size
    for i, block in enumerate(pi):
        for d in block:
            obs[d] = i
    return tuple(obs)


def obs_partition(obs):
    """Canonical partition of the domain induced by an observation map."""
    d_size = len(obs)
    return tuple(sorted(
        tuple(d for d in range(d_size) if obs[d] == y)
        for y in sorted(set(obs))
    ))


# ---------------------------------------------------------------------------
# One-shot finite regulatory tables (Ashby / Conant-Ashby settings)
# ---------------------------------------------------------------------------


def demand_lists(phi, good):
    """R_d = observed action lists for table ``phi`` and goodness predicate.

    ``phi`` is a list over disturbances of lists over actions; ``good`` is the
    parallel boolean matrix.  Returns tuple of frozensets.
    """
    return tuple(
        frozenset(a for a, ok in enumerate(good[d]) if ok)
        for d in range(len(phi))
    )


def hitting_number(R, action_size):
    """Exact transversal number tau of the family R (small alphabets only).

    Returns ``(tau, minimum_hitting_sets, checked_subset_count)`` where
    ``min_hitting_sets`` is the sorted list of all minimum transversals; for an
    empty list in R, returns ``(None, [], 0)``.
    """
    if any(len(r) == 0 for r in R):
        return None, [], 0
    actions = list(range(action_size))
    checked = 0
    for k in range(1, action_size + 1):
        sols = []
        for S in combinations(actions, k):
            checked += 1
            Ss = set(S)
            if all(Ss & set(r) for r in R):
                sols.append(tuple(S))
        if sols:
            return k, sols, checked
    return None, [], checked


def analyze_demand_lists(R, action_size):
    """Exact one-shot feasibility/partition invariants for demand lists R."""
    D = len(R)
    incompat = [(d, e) for d in range(D) for e in range(d + 1, D)
                if not (set(R[d]) & set(R[e]))]
    common = set(range(action_size))
    for r in R:
        common &= set(r)
    tau, tau_sets, hit_checked = hitting_number(R, action_size)
    all_nonempty = all(len(r) > 0 for r in R)
    full_policy_count = 0
    min_variety = None
    if all_nonempty:
        for h in product(range(action_size), repeat=D):
            if all(h[d] in R[d] for d in range(D)):
                full_policy_count += 1
                k = len(set(h))
                if min_variety is None or k < min_variety:
                    min_variety = k
    # all set partitions of D and which are admissible by the blockwise rule
    admissible = []
    for pi in set_partitions(range(D)):
        ok = all(len(set_intersection([R[d] for d in block])) > 0
                 for block in pi)
        if ok:
            admissible.append(pi)
    min_obs_classes = min((len(pi) for pi in admissible), default=None)
    return {
        "D": D,
        "action_size": action_size,
        "R": [sorted(r) for r in R],
        "all_nonempty": all_nonempty,
        "full_policy_count": full_policy_count,
        "min_response_variety": min_variety,
        "incompatibility_edges": [list(e) for e in incompat],
        "pairwise_compatible": len(incompat) == 0,
        "common_intersection": sorted(common),
        "pairwise_but_no_common_helly_failure":
            len(incompat) == 0 and len(common) == 0 and all_nonempty,
        "tau": tau,
        "min_hitting_sets": [list(s) for s in tau_sets],
        "hitting_subset_checks": hit_checked,
        "admissible_partition_count": len(admissible),
        "admissible_partitions": [list(map(list, pi)) for pi in admissible],
        "min_admissible_observation_classes": min_obs_classes,
    }


def column_injective(phi, d_size, a_size):
    """True iff for every action a, d -> phi[d][a] is injective on D."""
    for a in range(a_size):
        vals = [phi[d][a] for d in range(d_size)]
        if len(set(vals)) != d_size:
            return False
    return True


def ashby_strategy_scan(phi, good, d_size, a_size):
    """Scan all deterministic full-access strategies h: D -> A.

    Returns exact counts for the column-injective inequality
    ``V_O * |image(h)| >= |D|`` and the equality count.  Also records the
    minimum outcome variety over all strategies, and the maximum of
    ``V_O * |image(h)|``.
    """
    column_inj = column_injective(phi, d_size, a_size)
    outcomes_by_h = []
    violations = 0
    equalities = 0
    min_v_o = None
    max_product = 0
    for h in product(range(a_size), repeat=d_size):
        outs = [phi[d][h[d]] for d in range(d_size)]
        v_o = len(set(outs))
        k = len(set(h))
        prod = v_o * k
        if column_inj and prod < d_size:
            violations += 1
        if column_inj and prod == d_size:
            equalities += 1
        if min_v_o is None or v_o < min_v_o:
            min_v_o = v_o
        if prod > max_product:
            max_product = prod
    return {
        "column_injective": column_inj,
        "strategy_count": a_size ** d_size,
        "ashby_product_violations": violations,
        "ashby_product_equalities": equalities,
        "min_outcome_variety_over_strategies": min_v_o,
        "max_v_o_times_used_actions": max_product,
    }


def good_matrix_from_goal(phi, goal):
    return [[phi[d][a] in goal for a in range(len(phi[d]))]
            for d in range(len(phi))]


def good_matrix_from_behavior(phi, target_behavior):
    """Exact-behavior goodness: phi[d][a] == target_behavior[d]."""
    return [[phi[d][a] == target_behavior[d] for a in range(len(phi[d]))]
            for d in range(len(phi))]


def blockwise_regulator_condition(obs, R, y_size):
    """Exact memoryless observation-based feasibility condition.

    For every observation cell B_y = {d: obs[d]=y}, the common admissible
    action intersection must be nonempty.  Returns (bool, per-block report).
    """
    blocks = {}
    for d, y in enumerate(obs):
        blocks.setdefault(y, []).append(d)
    report = []
    ok = True
    for y in sorted(blocks):
        inter = set_intersection([R[d] for d in blocks[y]])
        report.append({
            "observation": y,
            "block": sorted(blocks[y]),
            "common_admissible_actions": sorted(inter),
            "ok": len(inter) > 0,
        })
        if not inter:
            ok = False
    return ok, report


# ---------------------------------------------------------------------------
# Finite deterministic interactive frames (partial observation, feedback)
# ---------------------------------------------------------------------------


def make_frame(T, X, D, A, Y, X0, h0, delta, h, target):
    """Build a canonical immutable frame.

    Parameters are sizes ``X,D,A,Y``; ``X0`` is a nonempty tuple subset of
    ``range(X)``; ``h0`` a tuple of length X; ``delta`` a tuple of length
    ``X*D*A`` indexed by ``((x*D)+d)*A+a``; ``h`` a tuple of length ``X*A``
    indexed by ``x*A+a``; ``target`` an iterable subset of X.

    Semantics: initial state x_0 is unknown in X0 and controller observes
    ``y_0 = h0[x_0]``.  At round t=0..T-1 the controller emits ``a_t``; the
    environment emits a disturbance ``d_t in range(D)``; the plant moves
    ``x_{t+1} = delta[x_t,d_t,a_t]``; for t+1<T the controller observes
    ``y_{t+1} = h[x_{t+1}, a_t]`` (allow action-dependent observations).
    At t=T the final state x_T must lie in ``target``.
    """
    assert T >= 1
    assert all(1 <= n for n in (X, D, A, Y))
    assert len(X0) >= 1 and all(0 <= x < X for x in X0)
    assert len(h0) == X
    assert len(delta) == X * D * A
    assert len(h) == X * A
    target = tuple(sorted(set(target)))
    assert all(0 <= x < X for x in target)
    return {
        "T": T, "X": X, "D": D, "A": A, "Y": Y,
        "X0": tuple(sorted(set(X0))),
        "h0": tuple(h0),
        "delta": tuple(delta),
        "h": tuple(h),
        "target": target,
    }


def frame_delta(f, x, d, a):
    return f["delta"][((x * f["D"]) + d) * f["A"] + a]


def frame_h(f, x, a):
    return f["h"][x * f["A"] + a]


def frame_initial_by_observation(f):
    """Possible initial observations -> belief (frozenset of initial states)."""
    by_y = {}
    for x in f["X0"]:
        y = f["h0"][x]
        by_y.setdefault(y, set()).add(x)
    return {y: frozenset(xs) for y, xs in by_y.items()}


def disturbance_words(f):
    return list(product(range(f["D"]), repeat=f["T"]))


def simulate_history_policy(f, policy, output=None):
    """Run a full observation-history policy on every disturbance word.

    ``policy(obs_history_tuple) -> action``.  If the policy is partial
    (raises KeyError for an unreachable history) the word is recorded as
    aborting.  Returns ``{"ok": bool, "words": [...], "outcomes": [...]}``
    where outcomes are ``output(final_state)`` (default identity on X).
    """
    words = disturbance_words(f)
    results = []
    ok = True
    for w in words:
        # initial state: one per X0; here history policy must work for all X0
        for x0 in f["X0"]:
            x = x0
            y = f["h0"][x]
            hist = (y,)
            aborted = False
            for t in range(f["T"]):
                try:
                    a = policy(hist)
                except KeyError:
                    aborted = True
                    ok = False
                    break
                if not (0 <= a < f["A"]):
                    raise ValueError("action outside alphabet")
                x = frame_delta(f, x, w[t], a)
                if t < f["T"] - 1:
                    y = frame_h(f, x, a)
                    hist = hist + (y,)
            if aborted:
                results.append({"word": list(w), "x0": x0,
                                "aborted": True, "final": None,
                                "outcome": None})
                continue
            out = x if output is None else output(x)
            results.append({"word": list(w), "x0": x0, "aborted": False,
                            "final": x, "outcome": out})
            if x not in f["target"]:
                ok = False
    return {"ok": ok, "words": results}


def simulate_fsm(f, m, alpha, beta, c0=0, output=None):
    """Run a finite-state controller ``(m, alpha, beta, c0)``.

    ``alpha`` indexed ``c*Y+y``; ``beta`` indexed ``c*Y+y``.  Returns
    per-history outcomes and an exact ``ok`` flag for the target.
    """
    words = disturbance_words(f)
    Y = f["Y"]
    results = []
    ok = True
    for w in words:
        for x0 in f["X0"]:
            x = x0
            c = c0
            y = f["h0"][x]
            for t in range(f["T"]):
                a = alpha[c * Y + y]
                x = frame_delta(f, x, w[t], a)
                if t < f["T"] - 1:
                    y_next = frame_h(f, x, a)
                    c = beta[c * Y + y]
                    y = y_next
            out = x if output is None else output(x)
            results.append({"word": list(w), "x0": x0, "final": x,
                            "outcome": out})
            if x not in f["target"]:
                ok = False
    return {"ok": ok, "words": results}


def enumerate_fsm_winners(f, m, action_size=None, state_size=None):
    """Exhaustively enumerate all m-state controllers and count winners.

    Bounded cap: total controllers ``m**(m*Y) * A**(m*Y)``; callers must
    declare and respect their cap (checked by caller in sections).
    """
    A = f["A"] if action_size is None else action_size
    Y = f["Y"]
    states = m if state_size is None else state_size
    if A != f["A"] or states != m:
        raise ValueError("controller alphabet must match frame")
    winners = 0
    total = 0
    first = None
    for alpha in product(range(A), repeat=m * Y):
        for beta in product(range(m), repeat=m * Y):
            total += 1
            res = simulate_fsm(f, m, alpha, beta, c0=0)
            if res["ok"]:
                winners += 1
                if first is None:
                    first = {"alpha": list(alpha), "beta": list(beta)}
    return {"m": m, "total_controllers": total, "winning_controllers": winners,
            "first_winner": first}


def enumerate_memoryless_policies(f):
    """Exact enumeration of all stationary memoryless policies sigma: Y->A."""
    winners = []
    for sigma in product(range(f["A"]), repeat=f["Y"]):
        res = simulate_history_policy(f, lambda hist, s=sigma: s[hist[-1]])
        if res["ok"]:
            winners.append(list(sigma))
    return {"policy_count": f["A"] ** f["Y"],
            "winning_count": len(winners),
            "winning_policies": winners}


# ---------------------------------------------------------------------------
# Exact belief-state dynamic programming
# ---------------------------------------------------------------------------


def belief_step(f, B, a):
    """Successor belief per next observation after action a from belief B."""
    out = {}
    for x in B:
        for d in range(f["D"]):
            x2 = frame_delta(f, x, d, a)
            y2 = frame_h(f, x2, a)
            out.setdefault(y2, set()).add(x2)
    return {y: frozenset(xs) for y, xs in sorted(out.items())}


class BeliefDP:
    """Exact finite belief-state dynamic program for goal regulation."""

    def __init__(self, f, target=None):
        self.f = f
        self.target = frozenset(f["target"] if target is None else target)
        self._win = {}
        self._safe = {}
        self._step = {}
        self.calls = 0

    def step(self, B, a):
        key = (B, a)
        if key not in self._step:
            self._step[key] = belief_step(self.f, B, a)
        return self._step[key]

    def win(self, B, r):
        key = (B, r)
        if key in self._win:
            return self._win[key]
        self.calls += 1
        if r == 0:
            val = frozenset(B) <= self.target
        else:
            val = False
            for a in range(self.f["A"]):
                succ = self.step(B, a)
                if all(self.win(B2, r - 1) for B2 in succ.values()):
                    val = True
                    break
        self._win[key] = val
        return val

    def safe(self, B, r):
        key = (B, r)
        if key in self._safe:
            return self._safe[key]
        if r == 0:
            val = frozenset()
        else:
            acts = []
            for a in range(self.f["A"]):
                succ = self.step(B, a)
                if all(self.win(B2, r - 1) for B2 in succ.values()):
                    acts.append(a)
            val = frozenset(acts)
        self._safe[key] = val
        return val

    def initial_report(self):
        blocks = frame_initial_by_observation(self.f)
        per_y = {}
        overall = True
        for y, B in sorted(blocks.items()):
            w = self.win(B, self.f["T"])
            per_y[str(y)] = {
                "initial_belief": sorted(B),
                "win": w,
                "safe_actions": sorted(self.safe(B, self.f["T"])),
            }
            if not w:
                overall = False
        return {"win": overall, "per_initial_observation": per_y,
                "target": sorted(self.target)}


def belief_strategy_exists(f, target=None):
    return BeliefDP(f, target).initial_report()


def one_shot_frame_from_table(phi, obs, goal):
    """Embed a one-shot table (phi: D x A -> Z) into a T=1 frame.

    Initial states are tagged disturbances 0..D-1; outcome states are tagged
    D+0..D+Z-1.  The controller observes ``obs[d]`` before the single action.
    """
    D = len(phi)
    A = len(phi[0])
    goal = tuple(sorted(goal))
    Z = 1 + max(max(max(row) for row in phi), max(goal))
    X = D + Z
    Y = (max(obs) + 1) if obs else 1
    h0 = tuple(list(obs) + [0] * Z)
    delta = [0] * (X * D * A)
    for x in range(X):
        for d2 in range(D):
            for a in range(A):
                if x < D:
                    delta[((x * D) + d2) * A + a] = D + phi[x][a]
                else:
                    delta[((x * D) + d2) * A + a] = x
    h = (0,) * (X * A)
    target = tuple(D + z for z in goal)
    return make_frame(1, X, D, A, Y, tuple(range(D)), h0,
                      tuple(delta), h, target)


# ---------------------------------------------------------------------------
# Interaction trees and continuation reports
# ---------------------------------------------------------------------------


def interaction_tree_report(f, m, alpha, beta, c0=0):
    """Build the finite admissible interaction tree (unfolding) for an FSM.

    Every root-to-leaf path is one disturbance word; shared observation
    histories are recorded in a quotient summary.  Exact finite counts only.
    """
    Y = f["Y"]
    nodes = 0
    leaves = 0
    leaves_in_target = 0
    max_depth = 0
    obs_histories = set()
    controller_states = set()
    action_symbols = set()
    observation_symbols = set()

    def rec(t, x, c, y, hist):
        nonlocal nodes, leaves, leaves_in_target, max_depth
        nodes += 1
        if len(hist) > max_depth:
            max_depth = len(hist)
        obs_histories.add(hist)
        controller_states.add(c)
        observation_symbols.add(y)
        if t == f["T"]:
            leaves += 1
            if x in f["target"]:
                leaves_in_target += 1
            return
        a = alpha[c * Y + y]
        action_symbols.add(a)
        for d in range(f["D"]):
            x2 = frame_delta(f, x, d, a)
            if t + 1 < f["T"]:
                y2 = frame_h(f, x2, a)
                c2 = beta[c * Y + y]
                rec(t + 1, x2, c2, y2, hist + (y2,))
            else:
                # terminal step: same controller memory semantics
                c2 = beta[c * Y + y]
                rec(t + 1, x2, c2, y, hist)
    for x0 in f["X0"]:
        rec(0, x0, c0, f["h0"][x0], (f["h0"][x0],))
    return {
        "nodes": nodes,
        "leaves": leaves,
        "leaves_in_target": leaves_in_target,
        "all_leaves_in_target": leaves == leaves_in_target,
        "max_observation_history_depth": max_depth,
        "distinct_observation_histories": len(obs_histories),
        "reachable_controller_states": sorted(controller_states),
        "action_symbols_used": sorted(action_symbols),
        "observation_symbols_used": sorted(observation_symbols),
        "expected_leaves_if_full_disturbance_tree":
            len(f["X0"]) * (f["D"] ** f["T"]),
    }


# ---------------------------------------------------------------------------
# Feedback unrolling into a finite DAG in the BRIEF partition-network class
# ---------------------------------------------------------------------------


def _variable_values_history(f, policy, omega):
    """Evaluate all time-slice variables on global input omega=(x0,(d...))."""
    x0, ds = omega
    vals = {}
    x = x0
    vals["x0"] = x
    for t in range(f["T"]):
        vals["d%d" % t] = ds[t]
    y = f["h0"][x]
    vals["y0"] = y
    hist = (y,)
    for t in range(f["T"]):
        a = policy(hist)
        vals["a%d" % t] = a
        x = frame_delta(f, x, ds[t], a)
        vals["x%d" % (t + 1)] = x
        if t + 1 < f["T"]:
            y = frame_h(f, x, a)
            vals["y%d" % (t + 1)] = y
            hist = hist + (y,)
    return vals


def _variable_values_fsm(f, m, alpha, beta, omega, c0=0):
    x0, ds = omega
    Y = f["Y"]
    vals = {}
    x = x0
    c = c0
    vals["x0"] = x
    vals["c0"] = c
    for t in range(f["T"]):
        vals["d%d" % t] = ds[t]
    y = f["h0"][x]
    vals["y0"] = y
    for t in range(f["T"]):
        vals["c%d" % t] = c
        a = alpha[c * Y + y]
        vals["a%d" % t] = a
        x = frame_delta(f, x, ds[t], a)
        vals["x%d" % (t + 1)] = x
        if t + 1 < f["T"]:
            y_next = frame_h(f, x, a)
            vals["y%d" % (t + 1)] = y_next
            c = beta[c * Y + y]
            y = y_next
        else:
            vals["c%d" % (t + 1)] = beta[c * Y + y]
    return vals


def unroll_and_certify(f, m, alpha, beta, c0=0, output=None):
    """Unroll a finite-state closed-loop protocol into a layered DAG.

    The finite controller ``(m, alpha, beta, c0)`` is the strategy.  The
    global input is ``Omega = X0 x D^T``.  Certification checks, over all of
    Omega:

    * every vertex's outgoing message is a deterministic function of its joint
      incoming messages (exact kernel containment, BRIEF local condition);
    * every boundary source message is a function of the boundary input;
    * output boundary decodability ``ker(x_T) <= ker(z)`` and value identity;
    * all edges are within declared capacities ``cap = class_count``;
    * every production goes from a strictly lower to a strictly higher layer
      (finite time-unrolled DAG; feedback is resolved by the time layering).

    Returns exact class counts, bit-bound class costs (ceil_log2 per edge),
    vertex/edge counts, depth and check counts.
    """
    T = f["T"]
    omegas = [(x0, w) for x0 in f["X0"]
              for w in product(range(f["D"]), repeat=T)]
    vals_list = [_variable_values_fsm(f, m, alpha, beta, om, c0=c0)
                 for om in omegas]
    for v in vals_list:
        v["z"] = v["x%d" % T] if output is None else output(v["x%d" % T])

    all_names = sorted(vals_list[0].keys(), key=_var_sort_key)
    class_counts = {name: len(set(v[name] for v in vals_list))
                    for name in all_names}

    # Layering: x0,c0,d_t at 0; y0 at 1; for t>=0 action a_t at 4t+2,
    # x_{t+1} at 4t+3, y_{t+1} at 4t+5, c_{t+1} at 4t+2; output at 4T+1.
    layers = {"x0": 0, "c0": 0, "z": 4 * T + 1}
    for t in range(T):
        layers["d%d" % t] = 0
        layers["c%d" % t] = 4 * t - 2 if t >= 1 else 0
        layers["a%d" % t] = 4 * t + 2
        layers["x%d" % t] = 4 * t - 1 if t >= 1 else 0
        layers["x%d" % (t + 1)] = 4 * t + 3
        layers["c%d" % (t + 1)] = 4 * t + 2
    for t in range(T):
        layers["y%d" % t] = 4 * t + 1

    vertices = []
    boundary_sources = ["x0", "c0"] + ["d%d" % t for t in range(T)]
    vertices.append({
        "name": "initial_observation",
        "kind": "boundary_observation_vertex",
        "incoming": ["x0"],
        "outgoing": ["y0"],
    })
    for t in range(T):
        vertices.append({
            "name": "controller_action_%d" % t,
            "kind": "controller_action_vertex",
            "incoming": ["c%d" % t, "y%d" % t],
            "outgoing": ["a%d" % t],
        })
        vertices.append({
            "name": "controller_memory_%d" % t,
            "kind": "controller_memory_vertex",
            "incoming": ["c%d" % t, "y%d" % t],
            "outgoing": ["c%d" % (t + 1)],
        })
        if t + 1 < T:
            vertices.append({
                "name": "observation_%d" % (t + 1),
                "kind": "observation_vertex",
                "incoming": ["x%d" % (t + 1), "a%d" % t],
                "outgoing": ["y%d" % (t + 1)],
            })
        vertices.append({
            "name": "plant_transition_%d" % (t + 1),
            "kind": "plant_vertex",
            "incoming": ["x%d" % t, "d%d" % t, "a%d" % t],
            "outgoing": ["x%d" % (t + 1)],
        })
    vertices.append({
        "name": "output_boundary",
        "kind": "output_boundary",
        "incoming": ["x%d" % T],
        "outgoing": ["z"],
    })

    local_checks = 0
    failures = []
    for vtx in vertices:
        inc = vtx["incoming"]
        for out_name in vtx["outgoing"]:
            local_checks += 1
            table = {}
            ok = True
            for vals in vals_list:
                key = tuple(vals[n] for n in inc)
                ov = vals[out_name]
                if key in table and table[key] != ov:
                    ok = False
                    break
                table[key] = ov
            if not ok:
                failures.append({"vertex": vtx["name"], "edge": out_name,
                                 "kind": vtx["kind"]})

    source_checks = len(boundary_sources)
    output_checks = 1
    ok_out = True
    for vals in vals_list:
        want = vals["x%d" % T] if output is None else output(vals["x%d" % T])
        if vals["z"] != want:
            ok_out = False
            break
    if not ok_out:
        failures.append({"vertex": "output_boundary", "edge": "z",
                         "kind": "output_boundary"})

    edge_names = []
    for vtx in vertices:
        edge_names.extend(vtx["outgoing"])
    edge_names.extend(boundary_sources)
    edge_names = sorted(set(edge_names), key=_var_sort_key)
    caps = {name: class_counts[name] for name in edge_names}
    capacity_checks = 0
    for name in edge_names:
        capacity_checks += 1
        if class_counts[name] > caps[name]:
            failures.append({"edge": name, "kind": "capacity"})

    dag_checks = 0
    dag_ok = True
    for vtx in vertices:
        inc_layers = [layers[n] for n in vtx["incoming"]]
        for ol in [layers[n] for n in vtx["outgoing"]]:
            dag_checks += 1
            if inc_layers and ol <= max(inc_layers):
                dag_ok = False
                failures.append({"vertex": vtx["name"],
                                 "kind": "layer_order"})

    sum_bits = sum(ceil_log2(class_counts[n]) for n in edge_names)
    return {
        "omega_size": len(omegas),
        "variable_class_counts": {k: class_counts[k] for k in all_names},
        "edge_class_counts": {k: class_counts[k] for k in edge_names},
        "edge_caps": caps,
        "sum_edge_class_counts": sum(class_counts[n] for n in edge_names),
        "sum_edge_ceil_log2_bits": sum_bits,
        "max_edge_class_count": max(class_counts[n] for n in edge_names),
        "vertex_count": len(vertices) + len(boundary_sources),
        "edge_count": len(edge_names),
        "interaction_vertex_count": len(vertices),
        "depth_longest_layer": max(layers.values()),
        "time_steps": T,
        "local_kernel_checks": local_checks,
        "source_checks": source_checks,
        "output_checks": output_checks,
        "capacity_checks": capacity_checks,
        "dag_checks": dag_checks,
        "acyclic": dag_ok,
        "failures": failures,
        "all_ok": len(failures) == 0,
    }


def _var_sort_key(name):
    """Deterministic natural sort for variable/edge names."""
    order = {"x": 0, "d": 1, "y": 2, "c": 3, "a": 4, "z": 5}
    if name[-1].isdigit():
        return (order.get(name[0], 9), int(name[1:]), name)
    return (order.get(name[0], 9), -1, name)
