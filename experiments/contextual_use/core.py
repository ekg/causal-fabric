"""Exact operational benchmark core for contextual complexity C(R|E).

Formal model (full statement in ``experiments/contextual_use/notes.md``)
-----------------------------------------------------------------------
Region R is a finite open block of width w with per-cell elementary rules,
state x in {0,1}^w, boundary input b = 2*L + R in A = {0,1,2,3}, current
endpoint output e(x) = (x_0, x_{w-1}) encoded as 2*x_0 + x_{w-1}, and
deterministic synchronous transition x' = F(x, b).  Over horizon h the task
output is e(x^t) for t = 0..h-1 and, when ``final_interior`` is true, the
terminal full state x^h.

Environment E is a deterministic Moore environment (Q, b_E, eta, Q_0):
Q are exterior cell states around the ring, b_E(q) in A is the boundary pair
presented to R, eta(q, e) is the exterior next state given R's endpoint
output e, and Q_0 is the declared set of initial environment states.  The
two systems are coupled synchronously:
    R: x_{t+1} = F(x_t, b_E(q_t)), output e_t = e(x_t);
    E: q_{t+1} = eta(q_t, e_t),   output b_t = b_E(q_t).

Let Q_t be the environment states reachable at layer t from Q_0 under all
endpoint-output words allowed by the interface (Q_{t+1} = {eta(q,e)}), and
let B_t = {b_E(q) : q in Q_t} be the layer-wise environment-reachable
boundary alphabet.  The block layer states are the robust closure
X_0 = declared initial block states, X_{t+1} = {F(x,b) : x in X_t, b in B_t}.
The contextual quotient C(R|E) groups states of R at layer t by equality of
their residual external behavior for every environment state in Q_t:
    x ~_t x'  iff  e(x) = e(x') and
        for all b in B_t, F(x,b) ~_{t+1} F(x',b),
with terminal classes singleton on X_h if ``final_interior`` else one
class.  This is computed exactly backwards; it has the equivalently stated
robustness property that any two states in one class produce the same
output transcript when paired with any q in Q_t (checked in verification).

Allowed replacement R' is a state quotient of R with layer-specific
transitions and a free clock (no environment state hidden inside R').  A
single partition is not required to be time homogeneous.  The exact
persistent-bit unit is ceil(log2(max_t number_of_classes_t)).  Costs of
transition tables, initialization maps, environment interface tables and
preprocessing/runtime operations are reported separately by
``cost_quotient`` / ``cost_full_state``; units are never silently mixed.

The uncontextual (free-boundary) baseline is the identical construction with
B_t = A for every t.  A fully distinguishing environment recovers it; an
empty task (h=0) has one class and 0 persistent bits.
"""

from __future__ import annotations

from itertools import product
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from experiments.observability.cut_profiles import tripartite_cut_profile_general
from experiments.observability.invariants import g_tripartite
from experiments.observability.linear import ca_matrix, linear_coefficients
from experiments.transducer.linalg import rational_rank

ALPHABET: Tuple[int, int, int, int] = (0, 1, 2, 3)


def rule_bit(rule: int, left: int, centre: int, right: int) -> int:
    """Elementary rule convention: f_r(l,c,r) = (r >> (4*l+2*c+r)) & 1."""
    return (rule >> (4 * left + 2 * centre + right)) & 1


def normalize_rules(rules, w: int) -> Tuple[int, ...]:
    if isinstance(rules, int):
        return (int(rules),) * w
    out = tuple(int(r) for r in rules)
    if len(out) != w:
        raise ValueError(f"expected {w} local rules, got {len(out)}")
    return out


def block_step(rules: Sequence[int], w: int, x: int, b: int) -> int:
    """One synchronous block step with per-cell rules and b = 2*L + R."""
    L = (b >> 1) & 1
    R = b & 1
    y = 0
    for i in range(w):
        left = L if i == 0 else (x >> (i - 1)) & 1
        centre = (x >> i) & 1
        right = R if i == w - 1 else (x >> (i + 1)) & 1
        y |= rule_bit(rules[i], left, centre, right) << i
    return y


def endpoints_code(x: int, w: int) -> int:
    """Current endpoint pair encoded 2*x_0 + x_{w-1}."""
    return ((x & 1) << 1) | ((x >> (w - 1)) & 1)


def ceil_log2(n: int) -> int:
    if n <= 0:
        raise ValueError("n must be positive")
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Environment descriptions
# ---------------------------------------------------------------------------


def free_environment(h: int) -> dict:
    """Worst-case environment: every boundary pair is allowed at every layer."""
    return {
        "kind": "free",
        "B": [tuple(ALPHABET) for _ in range(h)],
        "env_state_bits": 0,
        "env_transition_entries": 0,
        "env_transition_bits": 0,
        "env_output_entries": 0,
        "env_output_bits": 0,
        "alphabet_schedule_bits": 0,
        "env_reachable_states": 0,
        "env_preprocessing_edges": 0,
        "env_preprocessing_cell_evals": 0,
        "interface_table_bits": 0,
    }


def fixed_boundary_environment(pair: int, h: int) -> dict:
    """Declared constant boundary pair (zero-state, no exterior dynamics)."""
    pair = int(pair)
    if pair not in ALPHABET:
        raise ValueError("pair must be in {0,1,2,3}")
    return {
        "kind": "fixed_boundary",
        "pair": pair,
        "B": [(pair,) for _ in range(h)],
        "env_state_bits": 0,
        "env_transition_entries": 0,
        "env_transition_bits": 0,
        "env_output_entries": 0,
        "env_output_bits": 0,
        "alphabet_schedule_bits": 2,
        "env_reachable_states": 0,
        "env_preprocessing_edges": 0,
        "env_preprocessing_cell_evals": 0,
        "interface_table_bits": 2,
    }


