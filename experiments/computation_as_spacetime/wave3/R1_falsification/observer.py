"""Blind observer for Wave-3 R1 generativity falsification suite.

Receives ONLY the public fabric record (opaque ids, parents, gate truth
tables, 8-bit outputs).  No family, seed, role, depth or truth is available.
Computes P(H), scalars S1-S12, and observer-relative novelty/learnability.
"""

from __future__ import annotations

import json
import math
import zlib
from collections import Counter

HORIZONS = [4, 6, 8, 10, 12]
DELTA_LOSS = 0.05
EPS = 0.1
K = 3


def _apply_gate(gate, outs):
    k = len(outs)
    if k == 0 or gate is None or len(gate) != (1 << k):
        return None
    out = 0
    for probe in range(8):
        idx = 0
        for j in range(k):
            idx = (idx << 1) | ((outs[j] >> probe) & 1)
        out |= (gate[idx] & 1) << probe
    return out


def _essential(gate, outs, j):
    base = _apply_gate(gate, outs)
    abl = list(outs)
    abl[j] = 0
    return _apply_gate(gate, abl) != base


def _parse(public):
    mods = []
    for raw in public["modules"]:
        mods.append({
            "id": raw["id"],
            "parents": list(raw["parents"]),
            "gate": None if raw["gate"] is None else tuple(raw["gate"]),
            "output": int(raw["output"], 2),
            "raw_gate": None if raw["gate"] is None else tuple(raw["gate"]),
        })
    by_id = {m["id"]: m for m in mods}
    return mods, by_id


def _depth(by_id, mid, cache):
    if mid in cache:
        return cache[mid]
    m = by_id[mid]
    if not m["parents"]:
        cache[mid] = 0
    else:
        cache[mid] = 1 + max(_depth(by_id, p, cache) for p in m["parents"])
    return cache[mid]


def _analyse(public):
    mods, by_id = _parse(public)
    depths = {}
    for m in mods:
        m["depth"] = _depth(by_id, m["id"], depths)
    for m in mods:
        m["parent_mods"] = [by_id[p] for p in m["parents"]]
        outs = [pm["output"] for pm in m["parent_mods"]]
        if not m["parents"]:
            m["admissible"] = m["gate"] is None
            m["output_ok"] = True
            m["ess"] = []
        else:
            comp = _apply_gate(m["gate"], outs)
            m["admissible"] = comp is not None and comp == m["output"]
            m["output_ok"] = m["admissible"]
            m["ess"] = [] if not m["admissible"] else [
                j for j in range(len(outs)) if _essential(m["gate"], outs, j)]
    return mods, by_id


def _h_and_types(mods):
    out = {}
    for H in HORIZONS:
        sel = [m for m in mods if m["depth"] <= H]
        types_before_depth = {}
        for m in sel:
            types_before_depth.setdefault(m["depth"], set())
        for m in sel:
            types_before_depth[m["depth"]].add(m["output"])
        strict_parents = {}
        for m in sel:
            if not m["parents"] or not m["admissible"]:
                continue
            earlier = set()
            for d, ts in types_before_depth.items():
                if d < m["depth"]:
                    earlier |= ts
            new_type = m["output"] not in earlier
            if not new_type:
                continue
            for j, pm in enumerate(m["parent_mods"]):
                if j in m["ess"]:
                    strict_parents.setdefault(m["id"], []).append(pm["id"])
        chain = {}

        def clen(mid):
            if mid in chain:
                return chain[mid]
            best = 0
            for p in strict_parents.get(mid, []):
                best = max(best, clen(p) + 1)
            chain[mid] = best
            return best

        h = max((clen(m["id"]) for m in sel), default=0)
        out[H] = {
            "h": h,
            "N_types": len({m["output"] for m in sel}),
            "n_modules": len(sel),
        }
    return out


