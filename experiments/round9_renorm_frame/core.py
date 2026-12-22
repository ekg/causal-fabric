"""Exact frame transformations, covariance and non-invariance for block transducers.

Model and conventions (declared once, matched by tests/test_round9_renorm_frame.py):

* ECA rule: f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1, R in 0..255, GF(2).
* Block transducer width w>=1: state x in {0,1}^w (bit i is cell i, i=0 the
  leftmost); external boundary input u given at the cells outside the window
  that the stencil reads; transition computes every cell from the radius-1
  stencil (offsets -1,0,+1 for the lab frame, offsets {v-1,v,v+1} in a
  boosted frame); output is the current-edge pair (x_0, x_{w-1}) encoded as
  2*x_0 + x_{w-1} (w=1 duplicates the single bit, so the realised alphabet has
  size 2).  Timing: at time t the machine emits y_t = lambda(x_t) and then
  applies u_t to reach x_{t+1}.  This is a deterministic Mealy machine whose
  output function is independent of u (Moore output stored as a Mealy table).
* Boundary model: all initial rows x in {0,1}^w are allowed; external boundary
  bits are arbitrary per-step symbols (port boundary).  Ring simulations use
  periodic boundaries separately; no initial row is excluded.
* A frame transformation is a declared spacetime relabelling; it changes the
  induced machine, its interface alphabet, or its cost vector as stated in
  each transform below.  Every finite check is exact integer/GF(2) arithmetic;
  no floating point or SVD is used anywhere in this module.
"""
from __future__ import annotations

from itertools import product
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# Rule convention and mirror/boost action on the local law
# ---------------------------------------------------------------------------

def rule_bit(rule: int, l: int, c: int, h: int) -> int:
    return (rule >> (4 * l + 2 * c + h)) & 1


def mirror_rule(rule: int) -> int:
    """Left-right reflection of the local law: f^mir(l,c,h) = f(h,c,l)."""
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        out |= rule_bit(rule, h, c, l) << (4 * l + 2 * c + h)
    return out


def mirror_classification() -> Dict[str, object]:
    """All 256 ECA rules under the mirror involution."""
    symmetric = []
    pairs = set()
    for rule in range(256):
        mr = mirror_rule(rule)
        if mr == rule:
            symmetric.append(rule)
        else:
            pairs.add(tuple(sorted((rule, mr))))
    return {
        "total_rules": 256,
        "symmetric_count": len(symmetric),
        "pair_count": len(pairs),
        "symmetric_rules": symmetric,
        "pairs": [list(p) for p in sorted(pairs)],
        "named": {
            "60_mirror": mirror_rule(60),
            "102_mirror": mirror_rule(102),
            "170_mirror": mirror_rule(170),
            "240_mirror": mirror_rule(240),
            "90_mirror": mirror_rule(90),
            "30_mirror": mirror_rule(30),
        },
    }


def boosted_stencil(v: int) -> Tuple[int, int, int]:
    """Stencil offsets of the induced law after Galileo boost z_i,t = x_{i+vt,t}."""
    return (v - 1, v, v + 1)


def boost_radius(v: int) -> int:
    """Radius from the output site needed to read the boosted stencil."""
    return max(abs(o) for o in boosted_stencil(v))


def boosted_standard_rule(rule: int, v: int) -> Optional[int]:
    """Return R' if the boosted local law equals a centred radius-1 ECA R'.

    Returns None when the boosted law depends on a cell outside {-1,0,1}
    relative to the output site (i.e. cannot be a centred radius-1 ECA).
    """
    offsets = boosted_stencil(v)
    positions = sorted(set(offsets))
    inside = [p for p in positions if p in (-1, 0, 1)]
    outside = [p for p in positions if p not in (-1, 0, 1)]
    for ibits in product((0, 1), repeat=len(inside)):
        vals = set()
        for obits in product((0, 1), repeat=len(outside)):
            val = dict(zip(inside, ibits))
            val.update(dict(zip(outside, obits)))
            vals.add(rule_bit(rule, val[offsets[0]], val[offsets[1]], val[offsets[2]]))
        if len(vals) > 1:
            return None
    out = 0
    for l, c, h in product((0, 1), repeat=3):
        val = {-1: l, 0: c, 1: h}
        bit = rule_bit(
            rule,
            val.get(offsets[0], 0),
            val.get(offsets[1], 0),
            val.get(offsets[2], 0),
        )
        if bit:
            out |= 1 << (4 * l + 2 * c + h)
    return out


def boost_standard_rule_scan(vs: Sequence[int] = (-3, -2, -1, 0, 1, 2, 3)) -> Dict[str, object]:
    """Count and list rules whose boosted law is a centred radius-1 ECA."""
    out: Dict[str, object] = {}
    for v in vs:
        mapping = {}
        for rule in range(256):
            rp = boosted_standard_rule(rule, v)
            if rp is not None:
                mapping[rule] = rp
        hits = [r for r in range(256) if mapping.get(r) == mirror_rule(r)]
        out[str(v)] = {
            "v": v,
            "stencil": list(boosted_stencil(v)),
            "radius": boost_radius(v),
            "expressible_count": len(mapping),
            "expressible": [[r, mapping[r]] for r in sorted(mapping)],
            "boost_equals_mirror_count": len(hits),
            "boost_equals_mirror": hits,
            "rule60_maps_to": mapping.get(60),
        }
    return out


# ---------------------------------------------------------------------------
# Periodic-ring exact checks
# ---------------------------------------------------------------------------

def ring_step(rule: int, config: int, n: int) -> int:
    y = 0
    for i in range(n):
        l = (config >> ((i - 1) % n)) & 1
        c = (config >> i) & 1
        h = (config >> ((i + 1) % n)) & 1
        y |= rule_bit(rule, l, c, h) << i
    return y


def ring_evolve(rule: int, config: int, steps: int, n: int) -> List[int]:
    traj = [config]
    for _ in range(steps):
        traj.append(ring_step(rule, traj[-1], n))
    return traj


def reflect_config(config: int, n: int) -> int:
    y = 0
    for i in range(n):
        y |= ((config >> i) & 1) << (n - 1 - i)
    return y