def ring_boundary_pair(q: int, ext_positions: Sequence[int], N: int,
                       block_positions: Sequence[int]) -> int:
    """Boundary pair seen by a contiguous block at block_positions[0]."""
    w = len(block_positions)
    pos = block_positions[0]
    ext_index = {p: i for i, p in enumerate(ext_positions)}
    lp = (pos - 1) % N
    rp = (pos + w) % N
    if lp not in ext_index or rp not in ext_index:
        raise ValueError("boundary neighbours must be exterior cells")
    L = (q >> ext_index[lp]) & 1
    R = (q >> ext_index[rp]) & 1
    return (L << 1) | R


def ring_eta(cell_rules: Sequence[int], block_positions: Sequence[int],
             ext_positions: Sequence[int], q: int, ecode: int) -> int:
    """Advance exterior state q under R's current endpoint output ecode."""
    N = len(cell_rules)
    w = len(block_positions)
    eL = (ecode >> 1) & 1
    eR = ecode & 1
    val = {p: (q >> i) & 1 for i, p in enumerate(ext_positions)}
    val[block_positions[0]] = eL
    val[block_positions[-1]] = eR
    if w == 1 and eL != eR:
        raise ValueError("width-1 endpoint output must have equal left/right bits")
    nq = 0
    for i, p in enumerate(ext_positions):
        left = val[(p - 1) % N]
        centre = val[p]
        right = val[(p + 1) % N]
        nq |= rule_bit(cell_rules[p], left, centre, right) << i
    return nq


def endpoint_codes_for_width(w: int) -> Tuple[int, ...]:
    return (0, 3) if w == 1 else ALPHABET


def ring_environment(
    cell_rules: Sequence[int],
    block_positions: Sequence[int],
    h: int,
    init_q_states: Optional[Iterable[int]] = None,
) -> dict:
    """Exact ring exterior environment with declared initial exterior set.

    ``cell_rules`` is the full N-cell physical ring rule list.  The exterior
    state q orders the non-block cells increasingly by ring position.
    ``Q_t`` is computed under all endpoint-output words allowed for width w,
    independent of R's internal rules (robust environment reachability).
    """
    cell_rules = tuple(int(r) for r in cell_rules)
    N = len(cell_rules)
    block_positions = tuple(int(p) for p in block_positions)
    w = len(block_positions)
    if w < 1 or w >= N:
        raise ValueError("need 1 <= block width < ring size")
    expected = tuple((block_positions[0] + i) % N for i in range(w))
    if block_positions != expected:
        raise ValueError("block_positions must be contiguous in ring order")
    block_set = set(block_positions)
    ext_positions = tuple(p for p in range(N) if p not in block_set)
    m = len(ext_positions)
    e_codes = endpoint_codes_for_width(w)
    Q0 = set(range(1 << m)) if init_q_states is None else {int(q) for q in init_q_states}
    if not Q0:
        raise ValueError("initial environment state set must be nonempty")
    Q = [set() for _ in range(h + 1)]
    Q[0] = Q0
    for t in range(h):
        nxt = set()
        for q in sorted(Q[t]):
            for e in e_codes:
                nxt.add(ring_eta(cell_rules, block_positions, ext_positions, q, e))
        Q[t + 1] = nxt
    B = [
        tuple(sorted({ring_boundary_pair(q, ext_positions, N, block_positions) for q in Q[t]}))
        for t in range(h)
    ]
    Q_counts = [len(s) for s in Q]
    env_transition_entries = (1 << m) * len(e_codes)
    env_transition_bits = env_transition_entries * m
    env_output_entries = 1 << m
    env_output_bits = env_output_entries * 2
    schedule_bits = 4 * h
    edges = sum(Q_counts[t] * len(e_codes) for t in range(h))
    return {
        "kind": "ring",
        "N": N,
        "w": w,
        "cell_rules": list(cell_rules),
        "block_positions": list(block_positions),
        "ext_positions": list(ext_positions),
        "m": m,
        "e_codes": list(e_codes),
        "B": [list(bt) for bt in B],
        "Q_counts": Q_counts,
        "Q_sets": [sorted(s) for s in Q],
        "env_state_bits": m,
        "env_transition_entries": env_transition_entries,
        "env_transition_bits": env_transition_bits,
        "env_output_entries": env_output_entries,
        "env_output_bits": env_output_bits,
        "alphabet_schedule_bits": schedule_bits,
        "env_reachable_states": sum(Q_counts),
        "env_preprocessing_edges": edges,
        "env_preprocessing_cell_evals": edges * m,
        "interface_table_bits": env_transition_bits + env_output_bits + schedule_bits,
    }


# ---------------------------------------------------------------------------
# Exact quotient and cost accounting
# ---------------------------------------------------------------------------


def reachable_layers(
    rules: Sequence[int], w: int, h: int,
    alphabet: Sequence[Sequence[int]], init_states: Iterable[int]
) -> List[set]:
    if len(alphabet) != h:
        raise ValueError("alphabet must have one entry per layer")
    X: List[set] = [set() for _ in range(h + 1)]
    X[0] = {int(x) for x in init_states}
    if not X[0]:
        raise ValueError("initial block state set must be nonempty")
    for t in range(h):
        if not alphabet[t]:
            raise ValueError(f"empty alphabet at layer {t}")
        nxt = set()
        for x in sorted(X[t]):
            for b in alphabet[t]:
                nxt.add(block_step(rules, w, x, int(b)))
        X[t + 1] = nxt
    return X