def _slope(h_by_H):
    incs = []
    for a, b in zip(HORIZONS[:-1], HORIZONS[1:]):
        incs.append((h_by_H[b]["h"] - h_by_H[a]["h"]) / (b - a))
    return sum(incs) / len(incs)


def _entropy(vals):
    if not vals:
        return 0.0
    c = Counter(vals)
    n = len(vals)
    return -sum((v / n) * math.log(v / n) for v in c.values())


def _scalars(public, mods, by_id):
    n = len(mods)
    max_depth = max(m["depth"] for m in mods)
    deepest = [m["output"] for m in mods if m["depth"] == max_depth]
    children = {m["id"]: [] for m in mods}
    for m in mods:
        for p in m["parents"]:
            children[p].append(m["id"])
    leaves = sum(1 for m in mods if not children[m["id"]])
    copies = sum(1 for m in mods
                 if m["parents"] and m["output"] in {pm["output"] for pm in m["parent_mods"]})
    raw_desc = {(m["raw_gate"], m["output"]) for m in mods}
    canonical = json.dumps(sorted(
        [{"parents": sorted(m["parents"]), "gate": m["raw_gate"], "output": m["output"]}
         for m in mods], key=lambda x: (x["output"], str(x["gate"]))), separators=(",", ":"))
    compressed = len(zlib.compress(canonical.encode()))
    # shortest assembly path from roots
    shortest = {}

    def sp(m):
        if m["id"] in shortest:
            return shortest[m["id"]]
        if not m["parents"]:
            shortest[m["id"]] = 0
        else:
            shortest[m["id"]] = 1 + min(sp(pm) for pm in m["parent_mods"])
        return shortest[m["id"]]
    for m in mods:
        sp(m)
    # total gate-table size along deepest weighted path
    weighted = {}

    def wp(m):
        if m["id"] in weighted:
            return weighted[m["id"]]
        own = 0 if m["raw_gate"] is None else len(m["raw_gate"])
        if not m["parents"]:
            weighted[m["id"]] = own
        else:
            weighted[m["id"]] = own + max(wp(pm) for pm in m["parent_mods"])
        return weighted[m["id"]]
    for m in mods:
        wp(m)
    same_as_parent = sum(1 for m in mods if m["parents"] and any(
        m["output"] == pm["output"] for pm in m["parent_mods"]))
    ordered = sorted(mods, key=lambda m: (m["depth"], m["id"]))
    seen = set()
    recurrent = 0
    for m in ordered:
        if m["output"] in seen:
            recurrent += 1
        seen.add(m["output"])
    edges = sum(len(m["parents"]) for m in mods)
    new_outputs = 0
    for m in mods:
        if not m["parents"]:
            new_outputs += 1
        elif all(m["output"] != pm["output"] for pm in m["parent_mods"]):
            new_outputs += 1
    return {
        "S1": float(n),
        "S2": float(max_depth),
        "S3": float(_entropy(deepest)),
        "S4": float(leaves + copies),
        "S5": float(len(raw_desc)),
        "S6": float(compressed),
        "S7": float(max(shortest.values())),
        "S8": float(max(weighted.values())),
        "S9": float(same_as_parent),
        "S10": float(recurrent / n if n else 0.0),
        "S11": float(edges),
        "S12": float(new_outputs),
    }


def transcript(public):
    mods, _ = _analyse(public)
    ordered = sorted(mods, key=lambda m: (m["depth"], m["id"]))
    return [bin(m["output"]).count("1") % 3 for m in ordered]


def bounded_losses(tokens):
    status = {}
    losses = []
    for t, tok in enumerate(tokens):
        ctx = tuple(tokens[max(0, t - 2):t])
        last = status.get(ctx)
        if last is None:
            p = 1.0 / K
        else:
            p = (1.0 - EPS) if tok == last else (EPS / (K - 1))
        losses.append(-math.log(p))
        status[ctx] = tok
    return losses


def ideal_losses(tokens, deterministic):
    if deterministic:
        return [0.0] * len(tokens)
    return [math.log(K)] * len(tokens)


