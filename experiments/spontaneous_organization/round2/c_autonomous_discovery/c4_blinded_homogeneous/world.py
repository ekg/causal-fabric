"""Exact finite homogeneous pair-event worlds for C4 Round-2 blinded discovery.

Stdlib only.  A world is U=(n, E, K, x0):
  * n interchangeable binary sites (Q={0,1});
  * supplied connected edge set E (potential connectivity), no generated edges;
  * one swap-equivariant pair kernel K applied uniformly to every selected edge;
  * initial state x0;
  * a transition selects an edge uniformly from E and applies K to its endpoints.

No site/index/degree/root/role/target dependence occurs in K.  All truth
computations use exact Fraction arithmetic and the full finite Markov support.
"""
from __future__ import annotations

from collections import deque
from fractions import Fraction
import itertools
import math
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

Q = (0, 1)
State = int  # bitmask, bit i = site i


# ---------------------------------------------------------------------------
# Kernels
# ---------------------------------------------------------------------------

def _dist(entries: Dict[Tuple[int, int], Tuple[Fraction, ...]]) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    return {(a, b): {(c, d): p for (c, d), p in row.items() if p} for (a, b), row in entries.items()}


def kernel_from_rows(rows: Dict[Tuple[int, int], Dict[Tuple[int, int], Any]]) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    out: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]] = {}
    for (a, b), row in rows.items():
        out[(a, b)] = {}
        for (c, d), p in row.items():
            q = p if isinstance(p, Fraction) else Fraction(p)
            if q:
                out[(a, b)][(c, d)] = q
    validate_kernel(out)
    return out


def validate_kernel(K: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]) -> None:
    for a in Q:
        for b in Q:
            row = K.get((a, b), {})
            total = sum(row.values(), Fraction(0))
            if total != 1:
                raise ValueError(f"kernel row {a},{b} sums to {total}, not 1")
            for (c, d), p in row.items():
                if c not in Q or d not in Q or p < 0:
                    raise ValueError(f"bad output {c},{d}:{p} for input {a},{b}")
                q = K.get((b, a), {}).get((d, c), Fraction(0))
                if q != p:
                    raise ValueError(
                        f"swap equivariance fails for {(a,b)}->{(c,d)}={p} vs {(b,a)}->{(d,c)}={q}"
                    )


def kernel_signature(K: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]) -> Tuple:
    return tuple(
        sorted(
            (a, b, c, d, p.numerator, p.denominator)
            for (a, b), row in K.items()
            for (c, d), p in row.items()
            if p
        )
    )


def kernel_mixture(K1: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]],
                   K2: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]],
                   p2: Fraction) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    p1 = 1 - p2
    out: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]] = {}
    for a in Q:
        for b in Q:
            keys = set(K1[(a, b)]) | set(K2[(a, b)])
            out[(a, b)] = {}
            for key in keys:
                q = p1 * K1[(a, b)].get(key, Fraction(0)) + p2 * K2[(a, b)].get(key, Fraction(0))
                if q:
                    out[(a, b)][key] = q
    validate_kernel(out)
    return out


def make_voter_kernel() -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(a, b): Fraction(1)}
            else:
                rows[(a, b)] = {(0, 0): Fraction(1, 2), (1, 1): Fraction(1, 2)}
    return kernel_from_rows(rows)


def make_split_kernel() -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(0, 1): Fraction(1, 2), (1, 0): Fraction(1, 2)}
            else:
                rows[(a, b)] = {(a, b): Fraction(1)}
    return kernel_from_rows(rows)


def make_biased_voter_kernel() -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    rows = {}
    for a in Q:
        for b in Q:
            if a == b:
                rows[(a, b)] = {(a, b): Fraction(1)}
            else:
                rows[(a, b)] = {(0, 0): Fraction(1, 3), (1, 1): Fraction(2, 3)}
    return kernel_from_rows(rows)


def make_noisy_kernel(base: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]], eps: Fraction) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    reset = make_random_reset_kernel()
    return kernel_mixture(base, reset, eps)


def make_random_reset_kernel() -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    p = Fraction(1, 4)
    rows = {(a, b): {(c, d): p for c in Q for d in Q} for a in Q for b in Q}
    return kernel_from_rows(rows)