def build_quotient(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool = False
) -> dict:
    """Build the exact robust contextual quotient for a declared layer alphabet."""
    rules_t = normalize_rules(rules, w)
    B = [tuple(int(b) for b in bt) for bt in alphabet]
    init_t = tuple(sorted({int(x) for x in init_states}))
    X = reachable_layers(rules_t, w, h, B, init_t)
    class_of: List[Dict[int, int]] = [{} for _ in range(h + 1)]
    classes: List[List[List[int]]] = [[] for _ in range(h + 1)]
    signatures: List[List[tuple]] = [[] for _ in range(h + 1)]
    output_code: List[List[int]] = [[] for _ in range(h + 1)]
    transitions: List[List[Dict[int, int]]] = [[] for _ in range(h)]
    terminal_payloads: List[Optional[int]]

    if final_interior:
        terminal_states = sorted(X[h])
        terminal_payloads = list(terminal_states)
        for cid, x in enumerate(terminal_states):
            class_of[h][x] = cid
            classes[h].append([x])
        signatures[h] = [(x,) for x in terminal_states]
        output_code[h] = [endpoints_code(x, w) for x in terminal_states]
    else:
        terminal_payloads = [None]
        states_h = sorted(X[h])
        for x in states_h:
            class_of[h][x] = 0
        classes[h] = [states_h]
        signatures[h] = [()]
        output_code[h] = [endpoints_code(states_h[0], w)]

    for t in range(h - 1, -1, -1):
        groups: Dict[tuple, List[int]] = {}
        for x in sorted(X[t]):
            sig = (
                endpoints_code(x, w),
                tuple(class_of[t + 1][block_step(rules_t, w, x, b)] for b in B[t]),
            )
            groups.setdefault(sig, []).append(x)
        keys = sorted(groups.keys())
        signatures[t] = list(keys)
        output_code[t] = [key[0] for key in keys]
        classes[t] = [groups[key] for key in keys]
        for cid, key in enumerate(keys):
            for x in groups[key]:
                class_of[t][x] = cid
        layer_trans: List[Dict[int, int]] = []
        for key, reps in zip(keys, classes[t]):
            rep = reps[0]
            row = {b: class_of[t + 1][block_step(rules_t, w, rep, b)] for b in B[t]}
            layer_trans.append(row)
        transitions[t] = layer_trans

    class_counts = [len(cs) for cs in classes]
    max_classes = max(class_counts)
    return {
        "rules": list(rules_t),
        "w": w,
        "h": h,
        "alphabet": [list(bt) for bt in B],
        "init_states": list(init_t),
        "final_interior": bool(final_interior),
        "states": [sorted(s) for s in X],
        "state_counts": [len(s) for s in X],
        "class_of": class_of,
        "classes": classes,
        "signatures": signatures,
        "output_code": output_code,
        "transition_next": transitions,
        "terminal_payloads": terminal_payloads,
        "class_counts": class_counts,
        "max_classes": max_classes,
        "persistent_bits": ceil_log2(max_classes),
    }


def verify_quotient_structure(quot: dict) -> dict:
    """Check class membership, output constancy and transition well-definedness."""
    rules = tuple(quot["rules"])
    w, h, final = quot["w"], quot["h"], quot["final_interior"]
    B = [list(bt) for bt in quot["alphabet"]]
    errors: List[str] = []
    for t in range(h + 1):
        states = set(quot["states"][t])
        if set(quot["class_of"][t].keys()) != states:
            errors.append(f"layer {t}: class_of keys mismatch")
        seen = set()
        for cid, members in enumerate(quot["classes"][t]):
            if not members:
                errors.append(f"layer {t} class {cid} empty")
            for x in members:
                if x not in states:
                    errors.append(f"layer {t} state {x} not reachable")
                if quot["class_of"][t].get(x) != cid:
                    errors.append(f"layer {t} state {x} class_of mismatch")
                if t < h and endpoints_code(x, w) != quot["output_code"][t][cid]:
                    errors.append(f"layer {t} class {cid} output not constant")
                seen.add(x)
        if seen != states:
            errors.append(f"layer {t}: partition does not cover states")
    for t in range(h):
        for cid, members in enumerate(quot["classes"][t]):
            rep = members[0]
            row = quot["transition_next"][t][cid]
            for b in B[t]:
                nxt = block_step(rules, w, rep, b)
                if quot["class_of"][t + 1][nxt] != row[b]:
                    errors.append(f"layer {t} class {cid} b={b} transition mismatch")
                for x in members[1:]:
                    nxt2 = block_step(rules, w, x, b)
                    if quot["class_of"][t + 1][nxt2] != row[b]:
                        errors.append(f"layer {t} class {cid} b={b} state {x} transition mismatch")
    if final:
        payloads = quot["terminal_payloads"]
        if sorted(payloads) != sorted(quot["states"][h]):
            errors.append("terminal payload mismatch")
        if any(members != [payloads[cid]] for cid, members in enumerate(quot["classes"][h])):
            errors.append("terminal classes must be singleton final states")
    return {"ok": not errors, "errors": errors[:20], "layers": h + 1,
            "classes_checked": sum(len(c) for c in quot["classes"])}


def _direct_residual(rules: Sequence[int], w: int, h: int, x: int,
                     suffix: Sequence[int], final_interior: bool):
    outs: List[int] = []
    cur = x
    for b in suffix:
        outs.append(endpoints_code(cur, w))
        cur = block_step(rules, w, cur, int(b))
    return tuple(outs), (cur if final_interior else None)


def verify_quotient_minimality(quot: dict) -> dict:
    """Exhaustively check every class pair has an allowed distinguishing suffix."""
    rules = tuple(quot["rules"])
    w, h, final = quot["w"], quot["h"], quot["final_interior"]
    B = [list(bt) for bt in quot["alphabet"]]
    errors: List[str] = []
    pairs_checked = 0
    pairs_distinguished = 0
    max_suffixes = 0
    for t in range(h + 1):
        ncls = len(quot["classes"][t])
        suffixes = list(product(*B[t:])) if t < h else [()]
        max_suffixes = max(max_suffixes, len(suffixes))
        for c1 in range(ncls):
            for c2 in range(c1 + 1, ncls):
                pairs_checked += 1
                x1 = quot["classes"][t][c1][0]
                x2 = quot["classes"][t][c2][0]
                found = False
                for suffix in suffixes:
                    r1 = _direct_residual(rules, w, h, x1, suffix, final)
                    r2 = _direct_residual(rules, w, h, x2, suffix, final)
                    if r1 != r2:
                        found = True
                        break
                if found:
                    pairs_distinguished += 1
                else:
                    errors.append(f"layer {t} classes {c1},{c2} not distinguished")
    return {
        "ok": not errors,
        "errors": errors[:20],
        "pairs_checked": pairs_checked,
        "pairs_distinguished": pairs_distinguished,
        "max_suffixes_checked": max_suffixes,
    }