def window_metrics(losses):
    T = len(losses)
    pref = [0.0]
    for x in losses:
        pref.append(pref[-1] + x)

    def ell(t, T_):
        if T_ <= t:
            return None
        return (pref[T_] - pref[t]) / (T_ - t)

    # novelty: fraction of (t,T) with T<T_max for which some T'>T has increase > delta
    nov_total = 0
    nov_ok = 0
    nov_max_inc = 0.0
    for t in range(0, max(0, T - 2)):
        for Te in range(t + 1, T):
            nov_total += 1
            base = ell(t, Te)
            best = max(ell(t, Tp) for Tp in range(Te + 1, T + 1))
            inc = best - base
            nov_max_inc = max(nov_max_inc, inc)
            if inc > DELTA_LOSS:
                nov_ok += 1
    nov_frac = nov_ok / nov_total if nov_total else 0.0

    # learnability: fraction of nested triples t < t' < T with ell(t',T) < ell(t,T) - delta
    lrn_total = 0
    lrn_ok = 0
    for Te in range(2, T + 1):
        for t in range(0, Te - 1):
            e0 = ell(t, Te)
            for tp in range(t + 1, Te):
                lrn_total += 1
                if ell(tp, Te) < e0 - DELTA_LOSS:
                    lrn_ok += 1
    lrn_frac = lrn_ok / lrn_total if lrn_total else 0.0
    return {
        "T": T,
        "novelty_frac": round(nov_frac, 4),
        "novelty_max_increase": round(nov_max_inc, 4),
        "novelty_pass": bool(nov_total > 0 and nov_frac >= 0.8),
        "learnability_frac": round(lrn_frac, 4),
        "learnability_pass": bool(lrn_total > 0 and lrn_frac >= 0.90),
        "g2_pass": bool(nov_total > 0 and lrn_total > 0 and nov_frac >= 0.8 and lrn_frac >= 0.90),
    }


def observe(public, with_g2=True):
    mods, by_id = _analyse(public)
    ht = _h_and_types(mods)
    slope = _slope(ht)
    parented = [m for m in mods if m["parents"]]
    if parented:
        i_inc = sum(1 for m in parented
                    if m["admissible"] and any(j in m["ess"] for j in range(len(m["parents"])))) / len(parented)
    else:
        i_inc = 0.0
    admissible_parented = [m for m in parented if m["admissible"]]
    total_abl = sum(len(m["parents"]) for m in admissible_parented)
    changed = sum(len(m["ess"]) for m in admissible_parented)
    c_ess = (changed / total_abl) if total_abl else 0.0
    composite = bool(
        slope >= 0.9
        and all(ht[H]["N_types"] >= H for H in HORIZONS)
        and i_inc >= 0.9
        and c_ess >= 1.0 - 1e-9
    )
    scalars = _scalars(public, mods, by_id)
    out = {
        "h_by_H": {str(H): ht[H]["h"] for H in HORIZONS},
        "N_types_by_H": {str(H): ht[H]["N_types"] for H in HORIZONS},
        "n_modules_by_H": {str(H): ht[H]["n_modules"] for H in HORIZONS},
        "slope": round(slope, 4),
        "h12": ht[12]["h"],
        "N_types12": ht[12]["N_types"],
        "I_inc": round(i_inc, 4),
        "C_ess": round(c_ess, 4),
        "composite": composite,
        "scalars": scalars,
        "n_modules": len(mods),
        "n_edges": sum(len(m["parents"]) for m in mods),
        "max_depth": max(m["depth"] for m in mods),
        "raw_type_count": len({(m["raw_gate"], m["output"]) for m in mods}),
    }
    if with_g2:
        toks = transcript(public)
        b_losses = bounded_losses(toks)
        out.update({
            "transcript": toks,
            "bounded_losses": [round(x, 4) for x in b_losses],
            "bounded_window": window_metrics(b_losses),
        })
    return out