def make_structural_kernel(eq0: str, eq1: str, mixed: str) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    """Binary structural kernel from the G36 family (homogeneous_universe.py G36)."""
    rows: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]] = {}

    def equal_outputs(value: int, op: str) -> Dict[Tuple[int, int], Fraction]:
        other = 1 - value
        if op == "S":
            return {(value, value): Fraction(1)}
        if op == "F":
            return {(other, other): Fraction(1)}
        if op == "X":
            return {(value, other): Fraction(1, 2), (other, value): Fraction(1, 2)}
        raise ValueError(op)

    for a in Q:
        rows[(a, a)] = equal_outputs(a, eq0 if a == 0 else eq1)
    if mixed == "stay":
        rows[(0, 1)] = {(0, 1): Fraction(1)}
        rows[(1, 0)] = {(1, 0): Fraction(1)}
    elif mixed == "swap":
        rows[(0, 1)] = {(1, 0): Fraction(1)}
        rows[(1, 0)] = {(0, 1): Fraction(1)}
    elif mixed == "copy0":
        rows[(0, 1)] = {(0, 0): Fraction(1)}
        rows[(1, 0)] = {(0, 0): Fraction(1)}
    elif mixed == "copy1":
        rows[(0, 1)] = {(1, 1): Fraction(1)}
        rows[(1, 0)] = {(1, 1): Fraction(1)}
    else:
        raise ValueError(mixed)
    return kernel_from_rows(rows)


def all_g36_kernels() -> List[Tuple[str, Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]]]:
    out = []
    for eq0 in ("S", "F", "X"):
        for eq1 in ("S", "F", "X"):
            for mixed in ("stay", "swap", "copy0", "copy1"):
                out.append((f"{eq0}{eq1}-{mixed}", make_structural_kernel(eq0, eq1, mixed)))
    return out


def training_rule_table() -> Dict[str, Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]]:
    rules = {
        "stay": kernel_from_rows({(a, b): {(a, b): Fraction(1)} for a in Q for b in Q}),
        "all0": kernel_from_rows({(a, b): {(0, 0): Fraction(1)} for a in Q for b in Q}),
        "all1": kernel_from_rows({(a, b): {(1, 1): Fraction(1)} for a in Q for b in Q}),
        "copy0": kernel_from_rows({
            (0, 0): {(0, 0): Fraction(1)}, (1, 1): {(1, 1): Fraction(1)},
            (0, 1): {(0, 0): Fraction(1)}, (1, 0): {(0, 0): Fraction(1)},
        }),
        "copy1": kernel_from_rows({
            (0, 0): {(0, 0): Fraction(1)}, (1, 1): {(1, 1): Fraction(1)},
            (0, 1): {(1, 1): Fraction(1)}, (1, 0): {(1, 1): Fraction(1)},
        }),
        "flipboth": kernel_from_rows({
            (0, 0): {(1, 1): Fraction(1)}, (1, 1): {(0, 0): Fraction(1)},
            (0, 1): {(0, 1): Fraction(1)}, (1, 0): {(1, 0): Fraction(1)},
        }),
        "swap": kernel_from_rows({
            (0, 0): {(0, 0): Fraction(1)}, (1, 1): {(1, 1): Fraction(1)},
            (0, 1): {(1, 0): Fraction(1)}, (1, 0): {(0, 1): Fraction(1)},
        }),
        "complement": kernel_from_rows({
            (a, b): {(1 - a, 1 - b): Fraction(1)} for a in Q for b in Q
        }),
    }
    base = rules["stay"]
    rules["noisy_stay"] = make_noisy_kernel(base, Fraction(1, 4))
    for name, K in rules.items():
        validate_kernel(K)
    return rules