def cost_quotient(quot: dict, env: Optional[dict] = None) -> dict:
    """Separate persistent bits, transition table, initialization and overhead."""
    w, h = quot["w"], quot["h"]
    B = [list(bt) for bt in quot["alphabet"]]
    counts = quot["class_counts"]
    transition_entries = sum(counts[t] * len(B[t]) for t in range(h))
    output_bits = sum(2 * counts[t] for t in range(h))
    next_class_bits = sum(
        counts[t] * len(B[t]) * ceil_log2(counts[t + 1]) for t in range(h)
    )
    transition_bits = output_bits + next_class_bits
    full_entries = sum(counts[t] * 4 for t in range(h))
    full_bits = sum(
        2 * counts[t] + counts[t] * 4 * ceil_log2(counts[t + 1]) for t in range(h)
    )
    init_table_bits = quot["state_counts"][0] * ceil_log2(counts[0])
    prep_transitions = sum(
        quot["state_counts"][t] * len(B[t]) for t in range(h)
    )
    report = {
        "persistent_bits": quot["persistent_bits"],
        "max_classes": quot["max_classes"],
        "class_counts": list(counts),
        "state_counts": list(quot["state_counts"]),
        "transition_entries": transition_entries,
        "transition_bits": transition_bits,
        "output_class_bits": output_bits,
        "next_class_bits": next_class_bits,
        "full_alphabet_transition_entries": full_entries,
        "full_alphabet_transition_bits": full_bits,
        "initialization_table_bits": init_table_bits,
        "preprocessing_transitions": prep_transitions,
        "preprocessing_cell_evals": prep_transitions * w,
        "runtime_table_lookups_per_step": 1,
        "runtime_cell_evals_per_step": 0,
        "region_table_bits": transition_bits + init_table_bits,
    }
    if env is not None:
        report.update({
            "environment_kind": env["kind"],
            "environment_state_bits": env["env_state_bits"],
            "environment_interface_table_bits": env["interface_table_bits"],
            "alphabet_schedule_bits": env["alphabet_schedule_bits"],
            "environment_preprocessing_edges": env["env_preprocessing_edges"],
            "environment_preprocessing_cell_evals": env["env_preprocessing_cell_evals"],
            "environment_reachable_states": env["env_reachable_states"],
            "environment_B": [list(bt) for bt in env["B"]],
        })
        report["region_plus_interface_table_bits"] = (
            report["region_table_bits"] + env["interface_table_bits"]
        )
    return report


def cost_full_state(w: int, h: int, init_alphabet: Optional[Sequence[Sequence[int]]] = None) -> dict:
    """Full-state retention baseline with both on-the-fly and table variants."""
    entries = 4 * (1 << w)
    report = {
        "persistent_bits": w,
        "full_transition_entries": entries,
        "full_transition_bits": entries * w,
        "runtime_on_the_fly_cell_evals_per_step": w,
        "runtime_table_lookups_per_step": 1,
        "preprocessing_cell_evals_if_full_table": entries * w,
        "initialization_table_bits": 0,
    }
    if init_alphabet is not None:
        reach_entries = sum((1 << w) * len(init_alphabet[t]) for t in range(h))
        report["reachable_alphabet_transition_entries"] = reach_entries
        report["reachable_alphabet_transition_bits"] = reach_entries * w
    return report


# ---------------------------------------------------------------------------
# Exact coupled-ring verification and free rollout verification
# ---------------------------------------------------------------------------


def _pack_ring(block_positions, ext_positions, x: int, q: int) -> int:
    w = len(block_positions)
    g = 0
    for i, p in enumerate(block_positions):
        g |= ((x >> i) & 1) << p
    for i, p in enumerate(ext_positions):
        g |= ((q >> i) & 1) << p
    return g


def _extract_x(g: int, block_positions) -> int:
    x = 0
    for i, p in enumerate(block_positions):
        x |= ((g >> p) & 1) << i
    return x


def _extract_q(g: int, ext_positions) -> int:
    q = 0
    for i, p in enumerate(ext_positions):
        q |= ((g >> p) & 1) << i
    return q


def _ring_step(cell_rules: Sequence[int], g: int) -> int:
    N = len(cell_rules)
    ng = 0
    for c in range(N):
        left = (g >> ((c - 1) % N)) & 1
        centre = (g >> c) & 1
        right = (g >> ((c + 1) % N)) & 1
        ng |= rule_bit(cell_rules[c], left, centre, right) << c
    return ng


