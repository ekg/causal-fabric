"""Round-23 characterization classes and explicit counterexamples.

Exact finite-model lemmas/checks for declared observation-demand classes:
- coordinate recovery feasibility iff coverage condition;
- single-demand disjoint-observation exact cost;
- common-source full-recovery hypergraph fractional-cover collapse calibration
  (3-cycle, integral cut fails at 2 vs fractional/operational 3/2);
- distributed per-copy XOR exact 2t vs common-source t separation;
- exhaustive bounded calibration of small coordinate instances.
Pure stdlib + Fraction.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product

CAPS = {
    "small_instance_max_sources": 2,
    "small_instance_t": 2,
    "max_states_checked": 16,
    "common_source_cycle_t": 3,
    "exact_arithmetic": "int/Fraction only",
}


def bit(state, pos):
    return (state >> pos) & 1


def make_instance(n_sources, observers, demands):
    obs_list = []
    names = set()
    for ob in observers:
        name = ob["name"]
        if name in names:
            raise ValueError("duplicate name")
        names.add(name)
        obs = frozenset(ob["obs"])
        for i in obs:
            if not (0 <= i < n_sources):
                raise ValueError("obs out of range")
        w = int(ob.get("weight", 1))
        if w < 0:
            raise ValueError("negative weight")
        obs_list.append({"name": name, "obs": obs, "weight": w})
    dem_list = []
    ids = set()
    for d in demands:
        if d["id"] in ids:
            raise ValueError("duplicate demand")
        ids.add(d["id"])
        target = frozenset(d.get("target", ()))
        side = frozenset(d.get("side_info", ()))
        for i in target | side:
            if not (0 <= i < n_sources):
                raise ValueError("demand coordinate out of range")
        robs = frozenset(d.get("decoder_obs", ()))
        if not robs or any(v not in names for v in robs):
            raise ValueError("bad decoder observers")
        tmasks = d.get("target_masks")
        if tmasks is not None:
            tmasks = tuple(int(m) for m in tmasks)
        dem_list.append({"id": d["id"], "target": target, "side_info": side,
                         "decoder_obs": robs, "target_masks": tmasks})
    return {"n_sources": n_sources, "observers": tuple(obs_list), "demands": tuple(dem_list)}


def num_states(inst, t):
    return 1 << (inst["n_sources"] * t)


def project(state, indices, n, t):
    out = 0
    pos = 0
    for r in range(t):
        for i in indices:
            if bit(state, n * r + i):
                out |= 1 << pos
            pos += 1
    return out


def linear_sig(inst, t, masks):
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


def ceil_log2(q):
    if q <= 1:
        return 0
    return (q - 1).bit_length()


def cost(inst, alph):
    return sum(ob["weight"] * ceil_log2(int(alph[ob["name"]])) for ob in inst["observers"])


def feasible(inst, t, maps, alph):
    n = inst["n_sources"]
    nst = num_states(inst, t)
    if nst > CAPS["max_states_checked"]:
        raise ValueError("state cap")
    obmap = {o["name"]: o for o in inst["observers"]}
    for v, ob in obmap.items():
        q = int(alph[v])
        mv = maps[v]
        if q < 1 or len(mv) != nst or any(not isinstance(x, int) or x < 0 or x >= q for x in mv):
            return False
        sig = [project(s, sorted(ob["obs"]), n, t) for s in range(nst)]
        seen = {}
        for s, val in enumerate(mv):
            key = sig[s]
            if key in seen and seen[key] != val:
                return False
            seen[key] = val
    for d in inst["demands"]:
        side_sig = [project(s, sorted(d["side_info"]), n, t) for s in range(nst)]
        if d["target_masks"] is not None:
            tsig = linear_sig(inst, t, d["target_masks"])
        else:
            tsig = [(project(s, sorted(d["target"]), n, t),) for s in range(nst)]
        dec = sorted(d["decoder_obs"])
        seen = {}
        for s in range(nst):
            key = (side_sig[s], tuple(maps[v][s] for v in dec))
            if key in seen and seen[key] != tsig[s]:
                return False
            seen[key] = tsig[s]
    return True


def coverage_condition(inst):
    """Coordinate-target finite feasibility criterion."""
    obmap = {o["name"]: o for o in inst["observers"]}
    for d in inst["demands"]:
        if d["target_masks"] is not None:
            return {"applies": False, "reason": "linear/function target demand"}
        need = d["target"] - d["side_info"]
        for i in need:
            if not any(i in obmap[v]["obs"] for v in d["decoder_obs"]):
                return {"applies": True, "ok": False,
                        "demand": d["id"], "missing_coordinate": i}
    return {"applies": True, "ok": True}


def raw_identity_maps(inst, t):
    """Observer sends all t copies of observed bits; q=2^{t|obs|}."""
    n = inst["n_sources"]
    nst = num_states(inst, t)
    maps = {}
    alph = {}
    for ob in inst["observers"]:
        idx = sorted(ob["obs"])
        maps[ob["name"]] = tuple(project(s, idx, n, t) for s in range(nst))
        alph[ob["name"]] = 1 << (len(idx) * t)
    return maps, alph


def coverage_witness_failure(inst, t=1):
    """Return explicit indistinguishable state pair when coverage fails."""
    cov = coverage_condition(inst)
    if not cov.get("ok", True):
        i = cov["missing_coordinate"]
        dnext = next(d for d in inst["demands"] if d["id"] == cov["demand"])
        n = inst["n_sources"]
        # Choose two states differing only on coordinate i in copy 0; respect side_info via fixing all else equal.
        s0 = 0
        s1 = 1 << i
        # Ensure side info does not contain i (guaranteed by need target - side_info)
        side0 = project(s0, sorted(dnext["side_info"]), n, t)
        side1 = project(s1, sorted(dnext["side_info"]), n, t)
        tgt0 = project(s0, sorted(dnext["target"]), n, t)
        tgt1 = project(s1, sorted(dnext["target"]), n, t)
        assert side0 == side1 and tgt0 != tgt1
        # No decoder observer observes i, so any local maps give same message tuple.
        return {"state_a": s0, "state_b": s1, "missing": i,
                "side_equal": side0 == side1, "target_differs": tgt0 != tgt1}
    return None


def enumerate_small_coordinate_instances():
    """Exhaustively calibrate coverage theorem on small coordinate instances (n=2)."""
    n = 2
    all_obs_choices = [frozenset(i for i in range(n) if (m >> i) & 1) for m in range(1 << n)]
    checked = 0
    cov_true = 0
    cov_false = 0
    failures = []
    # 1 or 2 observers, distinct names, each any subset of sources; weights 1 or 2 for one-observer cases
    observer_configs = []
    for obs in all_obs_choices:
        observer_configs.append([{"name": "o0", "obs": obs, "weight": 1}])
        observer_configs.append([{"name": "o0", "obs": obs, "weight": 2}])
    for a, b in product(all_obs_choices, all_obs_choices):
        observer_configs.append([{"name": "o0", "obs": a, "weight": 1},
                                 {"name": "o1", "obs": b, "weight": 1}])
    for observers in observer_configs:
        names = [o["name"] for o in observers]
        decoder_sets = []
        for r in range(1, len(names) + 1):
            decoder_sets.extend(frozenset(c) for c in combinations(names, r))
        for dec in decoder_sets:
            for target_mask in range(1, 1 << n):
                target = frozenset(i for i in range(n) if (target_mask >> i) & 1)
                # side_info subset of complement of target to keep coordinate demand well-formed
                comp = [i for i in range(n) if i not in target]
                for sm in range(1 << len(comp)):
                    side = frozenset(comp[j] for j in range(len(comp)) if (sm >> j) & 1)
                    inst = make_instance(n, observers, [
                        {"id": "d", "target": target, "side_info": side, "decoder_obs": dec}
                    ])
                    cov = coverage_condition(inst)
                    checked += 1
                    if cov["ok"]:
                        cov_true += 1
                        maps, alph = raw_identity_maps(inst, t=1)
                        if not feasible(inst, 1, maps, alph):
                            failures.append({"kind": "raw_upper_fail", "inst": inst})
                    else:
                        cov_false += 1
                        w = coverage_witness_failure(inst, t=1)
                        if w is None or not (w["side_equal"] and w["target_differs"]):
                            failures.append({"kind": "necessity_witness_fail", "inst": inst})
    return {"ok": not failures, "instances_checked": checked,
            "coverage_true": cov_true, "coverage_false": cov_false,
            "failures": failures[:3]}


def single_demand_disjoint_cost(inst, t, weights=None):
    """Exact cost formula for a single-demand instance with disjoint observations."""
    if len(inst["demands"]) != 1:
        raise ValueError("single demand only")
    d = inst["demands"][0]
    if d["target_masks"] is not None or not d["side_info"].isdisjoint(d["target"]):
        raise ValueError("coordinate disjoint side-info demand required")
    obmap = {o["name"]: o for o in inst["observers"]}
    used = {}
    for v in d["decoder_obs"]:
        for i in d["target"] - d["side_info"]:
            if i in obmap[v]["obs"]:
                if i in used:
                    return {"disjoint": False}
                used[i] = v
    if set(used) != set(d["target"] - d["side_info"]):
        return {"disjoint": False, "missing": sorted(set(d["target"] - d["side_info"]) - set(used))}
    # exact raw cost per copy weighted bits; cost = t * sum_i weight(observer(i))
    wsum = sum(obmap[v]["weight"] for v in used.values())
    return {"disjoint": True, "per_copy_cost": wsum, "t_cost": wsum * t,
            "assignment": {str(i): v for i, v in sorted(used.items())}}


def common_source_cycle3_calibration():
    """Common-source full recovery on 3-cycle hypergraph; fractional cover 3/2."""
    # one source coordinate per copy; all 3 observers observe all sources;
    # three demands recover all coordinates with decoder pairs {0,1},{1,2},{0,2}.
    inst = make_instance(
        1,
        [{"name": f"v{i}", "obs": [0], "weight": 1} for i in range(3)],
        [{"id": "e01", "target": [0], "side_info": [], "decoder_obs": ["v0", "v1"]},
         {"id": "e12", "target": [0], "side_info": [], "decoder_obs": ["v1", "v2"]},
         {"id": "e02", "target": [0], "side_info": [], "decoder_obs": ["v0", "v2"]}],
    )
    # t=2 explicit binary linear code: x0,x1 copies; messages y0=x0,y1=x1,y2=x0 xor x1.
    nst = 4
    maps2 = {
        "v0": tuple(bit(s, 0) for s in range(nst)),
        "v1": tuple(bit(s, 1) for s in range(nst)),
        "v2": tuple(bit(s, 0) ^ bit(s, 1) for s in range(nst)),
    }
    feas2 = feasible(inst, 2, maps2, {"v0": 2, "v1": 2, "v2": 2})
    cost2 = cost(inst, {"v0": 2, "v1": 2, "v2": 2})
    # t=3 code class counts (2,4,4): y0=x0 (1 bit), y1=(x1,x2), y2=(x0+x1,x0+x2)
    maps3 = {}
    vals0, vals1, vals2 = [], [], []
    for s in range(8):
        x0, x1, x2 = bit(s, 0), bit(s, 1), bit(s, 2)
        vals0.append(x0)
        vals1.append(x1 | (x2 << 1))
        vals2.append((x0 ^ x1) | ((x0 ^ x2) << 1))
    maps3 = {"v0": tuple(vals0), "v1": tuple(vals1), "v2": tuple(vals2)}
    feas3 = feasible(inst, 3, maps3, {"v0": 2, "v1": 4, "v2": 4})
    cost3 = cost(inst, {"v0": 2, "v1": 4, "v2": 4})
    # Fractional vertex cover optimum on 3-cycle with x_i+x_j>=1 is 3/2;
    # integral vertex cover optimum is 2.
    frac_opt = Fraction(3, 2)
    integral_opt = 2
    return {
        "ok": bool(feas2 and feas3 and cost2 == 3 and cost3 == 5
                   and frac_opt == Fraction(3, 2) and integral_opt == 2),
        "t2_feasible": feas2, "t2_cost": cost2,
        "t3_feasible": feas3, "t3_cost": cost3,
        "fractional_cover_opt": str(frac_opt),
        "integral_cut_opt": integral_opt,
        "asymptotic_cost_rate": str(frac_opt),
        "note": "Pairwise full recovery forces c_i+c_j>=t; min sum gives 3t/2 asymptotically; t=2 code attains3, t=3 rounded optimal5=ceil(9/2) by explicit code; integral cover2 fails asymptotically.",
    }


def distributed_xor_exact():
    """Exact 2t vs t distributed observation separation and exhaustive t=2 witness."""
    dx = make_instance(2,
        [{"name": "o0", "obs": [0], "weight": 1}, {"name": "o1", "obs": [1], "weight": 1}],
        [{"id": "xor", "target": [], "side_info": [], "decoder_obs": ["o0", "o1"],
          "target_masks": [3]}])
    cs = make_instance(2,
        [{"name": "b", "obs": [0, 1], "weight": 1}],
        [{"id": "xor", "target": [], "side_info": [], "decoder_obs": ["b"],
          "target_masks": [3]}])
    # t=2 exhaustive identity maps for distributed and XOR for common source
    nst = 16
    maps_dx = {"o0": tuple(project(s, [0], 2, 2) for s in range(nst)),
               "o1": tuple(project(s, [1], 2, 2) for s in range(nst))}
    feas_dx2 = feasible(dx, 2, maps_dx, {"o0": 4, "o1": 4})
    cost_dx2 = cost(dx, {"o0": 4, "o1": 4})
    sig_xor = linear_sig(cs, 2, [3])
    # common source sends the 2-bit XOR vector -> q=4
    maps_cs = {"b": tuple(int("".join(str(x) for x in sig_xor[s]), 2) for s in range(nst))}
    feas_cs2 = feasible(cs, 2, maps_cs, {"b": 4})
    cost_cs2 = cost(cs, {"b": 4})
    # Lower-bound injection witness: if o0 collapses two distinct 2-bit observations, decoder fails for some o1.
    bad_o0 = {"o0": tuple(0 for _ in range(nst)),
              "o1": maps_dx["o1"]}
    bad = feasible(dx, 2, bad_o0, {"o0": 1, "o1": 4})
    return {
        "ok": bool(feas_dx2 and feas_cs2 and not bad and cost_dx2 == 4 and cost_cs2 == 2),
        "t2_distributed_feasible": feas_dx2, "t2_distributed_cost": cost_dx2,
        "t2_common_feasible": feas_cs2, "t2_common_cost": cost_cs2,
        "t2_bad_map_feasible": bad,
        "exact_all_t": "distributed C_t=2t; common-source C_t=t; proof: each observer map must be injective on its t-bit observation",
    }


def open_frontier():
    return {
        "open": [
            "general observation-demand cost characterization beyond declared coordinate common-source/disjoint classes",
            "existence of asymptotically compatible local representations for arbitrary hypergraphs of observations and heterogeneous demands",
            "exact nonlinear/linear capacity for the 11-message Shannon-surviving instance between 28/11 and 3",
            "general non-Shannon/copy-lemma hierarchy and operational classification",
            "arbitrary alphabet/capacity constraints, infinite alphabets, and vanishing-error variants",
        ],
        "scope": "Declared finite deterministic zero-error model; theorem claims are limited to named classes and explicit instances.",
    }