def check_ring_boost_covariance(rules: Sequence[int] = tuple(range(256)),
                                ns: Sequence[int] = (5, 7),
                                vs: Sequence[int] = (-2, -1, 0, 1, 2),
                                steps: int = 4) -> Dict[str, object]:
    """Verify z_{i,t} = x_{i+vt,t} obeys z_{i,t+1}=f(z_{i+v-1,t},z_{i+v,t},z_{i+v+1,t})."""
    checks = 0
    failures = []
    for rule in rules:
        for n in ns:
            for v in vs:
                for init in (1, (1 << n) - 1, 0b10101 % (1 << n)):
                    traj = ring_evolve(rule, init, steps, n)
                    for t in range(steps):
                        zt = [((traj[t] >> ((i + v * t) % n)) & 1) for i in range(n)]
                        znext = [((traj[t + 1] >> ((i + v * (t + 1)) % n)) & 1) for i in range(n)]
                        pred = [
                            rule_bit(rule, zt[(i + v - 1) % n], zt[(i + v) % n], zt[(i + v + 1) % n])
                            for i in range(n)
                        ]
                        checks += 1
                        if pred != znext and len(failures) < 5:
                            failures.append({"rule": rule, "n": n, "v": v, "t": t})
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def check_rule60_boost_equals_102(ns: Sequence[int] = (5, 6, 7, 8),
                                  steps: int = 4) -> Dict[str, object]:
    """Exact identity: boost_{+1}(Rule 60) evolves the boosted frame by Rule 102."""
    checks = 0
    failures = []
    for n in ns:
        for init in range(1 << min(n, 6)):
            traj = ring_evolve(60, init, steps, n)
            for t in range(steps):
                zt = 0
                for i in range(n):
                    zt |= ((traj[t] >> ((i + t) % n)) & 1) << i
                znext = 0
                for i in range(n):
                    znext |= ((traj[t + 1] >> ((i + (t + 1)) % n)) & 1) << i
                checks += 1
                if ring_step(102, zt, n) != znext and len(failures) < 5:
                    failures.append({"n": n, "init": init, "t": t})
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def check_ring_mirror_covariance(rules: Sequence[int] = tuple(range(256)),
                                 ns: Sequence[int] = (3, 4, 5)) -> Dict[str, object]:
    checks = 0
    failures = []
    for rule in rules:
        mr = mirror_rule(rule)
        for n in ns:
            for x in range(min(1 << n, 16)):
                lhs = ring_step(mr, reflect_config(x, n), n)
                rhs = reflect_config(ring_step(rule, x, n), n)
                checks += 1
                if lhs != rhs and len(failures) < 5:
                    failures.append({"rule": rule, "n": n, "x": x})
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def ring_fixed_frame_witness(rule_a: int, rule_b: int,
                             ns: Sequence[int] = (3, 4, 5)) -> Dict[str, object]:
    """First ring config where two rules differ in the fixed frame."""
    for n in ns:
        for x in range(1 << n):
            ya = ring_step(rule_a, x, n)
            yb = ring_step(rule_b, x, n)
            if ya != yb:
                return {"n": n, "config": x, "y_a": ya, "y_b": yb}
    return {}


# ---------------------------------------------------------------------------
# Block transducers (Mealy representation, all initial rows)
# ---------------------------------------------------------------------------

def ceil_log2(n: int) -> int:
    if n <= 1:
        return 0
    return (n - 1).bit_length()


def ext_positions(w: int, v: int = 0) -> List[int]:
    """External cell positions (relative to state window 0..w-1) read by the stencil."""
    positions = set()
    for i in range(w):
        for offset in boosted_stencil(v):
            j = i + offset
            if j < 0 or j >= w:
                positions.add(j)
    return sorted(positions)


def block_transducer(rule: int, w: int, v: int = 0) -> Dict[str, object]:
    """Deterministic block transducer of a width-w window in frame velocity v.

    v=0 is the lab-frame port block (external bits at -1 and w).
    v!=0 is the moving-window transducer induced by the Galilean boost; the
    external bits E(v) are read in ascending spatial order, bit k of the input
    symbol being the cell at E(v)[k].
    """
    if w < 1:
        raise ValueError("w >= 1 required")
    n_states = 1 << w
    ext = ext_positions(w, v)
    input_alphabet = 1 << len(ext)
    trans = [[0] * input_alphabet for _ in range(n_states)]
    out = [[0] * input_alphabet for _ in range(n_states)]
    lam = [0] * n_states
    for x in range(n_states):
        xb = [(x >> i) & 1 for i in range(w)]
        lam[x] = (xb[0] << 1) | xb[w - 1]
        for u in range(input_alphabet):
            ub = [(u >> k) & 1 for k in range(len(ext))]
            posval = {i: xb[i] for i in range(w)}
            for k, j in enumerate(ext):
                posval[j] = ub[k]
            nx = 0
            for i in range(w):
                bit = rule_bit(rule, posval[i + v - 1], posval[i + v], posval[i + v + 1])
                nx |= bit << i
            trans[x][u] = nx
            out[x][u] = lam[x]
    return {
        "kind": "block_transducer",
        "rule": rule,
        "w": w,
        "v": v,
        "ext_positions": ext,
        "n_states": n_states,
        "input_alphabet": input_alphabet,
        "output_alphabet": len(set(lam)),
        "output_alphabet_values": sorted(set(lam)),
        "trans": trans,
        "out": out,
        "input_bits": len(ext),
        "output_bits": 2,
        "output_convention": "current_edge_pair_(x_0,x_{w-1})",
        "boundary_model": "port_boundary_arbitrary_bits" if v == 0 else "moving_window_trailing_external_bits",
        "initial_set": "all_rows",
    }