def verify_coupled_ring(quot: dict, env: dict) -> dict:
    """Verify quotient transitions on every declared coupled ring trajectory."""
    if env["kind"] != "ring":
        raise ValueError("require a ring environment")
    rules = tuple(quot["rules"])
    w, h = quot["w"], quot["h"]
    block_positions = env["block_positions"]
    ext_positions = env["ext_positions"]
    N = env["N"]
    cell_rules = env["cell_rules"]
    errors: List[str] = []
    X0 = quot["init_states"]
    Q0 = sorted(env["Q_sets"][0]) if "Q_sets" in env else list(range(1 << env["m"]))
    checks = 0
    for x0 in X0:
        for q0 in Q0:
            g = _pack_ring(block_positions, ext_positions, x0, q0)
            for t in range(h + 1):
                x = _extract_x(g, block_positions)
                q = _extract_q(g, ext_positions)
                cid = quot["class_of"][t].get(x)
                if cid is None:
                    errors.append(f"t={t} x={x} not in layer classes")
                    break
                if t < h:
                    if quot["output_code"][t][cid] != endpoints_code(x, w):
                        errors.append(f"t={t} x={x} output mismatch")
                    b = ring_boundary_pair(q, ext_positions, N, block_positions)
                    nxt_cls = quot["transition_next"][t][cid].get(b)
                    xn = block_step(rules, w, x, b)
                    if nxt_cls != quot["class_of"][t + 1].get(xn):
                        errors.append(f"t={t} x={x} b={b} transition mismatch")
                    e = endpoints_code(x, w)
                    qn = ring_eta(cell_rules, block_positions, ext_positions, q, e)
                    xn_packed = _pack_ring(block_positions, ext_positions, xn, qn)
                    g = _ring_step(cell_rules, g)
                    if g != xn_packed:
                        errors.append(f"t={t} ring update mismatch")
                    checks += 1
                else:
                    if quot["final_interior"]:
                        cid = quot["class_of"][h][x]
                        if quot["terminal_payloads"][cid] != x:
                            errors.append(f"terminal payload mismatch x={x}")
                    checks += 1
    return {"ok": not errors, "errors": errors[:20], "coupled_checks": checks}


def verify_robust_consistency(quot: dict, env: dict) -> dict:
    """For every layer, q in Q_t and class, check class states have identical coupled residuals."""
    if env["kind"] != "ring":
        return {"ok": True, "errors": [], "checks": 0}
    rules = tuple(quot["rules"])
    w, h = quot["w"], quot["h"]
    block_positions = env["block_positions"]
    ext_positions = env["ext_positions"]
    N = env["N"]
    cell_rules = env["cell_rules"]
    errors: List[str] = []
    checks = 0
    for t in range(h + 1):
        for q0 in env["Q_sets"][t]:
            for cid, members in enumerate(quot["classes"][t]):
                if len(members) < 2:
                    continue
                transcripts = []
                for x0 in members:
                    x, q = x0, q0
                    outs = []
                    for _ in range(t, h):
                        e = endpoints_code(x, w)
                        outs.append(e)
                        b = ring_boundary_pair(q, ext_positions, N, block_positions)
                        xn = block_step(rules, w, x, b)
                        q = ring_eta(cell_rules, block_positions, ext_positions, q, e)
                        x = xn
                    transcripts.append(
                        (tuple(outs), x if quot["final_interior"] else None)
                    )
                checks += 1
                if any(tr != transcripts[0] for tr in transcripts[1:]):
                    errors.append(
                        f"layer {t} q={q0} class {cid} residuals differ: {transcripts}"
                    )
    return {"ok": not errors, "errors": errors[:20], "checks": checks}


def verify_allowed_rollouts(quot: dict, max_rollouts: Optional[int] = None) -> dict:
    """Compare quotient rollouts with direct simulation for every allowed word."""
    rules = tuple(quot["rules"])
    w, h, final = quot["w"], quot["h"], quot["final_interior"]
    B = [list(bt) for bt in quot["alphabet"]]
    errors: List[str] = []
    checks = 0
    words = list(product(*B)) if h > 0 else [()]
    for x0 in quot["init_states"]:
        for word in words:
            if max_rollouts is not None and checks >= max_rollouts:
                break
            outs = []
            cur = x0
            cid = quot["class_of"][0][x0]
            for t, b in enumerate(word):
                outs.append(endpoints_code(cur, w))
                cur = block_step(rules, w, cur, b)
                cid = quot["transition_next"][t][cid][b]
            payload = quot["terminal_payloads"][cid] if final else None
            direct = _direct_residual(rules, w, h, x0, word, final)
            if (tuple(outs), payload) != direct:
                errors.append(f"x0={x0} word={word} quotient mismatch")
            checks += 1
        if max_rollouts is not None and checks >= max_rollouts:
            break
    return {"ok": not errors, "errors": errors[:20], "allowed_rollout_checks": checks}


def verify_free_rollouts(quot: dict, max_rollouts: Optional[int] = None) -> dict:
    """Backward-compatible name for verifying all allowed rollout words."""
    return verify_allowed_rollouts(quot, max_rollouts=max_rollouts)


# ---------------------------------------------------------------------------
# Affine linear observability baseline
# ---------------------------------------------------------------------------


def affine_form(rule: int) -> Optional[Tuple[int, int, int, int]]:
    """Return (a,b,c,d) with f(l,c,r)=a*l ^ b*c ^ c*r ^ d, or None."""
    d = rule_bit(rule, 0, 0, 0)
    a = rule_bit(rule, 1, 0, 0) ^ d
    b = rule_bit(rule, 0, 1, 0) ^ d
    c = rule_bit(rule, 0, 0, 1) ^ d
    for l in (0, 1):
        for centre in (0, 1):
            for r in (0, 1):
                if rule_bit(rule, l, centre, r) != ((a * l) ^ (b * centre) ^ (c * r) ^ d):
                    return None
    return (a, b, c, d)


def is_affine_rules(rules, w: int) -> bool:
    rules_t = normalize_rules(rules, w)
    return all(affine_form(r) is not None for r in rules_t)


def _affine_linear_model(rules: Sequence[int], w: int):
    rules_t = normalize_rules(rules, w)
    base = block_step(rules_t, w, 0, 0)
    A_cols = [block_step(rules_t, w, 1 << j, 0) ^ base for j in range(w)]
    BL = block_step(rules_t, w, 0, 2) ^ base
    BR = block_step(rules_t, w, 0, 1) ^ base
    A_rows = []
    for i in range(w):
        mask = 0
        for j in range(w):
            if (A_cols[j] >> i) & 1:
                mask |= 1 << j
        A_rows.append(mask)
    return A_rows, BL, BR