def heldout_rule_table(seed: int = 20270101) -> Dict[str, Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]]:
    train = training_rule_table()
    rules = {
        "voter": make_voter_kernel(),
        "split": make_split_kernel(),
        "biased_voter": make_biased_voter_kernel(),
        "noisy_copy1": make_noisy_kernel(train["copy1"], Fraction(1, 4)),
    }
    excluded = {kernel_signature(K) for K in train.values()}
    excluded.add(kernel_signature(rules["split"]))
    # Pool of unique G36 kernels not equal to any excluded kernel.
    pool: List[Tuple[str, Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]]] = []
    seen = set()
    for name, K in all_g36_kernels():
        sig = kernel_signature(K)
        if sig in excluded or sig in seen:
            continue
        seen.add(sig)
        pool.append((name, K))
    import random
    rng = random.Random(seed)
    sample = rng.sample(pool, 2)
    rules["random_structural_a"] = sample[0][1]
    rules["random_structural_b"] = sample[1][1]
    rules["_random_structural_source"] = sample  # internal metadata, not a world rule
    for name, K in rules.items():
        if not name.startswith("_"):
            validate_kernel(K)
    return rules


def kernel_spec_for_world(rule_name: str) -> Dict[str, Any]:
    """Return serializable kernel spec (name plus explicit table)."""
    if rule_name in training_rule_table():
        K = training_rule_table()[rule_name]
    else:
        K = heldout_rule_table()[rule_name]
    return {
        "name": rule_name,
        "table": serialize_kernel(K),
    }


def serialize_kernel(K: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]) -> List[List[Any]]:
    rows = []
    for a in Q:
        for b in Q:
            for (c, d), p in sorted(K[(a, b)].items()):
                rows.append([a, b, c, d, p.numerator, p.denominator])
    return rows


def deserialize_kernel(rows: Sequence[Sequence[Any]]) -> Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]:
    out: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]] = {(a, b): {} for a in Q for b in Q}
    for a, b, c, d, num, den in rows:
        out[(int(a), int(b))][(int(c), int(d))] = Fraction(int(num), int(den))
    validate_kernel(out)
    return out


# ---------------------------------------------------------------------------
# Topologies (supplied potential connectivity)
# ---------------------------------------------------------------------------

def topology_edges(n: int, topology: str) -> List[Tuple[int, int]]:
    if topology == "cycle":
        if n < 3:
            raise ValueError("cycle needs n>=3")
        return [tuple(sorted((i, (i + 1) % n))) for i in range(n)]
    if topology == "complete":
        return [(i, j) for i in range(n) for j in range(i + 1, n)]
    if topology == "path":
        return [(i, i + 1) for i in range(n - 1)]
    if topology == "star":
        return [(0, i) for i in range(1, n)]
    if topology == "grid2x3":
        if n != 6:
            raise ValueError("grid2x3 is n=6")
        edges = []
        for r in range(2):
            for c in range(3):
                v = 3 * r + c
                if c + 1 < 3:
                    edges.append((v, v + 1))
                if r + 1 < 2:
                    edges.append((v, v + 3))
        return sorted(edges)
    if topology == "K33":
        if n != 6:
            raise ValueError("K33 is n=6")
        return [(i, j) for i in range(3) for j in range(3, 6)]
    raise ValueError(f"unknown topology {topology}")


def topology_family(topology: str) -> str:
    return "train" if topology in ("cycle", "complete") else "heldout"


def rule_family(rule_name: str) -> str:
    train = set(training_rule_table().keys())
    return "train" if rule_name in train else "heldout"


# ---------------------------------------------------------------------------
# Public blinding transform
# ---------------------------------------------------------------------------

def apply_site_perm_to_mask(mask: int, perm: Sequence[int]) -> int:
    """perm maps old site index -> new site index."""
    out = 0
    for i in range(len(perm)):
        if (mask >> i) & 1:
            out |= 1 << perm[i]
    return out


