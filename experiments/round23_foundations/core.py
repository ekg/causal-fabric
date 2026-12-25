"""Exact Round-23 foundations: distributed observation/demand model and tiers.

Pure stdlib + Fraction.  A finite instance has n_t source bits, a finite set of
observers each seeing a subset of source coordinates, and a finite list of
demands.  A t-block source is an assignment of t independent copies of all n_t
bits.  Each observer sends an arbitrary deterministic function on the t copies
of its observed coordinates.  A demand d recovers a target subset of source
coordinates from its side-information source subset and the message tuples of
its decoder observers.  Costs are weighted ceiling-bit message costs.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

CAPS = {
    "foundation_max_source_bits": 5,
    "foundation_max_block_t": 2,
    "foundation_state_enumeration_limit": 1024,
    "exact_arithmetic": "int/Fraction only",
}


def bit(state: int, pos: int) -> int:
    return (state >> pos) & 1


def subset_mask(indices, n: int) -> int:
    m = 0
    for i in indices:
        if not (0 <= i < n):
            raise ValueError(f"source index {i} out of range 0..{n-1}")
        m |= 1 << i
    return m


def state_project(state: int, indices, n: int, t: int) -> int:
    """Project a t-block state index onto chosen source indices and copies.

    Layout: copy r (0..t-1) occupies bits [n*r, n*r+n).
    """
    out = 0
    pos = 0
    for r in range(t):
        for i in indices:
            if bit(state, n * r + i):
                out |= 1 << pos
            pos += 1
    return out


def make_instance(n_sources, observers, demands):
    """Validate and freeze a finite distributed observation/demand instance.

    observers: list of dicts {name, obs (iterable source indices), weight (int>=0)}
    demands: list of dicts {id, target (source indices), side_info (source indices),
               decoder_obs (observer names)}
    """
    if n_sources < 1:
        raise ValueError("n_sources must be positive")
    obs_list = []
    names = set()
    for ob in observers:
        name = ob["name"]
        if name in names:
            raise ValueError(f"duplicate observer {name}")
        names.add(name)
        oset = frozenset(ob["obs"])
        for i in oset:
            if not (0 <= i < n_sources):
                raise ValueError("observer obs out of range")
        w = int(ob.get("weight", 1))
        if w < 0:
            raise ValueError("negative observer weight")
        obs_list.append({"name": name, "obs": oset, "weight": w})
    dem_list = []
    ids = set()
    for d in demands:
        did = d["id"]
        if did in ids:
            raise ValueError(f"duplicate demand id {did}")
        ids.add(did)
        target = frozenset(d["target"])
        side = frozenset(d.get("side_info", ()))
        for i in target | side:
            if not (0 <= i < n_sources):
                raise ValueError("demand source out of range")
        robs = frozenset(d.get("decoder_obs", ()))
        if not robs:
            raise ValueError("demand needs at least one decoder observer")
        for v in robs:
            if v not in names:
                raise ValueError(f"unknown decoder observer {v}")
        tmasks = d.get("target_masks")
        if tmasks is not None:
            tmasks = tuple(int(m) for m in tmasks)
            if any(m < 0 or m >= (1 << n_sources) for m in tmasks):
                raise ValueError("target mask out of range")
            if not tmasks:
                raise ValueError("target_masks must be nonempty")
        dem_list.append({"id": did, "target": target, "side_info": side,
                         "decoder_obs": robs, "target_masks": tmasks})
    return {
        "n_sources": n_sources,
        "observers": tuple(obs_list),
        "demands": tuple(dem_list),
    }


def observer_by_name(inst):
    return {o["name"]: o for o in inst["observers"]}


def num_states(inst, t):
    return 1 << (inst["n_sources"] * t)


def ceil_log2(q: int) -> int:
    if q <= 1:
        return 0
    return (q - 1).bit_length()


def weighted_ceiling_cost(inst, alphabet_sizes):
    total = 0
    for ob in inst["observers"]:
        q = int(alphabet_sizes[ob["name"]])
        if q < 1:
            raise ValueError("alphabet size must be >=1")
        total += ob["weight"] * ceil_log2(q)
    return total


def signature_cache(inst, t, indices):
    """For every state, projected integer signature on indices."""
    n = inst["n_sources"]
    nst = num_states(inst, t)
    return [state_project(s, indices, n, t) for s in range(nst)]


def linear_target_signature(inst, t, masks):
    """Target signature over t copies for several GF(2)-linear masks on source bits."""
    n = inst["n_sources"]
    nst = num_states(inst, t)
    out = []
    for s in range(nst):
        vals = []
        for r in range(t):
            block = (s >> (n * r)) & ((1 << n) - 1)
            for m in masks:
                vals.append((block & m).bit_count() & 1)
        out.append(tuple(vals))
    return out


def check_feasible_maps(inst, t, maps, alphabet_sizes, require_dependence=True):
    """Exact finite check of deterministic local message maps and decoding.

    maps[observer_name] is a tuple/list of length num_states(inst,t) giving the
    message value (int in [0,q_v)).  If require_dependence, message must be
    constant on states with identical observer projection.
    """
    nst = num_states(inst, t)
    if nst > CAPS["foundation_state_enumeration_limit"]:
        raise ValueError("state enumeration cap exceeded")
    obmap = observer_by_name(inst)
    for ob in inst["observers"]:
        v = ob["name"]
        q = int(alphabet_sizes[v])
        if q < 1:
            return {"ok": False, "reason": f"bad alphabet {v}"}
        mv = maps[v]
        if len(mv) != nst:
            return {"ok": False, "reason": f"map length {v}"}
        if any((not isinstance(val, int)) or val < 0 or val >= q for val in mv):
            return {"ok": False, "reason": f"map range {v}"}
        if require_dependence:
            sig = signature_cache(inst, t, sorted(ob["obs"]))
            seen = {}
            for s, val in enumerate(mv):
                key = sig[s]
                if key in seen and seen[key] != val:
                    return {"ok": False, "reason": f"observer {v} depends on unobserved bits"}
                seen[key] = val
    for d in inst["demands"]:
        side_sig = signature_cache(inst, t, sorted(d["side_info"]))
        if d.get("target_masks") is not None:
            target_sig = linear_target_signature(inst, t, d["target_masks"])
        else:
            target_sig = signature_cache(inst, t, sorted(d["target"]))
        dec = sorted(d["decoder_obs"])
        msg_tuples = [tuple(maps[v][s] for v in dec) for s in range(nst)]
        seen = {}
        for s in range(nst):
            key = (side_sig[s], msg_tuples[s])
            ts = target_sig[s]
            if key in seen and seen[key] != ts:
                return {"ok": False, "reason": f"decoder ambiguity demand {d['id']}",
                        "state_a": seen[key], "state_b": s}
            seen[key] = ts
    return {"ok": True, "states_checked": nst}


def check_subadditivity_example():
    """Verify block concatenation construction on a nontrivial C5 t=1 map.

    The product map at t=2 sends (m_1(s0), m_1(s1)) in q^2 classes; cost is
    additive and the decoder operates blockwise.  We verify the concatenated
    C5 scalar code at t=2 exhaustively (1024 states) and compare costs.
    """
    inst = make_instance(
        5,
        [{"name": "broadcast", "obs": range(5), "weight": 1}],
        [{"id": f"r{i}", "target": [i],
          "side_info": [(i - 1) % 5, (i + 1) % 5], "decoder_obs": ["broadcast"]}
         for i in range(5)],
    )
    # scalar 3-bit C5 broadcast: two XOR bits + last bit
    def scalar_msg(bits5):
        return (bits5[0] ^ bits5[1]) | ((bits5[2] ^ bits5[3]) << 1) | (bits5[4] << 2)
    maps1 = {}
    vals = [scalar_msg([bit(s, i) for i in range(5)]) for s in range(32)]
    maps1["broadcast"] = tuple(vals)
    r1 = check_feasible_maps(inst, 1, maps1, {"broadcast": 8})
    # t=2 concatenated: state layout copy0 bits0..4, copy1 bits5..9
    vals2 = []
    for s in range(1024):
        b0 = [bit(s, i) for i in range(5)]
        b1 = [bit(s, 5 + i) for i in range(5)]
        vals2.append(scalar_msg(b0) | (scalar_msg(b1) << 3))
    maps2 = {"broadcast": tuple(vals2)}
    r2 = check_feasible_maps(inst, 2, maps2, {"broadcast": 64})
    cost1 = weighted_ceiling_cost(inst, {"broadcast": 8})
    cost2 = weighted_ceiling_cost(inst, {"broadcast": 64})
    return {
        "t1_feasible": r1["ok"],
        "t2_feasible": r2["ok"],
        "cost_t1": cost1,
        "cost_t2": cost2,
        "cost_additive": cost2 == 2 * cost1,
        "subadditivity_bound": "C_{t+s} <= C_t + C_s via product of block maps and alphabets",
    }


def cardinality_cut_bounds(inst):
    """Valid common-decoder cardinality/cut lower bounds.

    (1) Per-demand target cut: if side_info and target are disjoint, fixing side
        info and all non-target sources, decoder message tuple must distinguish
        2^{|target|} patterns, hence sum_{v in decoder} log2 q_v >= |target|.
    (2) Common-decoder set cut: for a decoder-observer set R and a subset S of
        source coordinates, if for every i in S some demand with decoder R has
        i in target and side_info disjoint from S, then fixing sources outside S,
        the R-message tuple must separate all 2^{|S|} assignments; hence
        sum_{v in R} log2 q_v >= |S|.
    Returns the list of valid cuts and maximum unweighted lower bound on sum log q.
    """
    n = inst["n_sources"]
    cuts = []
    best = Fraction(0)
    for d in inst["demands"]:
        if d["side_info"].isdisjoint(d["target"]):
            cuts.append({"kind": "single_demand", "demand": d["id"],
                         "decoder_obs": sorted(d["decoder_obs"]),
                         "bound": len(d["target"]),
                         "reason": "target bits vary with side-info fixed"})
            best = max(best, Fraction(len(d["target"])))
    groups = {}
    for d in inst["demands"]:
        groups.setdefault(frozenset(d["decoder_obs"]), []).append(d)
    for R, ds in groups.items():
        for mask in range(1, 1 << n):
            S = frozenset(i for i in range(n) if (mask >> i) & 1)
            covered = set()
            for d in ds:
                if d["side_info"].isdisjoint(S):
                    covered |= (d["target"] & S)
            if covered == S:
                cuts.append({"kind": "common_decoder_cut", "decoder_obs": sorted(R),
                             "source_set": sorted(S), "bound": len(S),
                             "reason": "each i in S targeted with side-info disjoint from S"})
                best = max(best, Fraction(len(S)))
    return {"cuts": cuts, "max_unweighted_log_bound": best}


def entropy_shannon_inequality(mask_a: int, mask_b: int, h: dict[int, Fraction]):
    """Return h(A)+h(B)-h(A|B)-h(A&B), >=0 for a Shannon entropy vector."""
    return (h[mask_a] + h[mask_b] - h[mask_a | mask_b] - h[mask_a & mask_b])


def verify_shannon_polymatroid(n_vars: int, h: dict[int, Fraction], check_all_pairs=True):
    """Exact verification of normalized polymatroid axioms on n_vars variables."""
    full = (1 << n_vars) - 1
    if h.get(0) != 0:
        return {"ok": False, "reason": "h(empty)!=0"}
    if any(m < 0 for m in h):
        return {"ok": False, "reason": "negative mask"}
    for mask in range(1 << n_vars):
        if mask not in h:
            return {"ok": False, "reason": f"missing mask {mask}"}
    # monotonicity over all B subset A
    mono_checks = 0
    for A in range(1 << n_vars):
        B = A
        while True:
            if h[A] < h[B]:
                return {"ok": False, "reason": "monotonicity", "A": A, "B": B}
            mono_checks += 1
            if B == 0:
                break
            B = (B - 1) & A
    submod_checks = 0
    if check_all_pairs:
        for A in range(1 << n_vars):
            for B in range(A + 1, 1 << n_vars):
                val = h[A] + h[B] - h[A | B] - h[A & B]
                if val < 0:
                    return {"ok": False, "reason": "submodularity", "A": A, "B": B,
                            "defect": str(val)}
                submod_checks += 1
    return {"ok": True, "mono_checks": mono_checks, "submod_checks": submod_checks}


def entropy_information(h, A, B, C=0):
    """I(A;B|C)=H(A,C)+H(B,C)-H(A,B,C)-H(C) as Fraction."""
    return h[A | C] + h[B | C] - h[A | B | C] - h[C]


def relaxation_tiers(inst):
    """Declare the Round-23 relaxation hierarchy and failed/succeeded attribution.

    The actual quantitative lower/upper certificates for the 11-message Shannon
    separation are verified in the dedicated separation lane; here we return the
    common hierarchy contract and the small-model cut bound.
    """
    cut = cardinality_cut_bounds(inst)
    return {
        "tiers": [
            {"level": 0, "name": "cardinality/cut/MAIS", "constraints": "projection/decoder cardinality cuts",
             "scope": "necessary; exact finite instances and common-decoder cuts"},
            {"level": 1, "name": "Shannon entropy polymatroid", "constraints": "monotonicity + all submodularity",
             "scope": "necessary for arbitrary deterministic nonlinear zero-error codes"},
            {"level": 2, "name": "stronger non-Shannon/copy-lemma", "constraints": "valid entropic inequalities beyond Shannon (e.g. Zhang-Yeung / Ingleton for linear)",
             "scope": "valid universal entropy inequalities; used where Shannon is insufficient"},
            {"level": 3, "name": "operational compatibility", "constraints": "actual deterministic t-block message/decoder maps",
             "scope": "finite feasibility; arbitrary nonlinear local maps"},
            {"level": 4, "name": "asymptotic compatible organization", "constraints": "C_infinity via subadditive block concatenation/Fekete",
             "scope": "limits/bounds from all-t constructions and lower bounds; no finite-block-only inference"},
        ],
        "instance_cut_bound": cut,
        "scope": "finite deterministic zero-error model; no universal classification beyond declared instances",
    }


def c5_instance():
    return make_instance(
        5,
        [{"name": "broadcast", "obs": range(5), "weight": 1}],
        [{"id": f"receiver_{i}", "target": [i],
          "side_info": [(i - 1) % 5, (i + 1) % 5], "decoder_obs": ["broadcast"]}
         for i in range(5)],
    )


def distributed_xor_instance():
    """Two observers seeing disjoint source bits; single demand recovers both.

    Observers O0 sees bit0, O1 sees bit1; a decoder receives both messages and
    must recover the pair (x0,x1).  Each message must distinguish 2 values, so
    sum bits >=2; a common source observing both would need only1 bit for XOR
    but here source recovery requires both bits (calibration of distributed
    observation cost).
    """
    return make_instance(
        2,
        [{"name": "o0", "obs": [0], "weight": 1},
         {"name": "o1", "obs": [1], "weight": 1}],
        [{"id": "both", "target": [0, 1], "side_info": [],
          "decoder_obs": ["o0", "o1"]}],
    )


def distributed_xor_function_instance():
    """Two observers each see one bit; demand is per-copy XOR (target_masks=[3])."""
    return make_instance(
        2,
        [{"name": "o0", "obs": [0], "weight": 1},
         {"name": "o1", "obs": [1], "weight": 1}],
        [{"id": "xor_all", "target": [], "side_info": [],
          "decoder_obs": ["o0", "o1"], "target_masks": [3]}],
    )


def common_source_xor_instance():
    """One observer sees both bits and broadcasts XOR; cost 1 per copy."""
    return make_instance(
        2,
        [{"name": "broadcast", "obs": [0, 1], "weight": 1}],
        [{"id": "xor_all", "target": [], "side_info": [],
          "decoder_obs": ["broadcast"], "target_masks": [3]}],
    )