def _apply_rows(A_rows: Sequence[int], x: int) -> int:
    y = 0
    for i, row in enumerate(A_rows):
        if ((row & x).bit_count() & 1):
            y |= 1 << i
    return y


def _apply_power(A_rows: Sequence[int], k: int, x: int) -> int:
    y = x
    for _ in range(k):
        y = _apply_rows(A_rows, y)
    return y


def _gf2_basis(vectors: Iterable[int]) -> List[int]:
    basis: Dict[int, int] = {}
    for v in vectors:
        x = int(v)
        while x:
            p = x.bit_length() - 1
            if p in basis:
                x ^= basis[p]
            else:
                basis[p] = x
                break
    return [basis[k] for k in sorted(basis, reverse=True)]


def _gf2_rank(vectors: Iterable[int]) -> int:
    return len(_gf2_basis(vectors))


def linear_observability_profile(
    rules, w: int, h: int, alphabet: Sequence[Sequence[int]],
    init_states: Iterable[int], final_interior: bool = False
) -> Optional[dict]:
    """Exact GF(2) linear observability rank under layer alphabets.

    Returns None for non-affine block rules.  For affine rules the contextual
    quotient classes at layer t are exactly affine cosets with count
    2^{rank_t}, where the observation rows are endpoint rows of A^k for
    future times plus final-state rows when required, restricted to the
    reachable difference subspace under the declared alphabet.
    """
    rules_t = normalize_rules(rules, w)
    if not all(affine_form(r) is not None for r in rules_t):
        return None
    A_rows, BL, BR = _affine_linear_model(rules_t, w)
    init_states = sorted({int(x) for x in init_states})
    base0 = init_states[0]
    D = [_gf2_basis([x ^ base0 for x in init_states])]
    for t in range(h):
        bs = [int(b) for b in alphabet[t]]
        def input_vec(b: int) -> int:
            L = (b >> 1) & 1
            R = b & 1
            return (BL if L else 0) ^ (BR if R else 0)
        base_b = bs[0]
        diffs = [input_vec(b) ^ input_vec(base_b) for b in bs]
        moved = [_apply_rows(A_rows, v) for v in D[-1]]
        D.append(_gf2_basis(moved + diffs))
    layer_ranks: List[int] = []
    for t in range(h + 1):
        rows: List[int] = []
        for k in range(0, h - t):
            cols = [_apply_power(A_rows, k, 1 << j) for j in range(w)]
            for ep in (0, w - 1):
                mask = 0
                for j in range(w):
                    if (cols[j] >> ep) & 1:
                        mask |= 1 << j
                rows.append(mask)
        if final_interior:
            k = h - t
            cols = [_apply_power(A_rows, k, 1 << j) for j in range(w)]
            for i in range(w):
                mask = 0
                for j in range(w):
                    if (cols[j] >> i) & 1:
                        mask |= 1 << j
                rows.append(mask)
        restricted = []
        for row in rows:
            coord = 0
            for idx, v in enumerate(D[t]):
                if ((row & v).bit_count() & 1):
                    coord |= 1 << idx
            restricted.append(coord)
        layer_ranks.append(_gf2_rank(restricted))
    max_rank = max(layer_ranks)
    return {
        "layer_ranks": layer_ranks,
        "persistent_bits": max_rank,
        "expected_class_counts": [1 << r for r in layer_ranks],
        "difference_dims": [len(v) for v in D],
    }


# ---------------------------------------------------------------------------
# Static cut profile / g and MPO bond-dimension baselines
# ---------------------------------------------------------------------------


def static_invariant_signature(rule: int) -> dict:
    """3-cell ring one-step party cut profile (all rules) and g (linear only)."""
    profile = tripartite_cut_profile_general(rule, 3, [[0], [1], [2]], steps=1)
    ranks = [int(p["flattening_rank"]) for p in profile["profiles"]]
    log2_ranks = []
    for r in ranks:
        log2_ranks.append(r.bit_length() - 1 if r and (r & (r - 1)) == 0 else None)
    out = {
        "rule": rule,
        "cut_flattening_ranks": ranks,
        "cut_log2_ranks": log2_ranks,
        "cut_flat_flags": [bool(p["flat_certified"]) for p in profile["profiles"]],
        "g": None,
        "e": None,
        "s_schmidt": None,
        "linear": linear_coefficients(rule) is not None,
        "affine": affine_form(rule) is not None,
    }
    if out["linear"]:
        f_rows = ca_matrix(rule, 3)
        ginfo = g_tripartite(f_rows, 3, [[0], [1], [2]])
        out["g"] = ginfo["g"]
        out["e"] = ginfo["e"]
        out["s_schmidt"] = ginfo["s_schmidt"]
    return out


def _build_open_relation(rules: Sequence[int], w: int, h: int):
    """Return list of relation tuples over ports I,t0..t(h-1),F."""
    rules_t = normalize_rules(rules, w)
    entries = []
    for x0 in range(1 << w):
        for ls in range(1 << h):
            for rs in range(1 << h):
                x = x0
                lt = 0
                rt = 0
                ltrace = []
                rtrace = []
                for t in range(h):
                    ltrace.append((x & 1))
                    rtrace.append((x >> (w - 1)) & 1)
                    b = (((ls >> t) & 1) << 1) | ((rs >> t) & 1)
                    x = block_step(rules_t, w, x, b)
                entries.append((x0, ls, rs, x, tuple(ltrace), tuple(rtrace)))
    return entries