def make_public_spec(n: int, topology: str, rule_name: str, ic: str,
                     anchor: int, rng) -> Dict[str, Any]:
    """Create public-blind world spec: randomized site labels and action order."""
    canon_edges = topology_edges(n, topology)
    sites = list(range(n))
    rng.shuffle(sites)
    # sites[old] = new?  Build random permutation old->new.
    perm = list(range(n))
    rng.shuffle(perm)
    # canonical anchor is 0 for one_active
    if ic == "allzero":
        canon_x0 = 0
    elif ic == "one_active":
        canon_x0 = 1 << anchor
    else:
        raise ValueError(ic)
    x0 = apply_site_perm_to_mask(canon_x0, perm)
    # transform edges: old canonical endpoints -> new labels; sort endpoint order
    transformed = [tuple(sorted((perm[u], perm[v]))) for u, v in canon_edges]
    # random action order
    order = list(range(len(transformed)))
    rng.shuffle(order)
    edges_by_action = [transformed[i] for i in order]
    K = training_rule_table()[rule_name] if rule_name in training_rule_table() else heldout_rule_table()[rule_name]
    return {
        "n": n,
        "action_count": len(edges_by_action),
        "edges_by_action": edges_by_action,
        "initial_state": x0,
        "rule_name": rule_name,
        "topology": topology,
        "ic": ic,
        "anchor": anchor,
        "site_perm": perm,
        "kernel": K,
    }


def make_control_spec(n: int, edges_by_action: Sequence[Tuple[int, int]], initial_state: int,
                      control_kind: str) -> Dict[str, Any]:
    if control_kind == "random_reset":
        K = make_random_reset_kernel()
    elif control_kind == "static_identity":
        K = training_rule_table()["stay"]
    else:
        raise ValueError(control_kind)
    return {
        "n": n,
        "action_count": len(edges_by_action),
        "edges_by_action": [tuple(e) for e in edges_by_action],
        "initial_state": initial_state,
        "rule_name": control_kind,
        "topology": "matched",
        "ic": "matched",
        "kernel": K,
    }


# ---------------------------------------------------------------------------
# Exact dynamics on a world spec
# ---------------------------------------------------------------------------

def get_bits(state: int, n: int) -> Tuple[int, ...]:
    return tuple((state >> i) & 1 for i in range(n))


def mask_from_bits(bits: Sequence[int]) -> int:
    out = 0
    for i, b in enumerate(bits):
        if b:
            out |= 1 << i
    return out


def is_mixed(state: int, n: int) -> bool:
    a = state.bit_count()
    return 0 < a < n


def active_count(state: int) -> int:
    return state.bit_count()


def action_outcomes(state: int, edges_by_action: Sequence[Tuple[int, int]],
                    K: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]) -> List[Dict[int, Fraction]]:
    """For each public action, exact distribution over next-state bitmasks."""
    out = []
    for u, v in edges_by_action:
        a = (state >> u) & 1
        b = (state >> v) & 1
        row: Dict[int, Fraction] = {}
        for (c, d), p in K[(a, b)].items():
            y = state
            # clear bits u,v then set
            y &= ~((1 << u) | (1 << v))
            if c:
                y |= 1 << u
            if d:
                y |= 1 << v
            row[y] = row.get(y, Fraction(0)) + p
        out.append(row)
    return out