def minimize(mealy: Dict[str, object]) -> Dict[str, object]:
    """Exact Myhill-Nerode / Mealy partition refinement (all states initial)."""
    n = int(mealy["n_states"])
    m = int(mealy["input_alphabet"])
    trans = mealy["trans"]
    out = mealy["out"]
    cls = [0] * n
    while True:
        mapping: Dict[Tuple[int, ...], int] = {}
        new = []
        for s in range(n):
            key = tuple(out[s]) + tuple(cls[trans[s][u]] for u in range(m))
            if key not in mapping:
                mapping[key] = len(mapping)
            new.append(mapping[key])
        if new == cls:
            break
        cls = new
    q = max(cls) + 1
    reps = [None] * q
    for s, c in enumerate(cls):
        if reps[c] is None:
            reps[c] = s
    qtrans = [[cls[trans[reps[c]][u]] for u in range(m)] for c in range(q)]
    qout = [list(out[reps[c]]) for c in range(q)]
    out_values = sorted({o for row in qout for o in row})
    declared_out = int(mealy.get("output_alphabet", len(out_values)))
    result = {
        "q": q,
        "classes": cls,
        "representatives": reps,
        "trans": qtrans,
        "out": qout,
        "n_states": q,
        "input_alphabet": m,
        "output_alphabet": declared_out,
        "output_alphabet_realized": len(out_values),
        "output_alphabet_values": out_values,
        "input_bits": int(mealy["input_bits"]),
        "output_bits": int(mealy["output_bits"]),
        "kind": "minimized_" + str(mealy.get("kind", "machine")),
    }
    for key in ("rule", "w", "v", "ext_positions", "output_convention",
                "boundary_model", "initial_set"):
        if key in mealy:
            result[key] = mealy[key]
    return result


def horizon_classes(mealy: Dict[str, object], horizon: int) -> List[int]:
    """Equivalence classes for horizon-h observations (outputs at steps 0..h-1)."""
    n = int(mealy["n_states"])
    m = int(mealy["input_alphabet"])
    trans = mealy["trans"]
    out = mealy["out"]
    cls = [0] * n
    for _ in range(horizon):
        mapping: Dict[Tuple[int, ...], int] = {}
        new = []
        for s in range(n):
            key = tuple(out[s]) + tuple(cls[trans[s][u]] for u in range(m))
            if key not in mapping:
                mapping[key] = len(mapping)
            new.append(mapping[key])
        cls = new
    return cls


def horizon_state_count(mealy: Dict[str, object], horizon: int) -> int:
    cls = horizon_classes(mealy, horizon)
    return max(cls) + 1 if cls else 0


# ---------------------------------------------------------------------------
# Frame transforms on machines
# ---------------------------------------------------------------------------

def block_power(mealy: Dict[str, object], tau: int, stacked: bool = True) -> Dict[str, object]:
    """tau-fold time blocking.

    stacked=True: block input is a word of tau input symbols, block output is
    the stacked word of tau outputs emitted along the block (truthful time
    blocking).  stacked=False: coarse-boundary observation retaining only the
    first output of each block (decimation counterexample).
    """
    if tau < 1:
        raise ValueError("tau >= 1 required")
    n = int(mealy["n_states"])
    m = int(mealy["input_alphabet"])
    trans = mealy["trans"]
    out = mealy["out"]
    new_m = m ** tau
    new_trans = [[0] * new_m for _ in range(n)]
    new_out = [[0] * new_m for _ in range(n)]
    out_bits = int(mealy["output_bits"])
    for s in range(n):
        for uword in range(new_m):
            u = uword
            cur = s
            word = 0
            first = 0
            for k in range(tau):
                sym = u % m
                u //= m
                o = out[cur][sym]
                if k == 0:
                    first = o
                word |= o << (out_bits * k)
                cur = trans[cur][sym]
            new_trans[s][uword] = cur
            new_out[s][uword] = word if stacked else first
    out_alphabet = int(mealy["output_alphabet"]) ** tau if stacked else int(mealy["output_alphabet"])
    return {
        "kind": "time_blocked_stacked" if stacked else "time_blocked_decimated",
        "tau": tau,
        "stacked": stacked,
        "n_states": n,
        "input_alphabet": new_m,
        "output_alphabet": out_alphabet,
        "trans": new_trans,
        "out": new_out,
        "input_bits": int(mealy["input_bits"]) * tau,
        "output_bits": out_bits * tau if stacked else out_bits,
        "clock_bits_phase": ceil_log2(tau),
        "initial_set": mealy.get("initial_set", "all_rows"),
    }


def observed_machine(mealy: Dict[str, object], obs: Sequence[int]) -> Dict[str, object]:
    """Replace the output by the observation map g(state) (Moore output)."""
    n = int(mealy["n_states"])
    m = int(mealy["input_alphabet"])
    trans = mealy["trans"]
    values = sorted(set(obs))
    if len(values) > 1:
        index = {v: k for k, v in enumerate(values)}
        sym = [index[obs[s]] for s in range(n)]
        alphabet = len(values)
    else:
        sym = [0] * n
        alphabet = 1
    out = [[sym[s]] * m for s in range(n)]
    return {
        "kind": "observed",
        "n_states": n,
        "input_alphabet": m,
        "output_alphabet": alphabet,
        "trans": trans,
        "out": out,
        "input_bits": int(mealy["input_bits"]),
        "output_bits": ceil_log2(alphabet),
        "observation_values": values,
        "initial_set": mealy.get("initial_set", "all_rows"),
    }