def _flattening_rank_open(
    entries, w: int, h: int, cut: int, include_final: bool
) -> int:
    """Exact rational rank across the contiguous time cut before layer cut."""
    rows: Dict[tuple, int] = {}
    cols: Dict[tuple, int] = {}
    cells = []
    for (x0, ls, rs, final, ltrace, rtrace) in entries:
        past = [((x0 >> i) & 1) for i in range(w)]
        for s in range(cut):
            past.extend([
                (ls >> s) & 1, (rs >> s) & 1,
                ltrace[s], rtrace[s],
            ])
        future = []
        for s in range(cut, h):
            future.extend([
                (ls >> s) & 1, (rs >> s) & 1,
                ltrace[s], rtrace[s],
            ])
        if include_final:
            future.extend(((final >> i) & 1) for i in range(w))
        pk = tuple(past)
        ck = tuple(future)
        if pk not in rows:
            rows[pk] = len(rows)
        if ck not in cols:
            cols[ck] = len(cols)
        cells.append((rows[pk], cols[ck]))
    if not cells:
        return 0
    M = [[0] * len(cols) for _ in range(len(rows))]
    for r, c in cells:
        M[r][c] = 1
    return rational_rank(M)


def mpo_bond_profile(rules, w: int, h: int) -> dict:
    """Exact contiguous time-cut flattening ranks of the open block relation."""
    rules_t = normalize_rules(rules, w)
    entries = _build_open_relation(rules_t, w, h)
    ranks_full = []
    ranks_task = []
    for cut in range(h + 1):
        ranks_full.append(_flattening_rank_open(entries, w, h, cut, True))
        ranks_task.append(_flattening_rank_open(entries, w, h, cut, False))
    max_full = max(ranks_full) if ranks_full else 0
    max_task = max(ranks_task) if ranks_task else 0
    return {
        "rules": list(rules_t),
        "w": w,
        "h": h,
        "cut_ranks_with_final": ranks_full,
        "max_rank_with_final": max_full,
        "bit_proxy_with_final": ceil_log2(max_full) if max_full else 0,
        "cut_ranks_task_only": ranks_task,
        "max_rank_task_only": max_task,
        "bit_proxy_task_only": ceil_log2(max_task) if max_task else 0,
    }


# ---------------------------------------------------------------------------
# Sensor placement under a declared environment
# ---------------------------------------------------------------------------


def ring_trajectories(
    cell_rules: Sequence[int], block_positions: Sequence[int], h: int
) -> dict:
    """All 2^N ring trajectories from every initial ring state, block trace only."""
    N = len(cell_rules)
    block_positions = tuple(block_positions)
    traces = []
    for g0 in range(1 << N):
        g = g0
        xs = []
        for t in range(h + 1):
            xs.append(_extract_x(g, block_positions))
            if t < h:
                g = _ring_step(cell_rules, g)
        traces.append((xs[0], tuple(xs)))
    return {
        "traces": traces,
        "initial_ring_states": 1 << N,
        "trajectory_entries": (1 << N) * (h + 1),
        "cell_rule_evals": (1 << N) * h * N,
    }


def free_trajectories(rules, w: int, h: int) -> dict:
    """All block trajectories over every initial block state and boundary word."""
    rules_t = normalize_rules(rules, w)
    traces = []
    for x0 in range(1 << w):
        for word in product(range(4), repeat=h):
            x = x0
            xs = [x]
            for b in word:
                x = block_step(rules_t, w, x, b)
                xs.append(x)
            traces.append((x0, tuple(xs)))
    return {
        "traces": traces,
        "num_trajectories": (1 << w) * (4 ** h),
        "trajectory_entries": (1 << w) * (4 ** h) * (h + 1),
        "cell_rule_evals": (1 << w) * (4 ** h) * h * w,
    }


def _sensor_signature(trace_xs, mask: int, w: int, times: Sequence[int]):
    sig = []
    for t in times:
        x = trace_xs[t]
        bits = []
        for i in range(w):
            if (mask >> i) & 1:
                bits.append((x >> i) & 1)
        sig.extend(bits)
    return tuple(sig)


def _sensor_metrics(traces, mask: int, w: int, times: Sequence[int]) -> dict:
    by_sig: Dict[tuple, set] = {}
    x0_sigs: Dict[int, set] = {}
    for x0, xs in traces:
        sig = _sensor_signature(xs, mask, w, times)
        by_sig.setdefault(sig, set()).add(x0)
        x0_sigs.setdefault(x0, set()).add(sig)
    colliding_sigs = sum(1 for owners in by_sig.values() if len(owners) > 1)
    overlap_pairs = 0
    x0s = sorted(x0_sigs)
    for i in range(len(x0s)):
        for j in range(i + 1, len(x0s)):
            if x0_sigs[x0s[i]] & x0_sigs[x0s[j]]:
                overlap_pairs += 1
    return {
        "identifies": colliding_sigs == 0,
        "distinct_signatures": len(by_sig),
        "overlap_pairs": overlap_pairs,
        "colliding_signatures": colliding_sigs,
    }


def sensor_search(traces_data: dict, w: int, h: int) -> dict:
    """Exact minimum grouped block-sensor count plus greedy baselines."""
    traces = traces_data["traces"]
    times = list(range(h + 1))
    evals: Dict[int, dict] = {}
    for mask in range(1, 1 << w):
        evals[mask] = _sensor_metrics(traces, mask, w, times)
    min_cost = None
    optimal_masks: List[int] = []
    for cost in range(1, w + 1):
        masks = [m for m in range(1, 1 << w) if m.bit_count() == cost and evals[m]["identifies"]]
        if masks:
            min_cost = cost
            optimal_masks = masks
            break

    def greedy(key: str) -> dict:
        chosen = 0
        while True:
            if chosen and evals[chosen]["identifies"]:
                break
            best_cell = None
            best_score = None
            for cell in range(w):
                if (chosen >> cell) & 1:
                    continue
                cand = chosen | (1 << cell)
                if key == "overlap_pairs":
                    score = (-evals[cand]["overlap_pairs"], evals[cand]["distinct_signatures"], -cell)
                elif key == "signatures":
                    score = (evals[cand]["distinct_signatures"], -evals[cand]["overlap_pairs"], -cell)
                else:
                    raise ValueError(key)
                if best_score is None or score > best_score:
                    best_score = score
                    best_cell = cell
            chosen |= 1 << best_cell
        return {
            "mask": chosen,
            "cells": [i for i in range(w) if (chosen >> i) & 1],
            "cost": chosen.bit_count(),
            "suboptimal": min_cost is not None and chosen.bit_count() > min_cost,
        }

    return {
        "exact_min_sensor_count": min_cost,
        "optimal_masks": optimal_masks,
        "greedy_overlap_pairs": greedy("overlap_pairs"),
        "greedy_signatures": greedy("signatures"),
        "individual_observation_min_bits": w,
        "full_sensor_count": w,
        "mask_evaluations": {
            str(mask): evals[mask] for mask in sorted(evals)
        },
        "trajectory_count": len(traces),
        "preprocessing": {
            "initial_states": traces_data.get("initial_ring_states", traces_data.get("num_trajectories")),
            "trajectory_entries": traces_data.get("trajectory_entries"),
            "cell_rule_evals": traces_data.get("cell_rule_evals"),
        },
    }