class WorldModel:
    """Cached exact support/outcomes for one world spec."""

    def __init__(self, n: int, edges_by_action: Sequence[Tuple[int, int]],
                 initial_state: int, K: Dict[Tuple[int, int], Dict[Tuple[int, int], Fraction]]):
        self.n = n
        self.edges = [tuple(e) for e in edges_by_action]
        self.initial_state = initial_state
        self.K = K
        self.m = len(self.edges)
        self._outcomes: Dict[int, List[Dict[int, Fraction]]] = {}

    def outcomes(self, state: int) -> List[Dict[int, Fraction]]:
        if state not in self._outcomes:
            self._outcomes[state] = action_outcomes(state, self.edges, self.K)
        return self._outcomes[state]

    def support_neighbors(self, state: int) -> List[int]:
        neigh = set()
        for row in self.outcomes(state):
            neigh.update(row.keys())
        return sorted(neigh)

    def reachable(self) -> List[int]:
        seen = {self.initial_state}
        frontier = deque([self.initial_state])
        while frontier:
            x = frontier.popleft()
            for y in self.support_neighbors(x):
                if y not in seen:
                    seen.add(y)
                    frontier.append(y)
        return sorted(seen)

    def shortest_witnesses(self) -> Dict[int, Dict[str, Any]]:
        """Lexicographically smallest shortest positive-probability word to each state."""
        n = self.n
        # best[state] = (dist, word_tuple, prob)
        import heapq
        best: Dict[int, Tuple[int, Tuple[int, ...], Fraction]] = {self.initial_state: (0, (), Fraction(1))}
        heap: List[Tuple[int, Tuple[int, ...], int]] = [(0, (), self.initial_state)]
        while heap:
            d, word, x = heapq.heappop(heap)
            cur = best.get(x)
            if cur is None or (d, word) != (cur[0], cur[1]):
                continue
            for a, row in enumerate(self.outcomes(x)):
                for y, p in sorted(row.items()):
                    cand_d = d + 1
                    cand_word = word + (a,)
                    cand_prob = cur[2] * p
                    prev = best.get(y)
                    if prev is None or (cand_d, cand_word) < (prev[0], prev[1]):
                        best[y] = (cand_d, cand_word, cand_prob)
                        heapq.heappush(heap, (cand_d, cand_word, y))
        # reconstruct state sequence for each state using predecessor info lazily from best words
        return {x: {"distance": v[0], "word": list(v[1]), "probability": v[2]} for x, v in best.items()}

    def path_states(self, word: Sequence[int]) -> Tuple[List[int], List[Fraction]]:
        x = self.initial_state
        states = [x]
        probs = []
        for a in word:
            row = self.outcomes(x)[a]
            # follow the lexicographically first positive outcome (for witness to its chosen target
            # this routine is only used when caller already has target-specific probability; the
            # evaluator reconstructs target outcomes explicitly instead).
            y = sorted(row.keys())[0]
            probs.append(row[y])
            x = y
            states.append(x)
        return states, probs