def pi_functions(w: int) -> Dict[str, List[int]]:
    """Named spatial coarse-graining maps pi: {0,1}^w -> alphabet."""
    n = 1 << w
    out: Dict[str, List[int]] = {}
    out["center"] = [(x >> (w // 2)) & 1 for x in range(n)]
    out["parity"] = [bin(x).count("1") & 1 for x in range(n)]
    out["left_cell"] = [x & 1 for x in range(n)]
    out["right_cell"] = [(x >> (w - 1)) & 1 for x in range(n)]
    half = w // 2
    out["left_half_parity"] = [
        bin(x & ((1 << half) - 1)).count("1") & 1 if half >= 1 else x & 1
        for x in range(n)
    ]
    out["right_half_parity"] = [bin(x >> half).count("1") & 1 for x in range(n)]
    return out


def pi_boundary_constant(classes: Sequence[int], pi: Sequence[int]) -> Dict[str, object]:
    """Is pi constant on every behavioural class?"""
    seen: Dict[int, int] = {}
    witness = None
    for state, cls in enumerate(classes):
        val = pi[state]
        if cls in seen and seen[cls] != val:
            if witness is None:
                witness = {"class": cls, "first_pi": seen[cls], "state": state, "state_pi": val}
        else:
            if cls not in seen:
                seen[cls] = val
    return {"constant": witness is None, "witness": witness}


def machines_isomorphic(m1: Dict[str, object], m2: Dict[str, object]) -> bool:
    """Behavioral isomorphism of two machines on the same alphabets (all states initial)."""
    if int(m1["input_alphabet"]) != int(m2["input_alphabet"]):
        return False
    m = int(m1["input_alphabet"])
    n1 = int(m1["n_states"])
    n2 = int(m2["n_states"])
    if n1 != n2:
        return False
    n = n1 + n2
    trans = list(m1["trans"]) + [[s2 + n1 for s2 in row] for row in m2["trans"]]
    out = list(m1["out"]) + list(m2["out"])
    cls = [0] * n
    while True:
        mapping: Dict[Tuple[int, ...], int] = {}
        new = []
        for s in range(n):
            key = tuple(out[s]) + tuple(cls[trans[s][u]] for u in range(m))
            if key not in mapping:
                mapping[key] = len(mapping)
            new.append(mapping[key])
        if new == cls:
            break
        cls = new
    q = max(cls) + 1
    if q != n1:
        return False
    # every class must contain exactly one state from each machine
    left = [0] * q
    right = [0] * q
    for s, c in enumerate(cls):
        if s < n1:
            left[c] += 1
        else:
            right[c] += 1
    return all(l == 1 and r == 1 for l, r in zip(left, right))


def mirror_isomorphism_check(rule: int, w: int) -> bool:
    """Explicit mirror morphism check on width-w lab block transducers."""
    m = block_transducer(rule, w, 0)
    mm = block_transducer(mirror_rule(rule), w, 0)
    n = 1 << w
    m_in = m["input_alphabet"]
    swap_bit = [0, 2, 1, 3]
    rev_state = [0] * n
    for x in range(n):
        r = 0
        for i in range(w):
            r |= ((x >> i) & 1) << (w - 1 - i)
        rev_state[x] = r
    for x in range(n):
        xr = rev_state[x]
        for u in range(m_in):
            mu = swap_bit[u]
            if mm["trans"][xr][mu] != rev_state[m["trans"][x][u]]:
                return False
            if mm["out"][xr][mu] != swap_bit[m["out"][x][u]]:
                return False
    return True


def mirror_isomorphism_scan(widths: Sequence[int] = (1, 2, 3, 4)) -> Dict[str, object]:
    checks = 0
    failures = []
    quotient_checks = 0
    quotient_failures = []
    for rule in range(256):
        for w in widths:
            checks += 1
            if not mirror_isomorphism_check(rule, w):
                if len(failures) < 5:
                    failures.append([rule, w])
            mr = mirror_rule(rule)
            q1 = minimize(block_transducer(rule, w, 0))["q"]
            q2 = minimize(block_transducer(mr, w, 0))["q"]
            quotient_checks += 1
            if q1 != q2 and len(quotient_failures) < 5:
                quotient_failures.append([rule, w, q1, q2])
    return {
        "checks": checks,
        "failures": failures,
        "fail_count": len(failures),
        "quotient_checks": quotient_checks,
        "quotient_failures": quotient_failures,
        "quotient_fail_count": len(quotient_failures),
    }


def myhill_nerode_horizon_stabilization(rules: Sequence[int] = tuple(range(256)),
                                        widths: Sequence[int] = (1, 2, 3)) -> Dict[str, object]:
    """Time-invariant finite machine: horizon classes stabilize at H = n_states."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            machine = block_transducer(rule, w, 0)
            q_inf = minimize(machine)["q"]
            q_h = horizon_state_count(machine, machine["n_states"])
            checks += 1
            if q_h != q_inf and len(failures) < 5:
                failures.append([rule, w, q_inf, q_h])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


# ---------------------------------------------------------------------------
# Cost vector (declared units; entries are never collapsed)
# ---------------------------------------------------------------------------

def cost_vector(machine: Dict[str, object], q: Optional[int] = None,
                clock_bits: int = 0, encoder_table_bits: int = 0) -> Dict[str, int]:
    """Declared Mealy-table cost vector.

    q                    minimal states of the realization
    state_bits           ceil(log2 q)
    input_alphabet_size  |U| symbols per step (or per coarse block)
    input_bits           declared interface bits per input symbol
    output_alphabet_size |Y| distinct output symbols
    output_bits          declared interface bits per output symbol
    transition_entries   q * |U| (one next-state entry per (state,input))
    output_entries       q * |U| (one output entry per (state,input))
    program_bits         transition_entries*max(1,state_bits)
                         + output_entries*ceil(log2|Y|)
    interface_bits_step  input_bits + output_bits
    clock_bits           explicit clock/phase bits supplied (0 if none)
    encoder_table_bits   explicit encoder table bits (0 for identity encoding)
    """
    qq = int(machine["q"] if q is None else q)
    m = int(machine["input_alphabet"])
    y = int(machine["output_alphabet"])
    in_bits = int(machine["input_bits"])
    out_bits = int(machine["output_bits"])
    state_bits = ceil_log2(qq)
    trans_entries = qq * m
    out_entries = qq * m
    program_bits = trans_entries * max(1, state_bits) + out_entries * ceil_log2(y)
    return {
        "q": qq,
        "state_bits": state_bits,
        "input_alphabet_size": m,
        "input_bits": in_bits,
        "output_alphabet_size": y,
        "output_bits": out_bits,
        "transition_entries": trans_entries,
        "output_entries": out_entries,
        "program_bits": program_bits,
        "interface_bits_step": in_bits + out_bits,
        "clock_bits": clock_bits,
        "encoder_table_bits": encoder_table_bits,
    }


def cost_after_mirror(cost: Dict[str, int]) -> Dict[str, int]:
    """Mirror swaps port labels; every declared cost entry is unchanged."""
    return dict(cost)


def cost_after_time_shift(cost: Dict[str, int]) -> Dict[str, int]:
    """Time-origin shift of a time-invariant system: every entry unchanged."""
    return dict(cost)


def cost_after_boost(cost: Dict[str, int], w: int, v: int, q_boosted: int,
                     shifting_charge: bool = True) -> Dict[str, int]:
    """Boost on a width-w moving window: external boundary bits E(v) replace the lab pair."""
    ext = len(ext_positions(w, v))
    m = 1 << ext
    qq = int(q_boosted)
    state_bits = ceil_log2(qq)
    trans_entries = qq * m
    out_entries = qq * m
    y = int(cost["output_alphabet_size"])
    in_bits = ext
    out_bits = int(cost["output_bits"])
    result = {
        "q": qq,
        "state_bits": state_bits,
        "input_alphabet_size": m,
        "input_bits": in_bits,
        "output_alphabet_size": y,
        "output_bits": out_bits,
        "transition_entries": trans_entries,
        "output_entries": out_entries,
        "program_bits": trans_entries * max(1, state_bits) + out_entries * ceil_log2(y),
        "interface_bits_step": in_bits + out_bits,
        "clock_bits": 0,
        "encoder_table_bits": 0,
    }
    if shifting_charge:
        result["moving_port_shift_ops_step"] = abs(v)
    return result


def cost_after_time_block(cost: Dict[str, int], tau: int, stacked: bool = True) -> Dict[str, int]:
    """Exact cost tuple after tau time blocking (q invariant when stacked=True)."""
    m = int(cost["input_alphabet_size"]) ** tau
    y = int(cost["output_alphabet_size"]) ** tau if stacked else int(cost["output_alphabet_size"])
    qq = int(cost["q"])
    state_bits = ceil_log2(qq)
    in_bits = int(cost["input_bits"]) * tau
    out_bits = int(cost["output_bits"]) * tau if stacked else int(cost["output_bits"])
    trans_entries = qq * m
    out_entries = qq * m
    result = {
        "q": qq,
        "state_bits": state_bits,
        "input_alphabet_size": m,
        "input_bits": in_bits,
        "output_alphabet_size": y,
        "output_bits": out_bits,
        "transition_entries": trans_entries,
        "output_entries": out_entries,
        "program_bits": trans_entries * max(1, state_bits) + out_entries * ceil_log2(y),
        "interface_bits_step": in_bits + out_bits,
        "clock_bits": ceil_log2(tau),
        "encoder_table_bits": 0,
    }
    return result


def cost_after_coarse_grain(cost: Dict[str, int], q_coarse: int, alphabet_size: int,
                            q_encoder: int, port_observation: bool = False) -> Dict[str, int]:
    """Cost after spatial/state coarse-graining pi with |A| = alphabet_size."""
    qq = int(q_coarse)
    state_bits = ceil_log2(qq)
    m = int(cost["input_alphabet_size"])
    in_bits = int(cost["input_bits"])
    out_bits = int(cost["output_bits"]) if port_observation else ceil_log2(alphabet_size)
    trans_entries = qq * m
    out_entries = qq * m
    return {
        "q": qq,
        "state_bits": state_bits,
        "input_alphabet_size": m,
        "input_bits": in_bits,
        "output_alphabet_size": alphabet_size,
        "output_bits": out_bits,
        "transition_entries": trans_entries,
        "output_entries": out_entries,
        "program_bits": trans_entries * max(1, state_bits) + out_entries * ceil_log2(alphabet_size),
        "interface_bits_step": in_bits + out_bits,
        "clock_bits": 0,
        "encoder_table_bits": int(q_encoder) * ceil_log2(alphabet_size),
    }


# ---------------------------------------------------------------------------
# Time-varying counterexample machines (explicit Mealy machines)
# ---------------------------------------------------------------------------

def time_varying_counterexample() -> Dict[str, object]:
    """Two-state time-varying machine: output(q,t)=q at absolute t=0 else 0, delta=id."""
    # At origin 0 states 0,1 are distinguishable (q=1 emits 1,0,0,...);
    # at origin 1 both emit 0,0,... (q=1).
    def horizon_q(origin: int, horizon: int) -> int:
        sigs = []
        for s in range(2):
            sig = tuple((s if (origin + t) == 0 else 0) for t in range(horizon))
            sigs.append(sig)
        return len(set(sigs))
    return {
        "origin_0_q": horizon_q(0, 2),
        "origin_1_q": horizon_q(1, 2),
        "origin_0_signatures": [tuple((s if t == 0 else 0) for t in range(2)) for s in range(2)],
        "origin_1_signatures": [tuple((s if (1 + t) == 0 else 0) for t in range(2)) for s in range(2)],
    }


def phase_machine(rules: Sequence[int], w: int) -> Dict[str, object]:
    """Time-varying periodic CA schedule as a time-invariant machine with explicit phase."""
    period = len(rules)
    n = 1 << w
    states = n * period
    m = 4
    trans = [[0] * m for _ in range(states)]
    out = [[0] * m for _ in range(states)]
    lam = [0] * n
    for x in range(n):
        lam[x] = (((x & 1) << 1) | ((x >> (w - 1)) & 1))
    for p, rule in enumerate(rules):
        bm = block_transducer(rule, w, 0)
        for x in range(n):
            s = p * n + x
            for u in range(m):
                trans[s][u] = ((p + 1) % period) * n + bm["trans"][x][u]
                out[s][u] = lam[x]
    return {
        "kind": "phase_machine",
        "n_states": states,
        "input_alphabet": m,
        "output_alphabet": 4,
        "trans": trans,
        "out": out,
        "input_bits": 2,
        "output_bits": 2,
    }


def ca_time_varying_origin_shift(rules: Sequence[int] = (90, 0), w: int = 3) -> Dict[str, object]:
    """Periodically driven CA: minimal state count depends on the chosen time origin."""
    machine = phase_machine(rules, w)
    qm = minimize(machine)
    n = 1 << w
    counts = {}
    for p in range(len(rules)):
        counts[str(p)] = len(set(qm["classes"][p * n:(p + 1) * n]))
    return {
        "rules_even_odd": list(rules),
        "w": w,
        "phase_q": counts,
        "phase_machine_q": qm["q"],
    }


def decimation_mealy_counterexample() -> Dict[str, object]:
    """Time-invariant 5-state machine; tau=2 coarse-boundary observation reduces q."""
    # states: 0=q0,1=q1,2=a0,3=a1,4=z; input alphabet size 1 (input ignored)
    trans = [
        [2],  # q0 -> a0
        [3],  # q1 -> a1
        [4],  # a0 -> z
        [4],  # a1 -> z
        [4],  # z -> z
    ]
    out = [[0], [0], [1], [0], [0]]
    m = {
        "kind": "witness",
        "n_states": 5,
        "input_alphabet": 1,
        "output_alphabet": 2,
        "trans": trans,
        "out": out,
        "input_bits": 0,
        "output_bits": 1,
    }
    fine_q = minimize(m)["q"]
    dec = block_power(m, 2, stacked=False)
    coarse_q = minimize(dec)["q"]
    stacked_q = minimize(block_power(m, 2, stacked=True))["q"]
    return {"fine_q": fine_q, "decimated_tau2_q": coarse_q, "stacked_tau2_q": stacked_q,
            "fine_classes": minimize(m)["classes"], "decimated_classes": minimize(dec)["classes"]}


# ---------------------------------------------------------------------------
# Finite checks assembled into run_all()
# ---------------------------------------------------------------------------

def finite_horizon_time_block_check(rules: Sequence[int] = tuple(range(256)),
                                    widths: Sequence[int] = (2, 3),
                                    taus: Sequence[int] = (2, 3),
                                    block_horizons: Sequence[int] = (1, 2)) -> Dict[str, object]:
    """Verify q^{[tau]}_k (stacked blocking) == q_{tau*k} (fine horizon)."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            fine = block_transducer(rule, w, 0)
            for tau in taus:
                blocked = block_power(fine, tau, stacked=True)
                for k in block_horizons:
                    lhs = horizon_state_count(blocked, k)
                    rhs = horizon_state_count(fine, tau * k)
                    checks += 1
                    if lhs != rhs:
                        if len(failures) < 5:
                            failures.append([rule, w, tau, k, lhs, rhs])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def blocked_invariance_scan(rules: Sequence[int] = tuple(range(256)),
                            widths: Sequence[int] = (1, 2, 3),
                            taus: Sequence[int] = (1, 2, 3)) -> Dict[str, object]:
    """Verify stacked time blocking preserves the Myhill-Nerode class count."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            fine = block_transducer(rule, w, 0)
            q_fine = minimize(fine)["q"]
            for tau in taus:
                blocked = block_power(fine, tau, stacked=True)
                q_blocked = minimize(blocked)["q"]
                checks += 1
                if q_blocked != q_fine:
                    if len(failures) < 5:
                        failures.append([rule, w, tau, q_fine, q_blocked])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def decimation_reduction_scan(rules: Sequence[int] = tuple(range(256)),
                              widths: Sequence[int] = (2, 3),
                              tau: int = 2) -> Dict[str, object]:
    reductions = []
    checks = 0
    for rule in rules:
        for w in widths:
            fine = block_transducer(rule, w, 0)
            q_fine = minimize(fine)["q"]
            dec = block_power(fine, tau, stacked=False)
            q_dec = minimize(dec)["q"]
            checks += 1
            if q_dec < q_fine:
                reductions.append([rule, w, q_fine, q_dec])
    return {"checks": checks, "reduction_count": len(reductions),
            "reductions": reductions}


def boost_state_count_scan(rules: Sequence[int] = tuple(range(256)),
                           widths: Sequence[int] = (2, 3),
                           vs: Sequence[int] = (-2, -1, 0, 1, 2)) -> Dict[str, object]:
    diffs = []
    table: Dict[str, Dict[str, int]] = {}
    checks = 0
    for rule in rules:
        for w in widths:
            counts = {}
            for v in vs:
                q = minimize(block_transducer(rule, w, v))["q"]
                counts[str(v)] = q
                checks += 1
            q0 = counts["0"]
            for v in vs:
                if v != 0 and counts[str(v)] != q0:
                    diffs.append([rule, w, v, q0, counts[str(v)]])
            table[f"{rule}:{w}"] = counts
    return {"checks": checks, "diff_count": len(diffs), "diffs": diffs, "table": table}


def coarse_grain_commutation_scan(rules: Sequence[int] = tuple(range(256)),
                                  widths: Sequence[int] = (2, 3, 4)) -> Dict[str, object]:
    total = 0
    nonconstant = []
    constant = 0
    commuting_reduction = []
    for w in widths:
        pis = pi_functions(w)
        for name, pi in pis.items():
            for rule in rules:
                fine = block_transducer(rule, w, 0)
                qm = minimize(fine)
                q_fine = qm["q"]
                const_info = pi_boundary_constant(qm["classes"], pi)
                obs = observed_machine(fine, pi)
                q_obs = minimize(obs)["q"]
                total += 1
                if const_info["constant"]:
                    constant += 1
                    # verify commuting: minimize quotient of fine machine with induced pi output
                    if q_obs < q_fine and len(commuting_reduction) < 12:
                        commuting_reduction.append([rule, w, name, q_fine, q_obs])
                else:
                    if len(nonconstant) < 12:
                        nonconstant.append([rule, w, name, q_fine, q_obs,
                                            const_info["witness"]])
    return {
        "total_cases": total,
        "constant_on_classes": constant,
        "nonconstant_count": total - constant,
        "nonconstant_examples": nonconstant,
        "commuting_reduction_examples": commuting_reduction,
    }


def coarse_grain_witness_rule0_w3_center() -> Dict[str, object]:
    w = 3
    rule = 0
    pi = pi_functions(w)["center"]
    fine = block_transducer(rule, w, 0)
    qm = minimize(fine)
    const_info = pi_boundary_constant(qm["classes"], pi)
    obs = observed_machine(fine, pi)
    qom = minimize(obs)
    return {
        "rule": rule,
        "w": w,
        "pi_name": "center",
        "pi_values": pi,
        "fine_q": qm["q"],
        "fine_classes": qm["classes"],
        "pi_constant_on_fine_classes": const_info["constant"],
        "pi_class_witness": const_info["witness"],
        "coarse_observed_q": qom["q"],
        "coarse_observed_classes": qom["classes"],
    }


def check_coarse_grain_commutation_when_constant(widths: Sequence[int] = (2, 3),
                                                 rules: Sequence[int] = tuple(range(256))) -> Dict[str, object]:
    """If pi is constant on fine classes, verify min(M_pi) == min(Q/equiv with pi output)."""
    checks = 0
    failures = []
    for w in widths:
        for name, pi in pi_functions(w).items():
            for rule in rules:
                fine = block_transducer(rule, w, 0)
                qm = minimize(fine)
                info = pi_boundary_constant(qm["classes"], pi)
                if not info["constant"]:
                    continue
                obs = observed_machine(fine, pi)
                q_obs = minimize(obs)
                # induced map on quotient classes
                vals = {}
                for s, c in enumerate(qm["classes"]):
                    vals[c] = pi[s]
                qcm = {
                    "kind": "quotient_pi",
                    "n_states": qm["q"],
                    "input_alphabet": qm["input_alphabet"],
                    "output_alphabet": len(set(vals.values())),
                    "trans": qm["trans"],
                    "out": [[vals[c]] * qm["input_alphabet"] for c in range(qm["q"])],
                    "input_bits": qm["input_bits"],
                    "output_bits": qm["output_bits"],
                }
                q_qm = minimize(qcm)
                checks += 1
                iso = machines_isomorphic(q_obs, q_qm) if q_obs["q"] == q_qm["q"] else False
                if not iso and len(failures) < 5:
                    failures.append([rule, w, name, q_obs["q"], q_qm["q"]])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def observation_monotonicity_scan(widths: Sequence[int] = (2, 3),
                                  rules: Sequence[int] = tuple(range(256))) -> Dict[str, object]:
    """Exact check: identity output refines all observations; coarse observations may merge."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            full = block_transducer(rule, w, 0)
            # full-state observation (injective)
            ident = list(range(1 << w))
            q_full = minimize(observed_machine(full, ident))["q"]
            # edge-output observation equals the block default output
            edge = [((x & 1) << 1) | ((x >> (w - 1)) & 1) for x in range(1 << w)]
            q_edge = minimize(observed_machine(full, edge))["q"]
            checks += 1
            if q_edge > q_full:
                failures.append([rule, w, q_full, q_edge])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def cost_transformation_check(rules: Sequence[int] = (0, 60, 90, 102, 170),
                              widths: Sequence[int] = (2, 3),
                              vs: Sequence[int] = (-2, -1, 0, 1, 2),
                              taus: Sequence[int] = (2, 3)) -> Dict[str, object]:
    """Verify declared cost transformation rules against exact computed machine costs."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            base = minimize(block_transducer(rule, w, 0))
            base_cost = cost_vector(base)
            mir = minimize(block_transducer(mirror_rule(rule), w, 0))
            checks += 1
            if cost_after_mirror(base_cost) != cost_vector(mir):
                failures.append(["mirror", rule, w])
            for v in vs:
                bm = minimize(block_transducer(rule, w, v))
                predicted = cost_after_boost(base_cost, w, v, bm["q"], shifting_charge=False)
                checks += 1
                if predicted != cost_vector(bm):
                    failures.append(["boost", rule, w, v, predicted, cost_vector(bm)])
            for tau in taus:
                bm = minimize(block_power(block_transducer(rule, w, 0), tau, stacked=True))
                predicted = cost_after_time_block(base_cost, tau, stacked=True)
                actual = cost_vector(bm, clock_bits=ceil_log2(tau))
                checks += 1
                if predicted != actual:
                    failures.append(["time_block", rule, w, tau, predicted, actual])
            for name, pi in pi_functions(w).items():
                obs = minimize(observed_machine(block_transducer(rule, w, 0), pi))
                predicted = cost_after_coarse_grain(base_cost, obs["q"], len(set(pi)), 1 << w)
                actual = cost_vector(obs, encoder_table_bits=(1 << w) * ceil_log2(len(set(pi))))
                checks += 1
                if predicted != actual:
                    failures.append(["coarse", rule, w, name, predicted, actual])
    return {"checks": checks, "failures": failures[:5], "fail_count": len(failures)}


def boost_transducer_simulation_check(rules: Sequence[int] = (0, 30, 60, 90, 102, 170, 255),
                                      widths: Sequence[int] = (2, 3),
                                      vs: Sequence[int] = (-2, -1, 0, 1, 2),
                                      n_ring: int = 11, steps: int = 3) -> Dict[str, object]:
    """Verify boosted width-w transducer matches the lab ring moving window exactly."""
    checks = 0
    failures = []
    for rule in rules:
        for w in widths:
            for v in vs:
                machine = block_transducer(rule, w, v)
                ext = machine["ext_positions"]
                # choose several ring configs; positions are read modulo n_ring
                for init in range(1 << min(n_ring, 4)):
                    traj = ring_evolve(rule, init, steps, n_ring)
                    for t in range(steps):
                        def lab_bit(pos: int, tt: int) -> int:
                            return (traj[tt] >> ((pos + v * tt) % n_ring)) & 1
                        state = 0
                        for i in range(w):
                            state |= lab_bit(i, t) << i
                        u = 0
                        for k, j in enumerate(ext):
                            u |= lab_bit(j, t) << k
                        next_state = machine["trans"][state][u]
                        expected = 0
                        for i in range(w):
                            expected |= lab_bit(i, t + 1) << i
                        checks += 1
                        if next_state != expected and len(failures) < 5:
                            failures.append([rule, w, v, init, t])
    return {"checks": checks, "failures": failures, "fail_count": len(failures)}


def frame_scale_table(rules: Sequence[int] = (60, 90, 102, 170), widths: Sequence[int] = (2, 3),
                      taus: Sequence[int] = (2, 3), vs: Sequence[int] = (0, 1, 2)) -> List[Dict[str, object]]:
    """Exact frame/scale comparison table (minimal state counts and cost vectors)."""
    rows = []
    for rule in rules:
        for w in widths:
            base = minimize(block_transducer(rule, w, 0))
            base_cost = cost_vector(base)
            rows.append({
                "rule": rule, "w": w, "frame": "lab_v0", "tau": 1,
                "q": base["q"], "cost": base_cost,
            })
            # mirror frame
            mir = minimize(block_transducer(mirror_rule(rule), w, 0))
            rows.append({
                "rule": rule, "w": w, "frame": "mirror_rule", "mirror_of": mirror_rule(rule),
                "tau": 1, "q": mir["q"], "cost": cost_vector(mir),
            })
            # boosts (moving frame)
            for v in vs:
                bm = minimize(block_transducer(rule, w, v))
                bc = cost_after_boost(base_cost, w, v, bm["q"], shifting_charge=True)
                rows.append({
                    "rule": rule, "w": w, "frame": f"boost_v{v}", "tau": 1,
                    "q": bm["q"], "cost": bc,
                })
            # time blocking (stacked)
            for tau in taus:
                bm = minimize(block_power(block_transducer(rule, w, 0), tau, stacked=True))
                bc = cost_after_time_block(base_cost, tau, stacked=True)
                rows.append({
                    "rule": rule, "w": w, "frame": "lab_v0", "tau": tau,
                    "q": bm["q"], "cost": bc,
                })
            # coarse graining parity and center
            for pname in ("center", "parity"):
                pi = pi_functions(w)[pname]
                obs = minimize(observed_machine(block_transducer(rule, w, 0), pi))
                bc = cost_after_coarse_grain(base_cost, obs["q"], len(set(pi)), 1 << w)
                rows.append({
                    "rule": rule, "w": w, "frame": f"coarse_{pname}", "tau": 1,
                    "q": obs["q"], "cost": bc,
                })
    return rows


def run_all() -> Dict[str, object]:
    mirror_cls = mirror_classification()
    boost_scan = boost_standard_rule_scan()
    mirror_iso = mirror_isomorphism_scan()
    horizon_stab = myhill_nerode_horizon_stabilization()
    ring_mirror = check_ring_mirror_covariance()
    ring_boost = check_ring_boost_covariance()
    r60 = check_rule60_boost_equals_102()
    block_inv = blocked_invariance_scan()
    horizon_block = finite_horizon_time_block_check()
    decimation = decimation_reduction_scan()
    decimation_witness = decimation_mealy_counterexample()
    time_varying = time_varying_counterexample()
    ca_time_varying = ca_time_varying_origin_shift()
    cost_check = cost_transformation_check()
    boost_q = boost_state_count_scan()
    boost_sim = boost_transducer_simulation_check()
    cg = coarse_grain_commutation_scan()
    cg_witness = coarse_grain_witness_rule0_w3_center()
    cg_commute = check_coarse_grain_commutation_when_constant()
    obs_mono = observation_monotonicity_scan()
    table = frame_scale_table()

    # specific boost non-invariance witness: Rule 90 w=3
    r90_w3 = {}
    for v in (-2, -1, 0, 1, 2):
        m = block_transducer(90, 3, v)
        r90_w3[str(v)] = {
            "q": minimize(m)["q"],
            "ext_positions": m["ext_positions"],
            "input_alphabet": m["input_alphabet"],
            "cost": cost_vector(minimize(m)),
        }
    # fixed-frame Rule 60 vs mirror 102 ring witness
    r60_102_witness = ring_fixed_frame_witness(60, 102)
    # frame table summaries
    return {
        "lane": "round9_renorm_frame",
        "model": {
            "rule": "f_R(l,c,h)=(R>>(4*l+2*c+h))&1",
            "state": "x in {0,1}^w, all initial rows",
            "boundary": "port boundary: arbitrary external boundary bits; ring checks periodic",
            "output": "current edge pair (x_0,x_{w-1}) encoded 2*x_0+x_{w-1}",
            "timing": "emits y_t=lambda(x_t), then applies u_t to reach x_{t+1}",
            "field": "GF(2)",
            "arithmetic": "exact integer/GF(2); no floating point or SVD",
        },
        "mirror_classification": {
            "symmetric_count": mirror_cls["symmetric_count"],
            "pair_count": mirror_cls["pair_count"],
            "symmetric_rules": mirror_cls["symmetric_rules"],
            "named": mirror_cls["named"],
        },
        "mirror_isomorphism_scan": mirror_iso,
        "myhill_nerode_horizon_stabilization": horizon_stab,
        "ring_mirror_covariance": ring_mirror,
        "ring_boost_covariance": ring_boost,
        "rule60_boost_equals_102": r60,
        "rule60_vs_102_fixed_frame_witness": r60_102_witness,
        "boost_standard_rule_scan": boost_scan,
        "boost_transducer_simulation": boost_sim,
        "boost_state_count_scan": {
            "checks": boost_q["checks"],
            "diff_count": boost_q["diff_count"],
            "diffs": boost_q["diffs"][:20],
        },
        "rule90_w3_boost_table": r90_w3,
        "blocked_invariance_scan": block_inv,
        "finite_horizon_time_block_check": horizon_block,
        "decimation_reduction_scan": {
            "checks": decimation["checks"],
            "reduction_count": decimation["reduction_count"],
            "reductions": decimation["reductions"][:20],
        },
        "decimation_mealy_witness": decimation_witness,
        "time_varying_witness": time_varying,
        "ca_time_varying_origin_shift": ca_time_varying,
        "cost_transformation_check": cost_check,
        "coarse_grain_commutation_scan": cg,
        "coarse_grain_witness_rule0_w3_center": cg_witness,
        "coarse_grain_commutation_when_constant": cg_commute,
        "observation_monotonicity_scan": obs_mono,
        "frame_scale_table": table,
        "total_frame_scale_rows": len(table),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_all(), indent=2, sort_keys=True))