def verify_sensor_mask(traces_data: dict, mask: int, w: int, h: int) -> dict:
    traces = traces_data["traces"]
    times = list(range(h + 1))
    by_sig: Dict[tuple, set] = {}
    for x0, xs in traces:
        sig = _sensor_signature(xs, mask, w, times)
        by_sig.setdefault(sig, set()).add(x0)
    errors = [f"signature {sig} shared by x0={sorted(v)}" for sig, v in by_sig.items() if len(v) > 1]
    return {
        "ok": not errors,
        "errors": errors[:10],
        "trajectories_checked": len(traces),
        "distinct_signatures": len(by_sig),
    }


# ---------------------------------------------------------------------------
# Exact paired-state (correlation-aware) quotient diagnostic for small w/h
# ---------------------------------------------------------------------------


def _set_partitions(elems: Sequence[int]):
    elems = list(elems)
    if not elems:
        yield []
        return
    first = elems[0]
    for rest in _set_partitions(elems[1:]):
        for i in range(len(rest)):
            yield rest[:i] + [rest[i] + [first]] + rest[i + 1:]
        yield [[first]] + rest


def exact_pair_quotient_bits(
    cell_rules: Sequence[int], block_positions: Sequence[int], h: int,
    init_mode: str, final_interior: bool
) -> dict:
    """Exact minimum quotient of R valid on actual coupled reachable pairs.

    Diagnostic alternative: allows exploiting correlations between block and
    exterior state; w <= 3 only (Bell(8) would be too large for larger w).
    """
    N = len(cell_rules)
    block_positions = tuple(block_positions)
    w = len(block_positions)
    if w > 3:
        raise ValueError("exact paired quotient diagnostic supports w <= 3")
    block_set = set(block_positions)
    ext_positions = tuple(p for p in range(N) if p not in block_set)
    m = len(ext_positions)
    if init_mode == "all":
        init_gs = list(range(1 << N))
    elif init_mode == "block_zero_ext_all":
        init_gs = []
        for q0 in range(1 << m):
            init_gs.append(_pack_ring(block_positions, ext_positions, 0, q0))
    elif init_mode == "zero":
        init_gs = [0]
    else:
        raise ValueError("unknown init_mode")
    J = [set() for _ in range(h + 1)]
    B = [dict() for _ in range(h)]
    for g0 in init_gs:
        g = g0
        for t in range(h + 1):
            x = _extract_x(g, block_positions)
            q = _extract_q(g, ext_positions)
            if t < h:
                b = ring_boundary_pair(q, ext_positions, N, block_positions)
                J[t].add((x, b))
                B[t].setdefault(x, set()).add(b)
            else:
                J[t].add((x, None))
            if t < h:
                g = _ring_step(cell_rules, g)
    S = [sorted({x for x, _ in J[t]}) for t in range(h + 1)]
    if any(len(s) > 8 for s in S):
        raise ValueError("too many reachable block states for exhaustive partitions")
    P_all = [[p for p in _set_partitions(S[t])] for t in range(h + 1)]

    def cmap(p):
        d = {}
        for i, blk in enumerate(p):
            for x in blk:
                d[x] = i
        return d

    terminal = []
    for p in P_all[h]:
        if final_interior:
            if all(len(blk) == 1 for blk in p):
                terminal.append((p, len(p)))
        else:
            if len(p) == 1:
                terminal.append((p, 1))
    if not terminal:
        return {"ok": False, "error": "no valid terminal partition"}
    cand = terminal
    for t in range(h - 1, -1, -1):
        new = []
        rules_t = tuple(cell_rules[p] for p in block_positions)
        for p in P_all[t]:
            # output must be determined by class (Moore interface output)
            if any(len({endpoints_code(x, w) for x in blk}) > 1 for blk in p):
                continue
            for pn, cost_next in cand:
                cn = cmap(pn)
                good = True
                for blk in p:
                    for b in range(4):
                        nexts = {
                            cn[block_step(rules_t, w, x, b)]
                            for x in blk
                            if b in B[t].get(x, ())
                        }
                        if len(nexts) > 1:
                            good = False
                            break
                    if not good:
                        break
                if good:
                    new.append((p, max(len(p), cost_next)))
        best = {}
        for p, cost in new:
            key = tuple(tuple(sorted(blk)) for blk in p)
            if key not in best or cost < best[key]:
                best[key] = cost
        if not best:
            return {"ok": False, "error": f"no valid partition at layer {t}"}
        cand = [([list(blk) for blk in key], cost) for key, cost in best.items()]
    best_cost = min(cost for _, cost in cand)
    return {
        "ok": True,
        "max_class_count": best_cost,
        "persistent_bits": ceil_log2(best_cost),
        "reachable_state_counts": [len(s) for s in S],
        "layer_alphabet_counts": [len(B[t]) for t in range(h)],
    }