def terminal_sccs(model: WorldModel, reachable: Optional[Sequence[int]] = None) -> List[List[int]]:
    if reachable is None:
        reachable = model.reachable()
    reach_set = set(reachable)
    adj = {x: [y for y in model.support_neighbors(x) if y in reach_set] for x in reachable}
    index = 0
    indices: Dict[int, int] = {}
    low: Dict[int, int] = {}
    stack: List[int] = []
    on: set = set()
    comps: List[List[int]] = []

    def strongconnect(v: int) -> None:
        nonlocal index
        indices[v] = index
        low[v] = index
        index += 1
        stack.append(v)
        on.add(v)
        for w in adj[v]:
            if w not in indices:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif w in on:
                low[v] = min(low[v], indices[w])
        if low[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on.discard(w)
                comp.append(w)
                if w == v:
                    break
            comps.append(sorted(comp))

    for v in reachable:
        if v not in indices:
            strongconnect(v)
    comp_of = {}
    for ci, comp in enumerate(comps):
        for v in comp:
            comp_of[v] = ci
    terminal = []
    for ci, comp in enumerate(comps):
        closed = True
        for v in comp:
            for w in adj[v]:
                if comp_of[w] != ci:
                    closed = False
                    break
            if not closed:
                break
        if closed:
            terminal.append(comp)
    terminal.sort()
    return terminal


TARGET_NAMES = ["DYN", "FROZEN", "PN", "CORE", "ACTIVE", "GEN_INC", "GEN_UNIFORM"]


def truth_measure(n: int, initial_state: int, terminal_classes: Sequence[Dict[str, Any]]) -> Dict[str, bool]:
    def any_c(pred) -> bool:
        return any(pred(C) for C in terminal_classes)

    dyn = any_c(lambda C: C["size"] > 1 and C["all_mixed"])
    frozen = any_c(lambda C: C["size"] == 1 and C["all_mixed"])
    pn = any_c(lambda C: C["all_mixed"])
    core = any_c(lambda C: len(C["core_sites"]) > 0 and len(C["core_comp_sites"]) > 0)
    active = any_c(lambda C: C["max_active"] >= 1)
    init_active = active_count(initial_state)
    gen_inc = any_c(lambda C: C["max_active"] > init_active)
    initial_uniform = init_active == 0 or init_active == n
    gen_uniform = bool(initial_uniform and pn)
    return {
        "DYN": bool(dyn),
        "FROZEN": bool(frozen),
        "PN": bool(pn),
        "CORE": bool(core),
        "ACTIVE": bool(active),
        "GEN_INC": bool(gen_inc),
        "GEN_UNIFORM": bool(gen_uniform),
    }


def analyze_world(model: WorldModel) -> Dict[str, Any]:
    n = model.n
    reachable = model.reachable()
    terminal = terminal_sccs(model, reachable)
    witnesses = model.shortest_witnesses()
    classes = []
    for comp in terminal:
        comp_states = list(comp)
        bits_list = [get_bits(x, n) for x in comp_states]
        core_sites = [i for i in range(n) if all(b[i] == 1 for b in bits_list)]
        core_comp_sites = [i for i in range(n) if all(b[i] == 0 for b in bits_list)]
        actives = [active_count(x) for x in comp_states]
        mixed_flags = [is_mixed(x, n) for x in comp_states]
        # choose witness: state in comp with minimal (distance, word, state)
        best_state = min(comp_states, key=lambda s: (witnesses.get(s, {"distance": 10**9, "word": []})["distance"],
                                                    tuple(witnesses.get(s, {"word": []})["word"]), s))
        w = witnesses.get(best_state, {"distance": None, "word": [], "probability": Fraction(0)})
        # reconstruct state sequence and target-specific probabilities along word
        word = w["word"]
        x = model.initial_state
        states = [x]
        probs = []
        for a in word:
            row = model.outcomes(x)[a]
            # target is next state in word-goal path; recover via best path reconstruction by
            # replaying greedy only cannot know intermediate; instead reconstruct via backwards
            # search from all states whose best word is prefix.  Simpler: use word prefix and
            # choose the unique state y with best word == prefix; words are unique per state by
            # canonical tie-break? Different states can share a word only if action is stochastic
            # with multiple outcomes.  For stochastic branches we store the target path
            # separately below using per-word support distribution.
            break
        # exact probability of reaching best_state by the word: propagate distribution over prefixes
        dist = {model.initial_state: Fraction(1)}
        for a in word:
            nxt: Dict[int, Fraction] = {}
            for s, ps in dist.items():
                for t, pa in model.outcomes(s)[a].items():
                    nxt[t] = nxt.get(t, Fraction(0)) + ps * pa
            dist = nxt
        target_prob = dist.get(best_state, Fraction(0))
        # also recover one state path by staying on support states that can reach best_state with
        # remaining word using the word itself only; reconstruct backwards over prefix support sets.
        prefixes = [{model.initial_state}]
        cur_set = {model.initial_state}
        for a in word:
            nxt_set = set()
            for s in cur_set:
                nxt_set.update(model.outcomes(s)[a].keys())
            prefixes.append(nxt_set)
            cur_set = nxt_set
        path_states = [best_state]
        cur = best_state
        for idx in range(len(word) - 1, -1, -1):
            a = word[idx]
            # choose lexicographically smallest predecessor in prefixes[idx] with positive action
            # probability to cur
            preds = [s for s in sorted(prefixes[idx]) if cur in model.outcomes(s)[a]]
            # prefer one on some path to best_state (it is because cur is its outcome); choose first
            cur = preds[0] if preds else model.initial_state
            path_states.append(cur)
        path_states.reverse()
        classes.append({
            "states": comp_states,
            "size": len(comp_states),
            "all_mixed": all(mixed_flags),
            "mixed_fraction": sum(mixed_flags) / len(mixed_flags),
            "core_sites": core_sites,
            "core_comp_sites": core_comp_sites,
            "min_active": min(actives),
            "max_active": max(actives),
            "witness_state": best_state,
            "witness_distance": w["distance"],
            "witness_word": word,
            "witness_probability": str(target_prob),
            "witness_path_states": path_states,
        })
    truth = truth_measure(n, model.initial_state, classes)
    return {
        "n": n,
        "initial_state": model.initial_state,
        "initial_active_count": active_count(model.initial_state),
        "action_count": model.m,
        "reachable_count": len(reachable),
        "support_edge_count": sum(len(model.support_neighbors(x)) for x in reachable),
        "terminal_scc_count": len(classes),
        "terminal_sccs": classes,
        "truth": truth,
    }


# ---------------------------------------------------------------------------
# Public partial observation at horizon L
# ---------------------------------------------------------------------------

def encode_outcomes(row: Dict[int, Fraction]) -> Any:
    if len(row) == 1 and next(iter(row.values())) == 1:
        return next(iter(row.keys()))
    return [[int(t), str(p)] for t, p in sorted(row.items())]


def decode_outcomes(enc: Any) -> Dict[int, Fraction]:
    if isinstance(enc, int):
        return {enc: Fraction(1)}
    out: Dict[int, Fraction] = {}
    for t, ps in enc:
        out[int(t)] = out.get(int(t), Fraction(0)) + Fraction(ps)
    return out


def partial_observation(model: WorldModel, horizon: int) -> Dict[str, Any]:
    """Public horizon-L table: all states at BFS distance <= L, outgoing rows for distance < L."""
    n = model.n
    dist: Dict[int, int] = {model.initial_state: 0}
    q = deque([model.initial_state])
    while q:
        x = q.popleft()
        if dist[x] >= horizon:
            continue
        for y in model.support_neighbors(x):
            if y not in dist:
                dist[y] = dist[x] + 1
                q.append(y)
    observed = sorted(dist.keys())
    frontier = sorted([x for x, d in dist.items() if d == horizon])
    rows = []
    for x in sorted([x for x, d in dist.items() if d < horizon]):
        actions = [encode_outcomes(row) for row in model.outcomes(x)]
        rows.append([x, actions])
    return {
        "n": n,
        "q_size": 2,
        "action_count": model.m,
        "initial_state": model.initial_state,
        "initial_active_count": active_count(model.initial_state),
        "depth_limit": horizon,
        "observed_states": observed,
        "frontier_states": frontier,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# Observer features (public only)
# ---------------------------------------------------------------------------

FEATURE_NAMES = [
    "n",
    "action_count",
    "initial_active_fraction",
    "initial_entropy_bits",
    "observed_state_count",
    "observed_state_fraction",
    "observed_mixed_fraction",
    "observed_all_mixed",
    "observed_frontier_mixed_fraction",
    "observed_max_active_fraction",
    "observed_min_active_fraction",
    "observed_constant_site_fraction",
    "observed_stochastic_branch",
    "observed_frozen_mixed",
    "observed_self_loop_action_fraction",
    "observed_distinct_active_counts",
]


def binary_entropy_from_count(k: int, n: int) -> float:
    if k == 0 or k == n:
        return 0.0
    p = k / n
    return float(-(p * math.log2(p) + (1 - p) * math.log2(1 - p)))


def public_features(world: Dict[str, Any]) -> List[float]:
    n = int(world["n"])
    m = int(world["action_count"])
    x0 = int(world["initial_state"])
    obs_states = [int(x) for x in world["observed_states"]]
    frontier = [int(x) for x in world["frontier_states"]]
    rows = {int(s): [decode_outcomes(e) for e in acts] for s, acts in world["rows"]}
    init_active = active_count(x0)
    obs_count = len(obs_states)
    mixed_flags = [is_mixed(x, n) for x in obs_states]
    mixed_frac = (sum(mixed_flags) / obs_count) if obs_count else 0.0
    all_mixed = 1.0 if obs_count > 0 and all(mixed_flags) else 0.0
    front_use = frontier if frontier else obs_states
    front_mixed = (sum(is_mixed(x, n) for x in front_use) / len(front_use)) if front_use else 0.0
    actives = [active_count(x) for x in obs_states]
    max_active = max(actives) if actives else init_active
    min_active = min(actives) if actives else init_active
    # constant site fraction across observed states
    const_sites = 0
    for i in range(n):
        vals = {(x >> i) & 1 for x in obs_states}
        if len(vals) == 1:
            const_sites += 1
    const_frac = const_sites / n
    # transition-structure features from expanded rows
    stochastic_branch = 0.0
    frozen_mixed = 0.0
    self_loop = 0
    total_pairs = 0
    for s, acts in rows.items():
        if is_mixed(s, n) and all(len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1 for r in acts):
            frozen_mixed = 1.0
        for r in acts:
            total_pairs += 1
            if len(r) > 1:
                stochastic_branch = 1.0
            if len(r) == 1 and next(iter(r.keys())) == s and next(iter(r.values())) == 1:
                self_loop += 1
    self_loop_frac = self_loop / total_pairs if total_pairs else 0.0
    distinct_active_counts = len(set(actives))
    return [
        float(n),
        float(m),
        init_active / n,
        binary_entropy_from_count(init_active, n),
        float(obs_count),
        obs_count / (2 ** n),
        mixed_frac,
        all_mixed,
        front_mixed,
        max_active / n,
        min_active / n,
        const_frac,
        stochastic_branch,
        frozen_mixed,
        self_loop_frac,
        float(distinct_active_counts),
    ]


# ---------------------------------------------------------------------------
# Canonical public observation key (up to site and action-index relabeling)
# ---------------------------------------------------------------------------

def _permutations_for_initial(n: int, x0: int) -> List[List[int]]:
    """Site permutations sufficient for canonicalization with initial state fixed to canonical form."""
    if x0 == 0:
        return [list(p) for p in itertools.permutations(range(n))]
    if x0 == (1 << n) - 1:
        # all-one initial: treat symm by complement canonical? not used for ICs except null allone none
        return [list(p) for p in itertools.permutations(range(n))]
    if x0.bit_count() == 1:
        anchor = (x0 & -x0).bit_length() - 1
        others = [i for i in range(n) if i != anchor]
        perms = []
        for p_other in itertools.permutations(others):
            # mapping old anchor -> new 0; others -> 1..n-1 in p_other order
            perm = [0] * n
            perm[anchor] = 0
            for new_idx, old_idx in enumerate(p_other, start=1):
                perm[old_idx] = new_idx
            perms.append(perm)
        return perms
    return [list(p) for p in itertools.permutations(range(n))]


def _relabel_mask(mask: int, perm: Sequence[int]) -> int:
    out = 0
    for old in range(len(perm)):
        if (mask >> old) & 1:
            out |= 1 << perm[old]
    return out


def canonical_public_key(world: Dict[str, Any]) -> Tuple:
    """Exact canonical key invariant under site relabeling and action permutation.

    The public initial state is fixed to a canonical orbit representative:
    all-zero (identity), or one-active with active site at 0.  For each such site
    permutation, actions are sorted lexicographically by their outcome-vector
    signature over all expanded states; canonical key is the minimum over site
    permutations.  Frontier leaves are represented by appearing as targets.
    """
    n = int(world["n"])
    m = int(world["action_count"])
    x0 = int(world["initial_state"])
    rows = {int(s): [decode_outcomes(e) for e in acts] for s, acts in world["rows"]}
    expanded = sorted(rows.keys())
    perms = _permutations_for_initial(n, x0)
    best_key = None
    for perm in perms:
        # relabel expanded row states
        rel_rows: Dict[int, List[Dict[int, Fraction]]] = {}
        for s in expanded:
            rs = _relabel_mask(s, perm)
            rel_rows[rs] = [
                {_relabel_mask(t, perm): p for t, p in row.items()}
                for row in rows[s]
            ]
        rel_states = sorted(rel_rows.keys())
        # action signature: tuple over sorted expanded states of sorted outcome pairs
        action_sigs = []
        for a in range(m):
            sig = tuple(
                tuple(sorted((t, str(p)) for t, p in rel_rows[s][a].items()))
                for s in rel_states
            )
            action_sigs.append(sig)
        action_order = sorted(range(m), key=lambda a: (action_sigs[a], a))
        # canonical table rows in sorted action order
        table = []
        for s in rel_states:
            act_tuple = tuple(
                tuple(sorted((t, str(p)) for t, p in rel_rows[s][a].items()))
                for a in action_order
            )
            table.append((s, act_tuple))
        key = (
            n,
            m,
            _relabel_mask(x0, perm),
            tuple(rel_states),
            tuple(table),
        )
        if best_key is None or key < best_key:
            best_key = key
    return best_key  # type: ignore[return-value]


def canonical_key_digest(world: Dict[str, Any]) -> str:
    import hashlib
    key = canonical_public_key(world)
    return hashlib.sha256(repr(key).encode("utf-8")).hexdigest()
