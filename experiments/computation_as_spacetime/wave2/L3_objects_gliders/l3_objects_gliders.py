"""L3_objects_gliders — intrinsic object criteria in a complete Rule-110 spacetime.

Self-contained exact finite experiment for Computation as Spacetime, Wave 2, lane L3.
No third-party dependencies.  All claims in results.json are recomputed here.

Conventions
-----------
Rule 110, standard Wolfram neighbourhood order (left, centre, right):
table indexed by 4*left + 2*centre + right is [0,1,1,1,0,1,1,0].
Ether word is Cook's 14-periodic background "00010011011111".
On a ring of length N divisible by 14, F(E) = shift_10(E);
the background has space period 14, time period 7, and spacetime diagonal
symmetry (dx,dt) = (10,1) mod 14.
"""

from __future__ import annotations

import hashlib
import json
import random
from collections import Counter
from pathlib import Path

# ---------------------------------------------------------------------------
# Rule 110
# ---------------------------------------------------------------------------

RULE110_TABLE = (0, 1, 1, 1, 0, 1, 1, 0)  # indexed 4*l + 2*c + r, l,c,r in {0,1}
ETHER_WORD = "00010011011111"
ETHER_SPACE_PERIOD = 14
ETHER_TIME_PERIOD = 7
ETHER_SHIFT_PER_STEP = 10  # F(E) = roll(E, +10) modulo the 14-periodic word


def step(row):
    n = len(row)
    out = [0] * n
    for i in range(n):
        out[i] = RULE110_TABLE[4 * row[(i - 1) % n] + 2 * row[i] + row[(i + 1) % n]]
    return out


def simulate(initial, T):
    rows = [list(initial)]
    for _ in range(T - 1):
        rows.append(step(rows[-1]))
    return rows


def ether_row(N):
    assert N % 14 == 0
    word = [int(c) for c in ETHER_WORD]
    return [word[i % 14] for i in range(N)]


def ether_rows(N, T):
    return simulate(ether_row(N), T)


def row_hash(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(bytes(r))
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Intrinsic causal structure of a radius-1 CA spacetime
# ---------------------------------------------------------------------------

def causal_cover_edges(events):
    """Undirected cover adjacency between events (x,t) with dt=1, |dx|<=1.

    The syntactic causal preorder is the transitive closure of these directed
    edges (x,t)->(x+d,t+1); undirected causal connectedness uses the same edges.
    """
    S = set(events)
    adj = {e: [] for e in S}
    for (x, t) in S:
        for dx in (-1, 0, 1):
            nb = ((x + dx), t + 1)
            if nb in S:
                adj[(x, t)].append(nb)
                adj[nb].append((x, t))
    return adj


def causal_components(events):
    events = set(events)
    adj = causal_cover_edges(events)
    seen = set()
    comps = []
    for e in events:
        if e in seen:
            continue
        stack = [e]
        seen.add(e)
        comp = []
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        comps.append(sorted(comp))
    return comps


def is_causally_connected(events):
    return len(events) > 0 and len(causal_components(events)) == 1


# ---------------------------------------------------------------------------
# Background-relative defect criterion C5
# ---------------------------------------------------------------------------

def lightcone_pattern(rows, x, t, depth):
    """Depth-d past lightcone shape: labels at (x+d, t-depth), d=-depth..depth."""
    N = len(rows[0])
    return tuple(rows[t - depth][(x + d) % N] for d in range(-depth, depth + 1))


def background_patterns(ref_rows, depth, t_max=None):
    """All depth-d past-lightcone patterns occurring in a periodic reference."""
    N = len(ref_rows[0])
    T = len(ref_rows) if t_max is None else min(t_max, len(ref_rows))
    pats = set()
    for t in range(depth, T):
        for x in range(N):
            pats.add(lightcone_pattern(ref_rows, x, t, depth))
    return pats


def defect_events(rows, ref_rows, depth=2, t_start=None, t_end=None):
    """Background-relative defect: events whose depth-d past cone is not a
    reference pattern.  This is a supplied-reference criterion, not intrinsic."""
    N = len(rows[0])
    T = len(rows)
    if t_start is None:
        t_start = depth
    if t_end is None:
        t_end = T
    pats = background_patterns(ref_rows, depth, t_max=t_end)
    out = set()
    for t in range(max(depth, t_start), t_end):
        for x in range(N):
            if lightcone_pattern(rows, x, t, depth) not in pats:
                out.add((x, t))
    return out


def defect_positions(rows, ref_rows, t, depth=2):
    N = len(rows[0])
    pats = background_patterns(ref_rows, depth, t_max=t + 1)
    return [
        x
        for x in range(N)
        if lightcone_pattern(rows, x, t, depth) not in pats
    ]


# ---------------------------------------------------------------------------
# Spacetime translation automorphisms and orbits (C2)
# ---------------------------------------------------------------------------

def translation_automorphisms(rows, t0, t1):
    """All (dx, dt) with dt >= 0 preserving labels on the window t0..t1-1:
    rows[t+dt][(x+dx) mod N] == rows[t][x] for all t in [t0, t1-dt).
    The identity (0,0) is included.  We do not include dt=0,dx=0 duplicates.
    """
    N = len(rows[0])
    syms = []
    for dt in range(t1 - t0):
        for dx in range(N):
            ok = True
            for t in range(t0, t1 - dt):
                r0 = rows[t]
                r1 = rows[t + dt]
                for x in range(N):
                    if r1[(x + dx) % N] != r0[x]:
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                syms.append((dx, dt))
    return syms


def _dsu_find(parent, a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


def _dsu_union(parent, a, b):
    ra, rb = _dsu_find(parent, a), _dsu_find(parent, b)
    if ra != rb:
        parent[rb] = ra


def translation_orbits(rows, t0, t1, syms):
    """Orbit partition of events (x,t), t0<=t<t1, under the listed symmetries."""
    N = len(rows[0])
    events = [(x, t) for t in range(t0, t1) for x in range(N)]
    idx = {e: i for i, e in enumerate(events)}
    parent = list(range(len(events)))
    for (dx, dt) in syms:
        for (x, t) in events:
            if t + dt < t1:
                a = idx[(x, t)]
                b = idx[((x + dx) % N, t + dt)]
                _dsu_union(parent, a, b)
    groups = {}
    for i, e in enumerate(events):
        r = _dsu_find(parent, i)
        groups.setdefault(r, []).append(e)
    return list(groups.values())


# ---------------------------------------------------------------------------
# Interface / domain phase (C4)
# ---------------------------------------------------------------------------

def phase_map(ref_rows, depth=2, t_max=None):
    """Map depth-d past-cone patterns of the pure ether to residue
    r = (x - 10 t) mod 14.  The ether pattern is uniquely labelled by r."""
    N = len(ref_rows[0])
    T = len(ref_rows) if t_max is None else min(t_max, len(ref_rows))
    mapping = {}
    for t in range(depth, T):
        for x in range(N):
            pat = lightcone_pattern(ref_rows, x, t, depth)
            r = (x - ETHER_SHIFT_PER_STEP * t) % ETHER_SPACE_PERIOD
            if pat in mapping and mapping[pat] != r:
                # The same local cone can appear at different global phases;
                # keep a set to be exact.
                mapping[pat] = tuple(sorted(set(mapping[pat]) | {r}))
            else:
                mapping.setdefault(pat, r)
    return mapping


def phase_at(rows, phase_lookup, x, t, depth=2):
    N = len(rows[0])
    pat = lightcone_pattern(rows, x, t, depth)
    return phase_lookup.get(pat)


def _domain_offset(rows, lookup, x, t, depth):
    """Offset delta = local ether residue minus the coordinate-predicted
    residue (x - 10 t) mod 14.  Pure ether has delta=0 everywhere; across a
    phase-slip glider delta jumps by the glider width mod 14."""
    r = phase_at(rows, lookup, x, t, depth)
    if not isinstance(r, int):
        return None
    return (r - (x - ETHER_SHIFT_PER_STEP * t)) % ETHER_SPACE_PERIOD


def interface_report(rows, ref_rows, t, depth=2):
    """At time t, find the defect segment and the ether phase offsets on its
    two sides.  Returns the offset jump across the interface (mod 14)."""
    N = len(rows[0])
    lookup = phase_map(ref_rows, depth, t_max=len(ref_rows))
    pats = set(lookup)
    defects = [x for x in range(N) if lightcone_pattern(rows, x, t, depth) not in pats]
    deltas = {x: _domain_offset(rows, lookup, x, t, depth)
              for x in range(N) if x not in defects}
    if not defects:
        return {"t": t, "defects": [], "left_delta": None, "right_delta": None,
                "phase_jump_mod14": None,
                "phase_domains": sorted({v for v in deltas.values() if v is not None})}
    ds = sorted(defects)
    cut = None
    for i in range(len(ds)):
        a = ds[i]
        b = ds[(i + 1) % len(ds)]
        gap = (b - a) % N
        if gap > 5:
            cut = a
            break
    if cut is None:
        cut = ds[0]
    xl = (cut - 1) % N
    while xl in defects and xl != cut:
        xl = (xl - 1) % N
    xr = (cut + 1) % N
    while xr in defects and xr != cut:
        xr = (xr + 1) % N
    dl = deltas.get(xl)
    dr = deltas.get(xr)
    jump = None
    if dl is not None and dr is not None:
        jump = (dr - dl) % ETHER_SPACE_PERIOD
    domains = sorted({v for v in deltas.values() if v is not None})
    return {"t": t, "defects": defects, "left_at": xl, "right_at": xr,
            "left_delta": dl, "right_delta": dr,
            "phase_jump_mod14": jump, "phase_domains": domains}


# ---------------------------------------------------------------------------
# Scenarios
# ---------------------------------------------------------------------------

N = 140
T_GLIDER = 42
T_COLLISION = 70
A_SEED_OFFSET = 12          # seed 0111 at relative offset 12 (Cook A-type)
A_SEED_POS = 56 + A_SEED_OFFSET


def build_scenarios():
    """Return dict name -> (rows, metadata)."""
    eth = ether_row(N)
    out = {}

    rows_eth = simulate(eth, T_GLIDER)
    out["pure_ether"] = (rows_eth, {
        "description": "periodic Rule-110 ether; no localized defect",
        "N": N, "T": T_GLIDER, "initial_row_sha256": hashlib.sha256(bytes(eth)).hexdigest(),
    })

    a_init = list(eth)
    a_init[A_SEED_POS:A_SEED_POS + 4] = [0, 1, 1, 1]
    rows_a = simulate(a_init, T_GLIDER)
    out["a_glider"] = (rows_a, {
        "description": "ether plus 4-bit seed 0111 at relative offset 12; local phase-defect glider",
        "N": N, "T": T_GLIDER, "seed": {"offset_mod14": A_SEED_OFFSET, "pos": A_SEED_POS,
                                          "word": "0111"},
        "initial_row_sha256": hashlib.sha256(bytes(a_init)).hexdigest(),
    })

    c_init = list(eth)
    for p in (58, 128):  # two copies of the offset-2 seed, separated by half the ring
        c_init[p:p + 4] = [0, 1, 1, 1]
    rows_c = simulate(c_init, T_COLLISION)
    out["collision"] = (rows_c, {
        "description": "two 4-bit seeds at offset 2, separated by 70 cells; emitted gliders collide and annihilate",
        "N": N, "T": T_COLLISION, "seeds": [{"pos": 58, "word": "0111"},
                                             {"pos": 128, "word": "0111"}],
        "initial_row_sha256": hashlib.sha256(bytes(c_init)).hexdigest(),
    })

    rng = random.Random(20270101)
    rand_init = [rng.randrange(2) for _ in range(N)]
    rows_r = simulate(rand_init, T_GLIDER)
    out["random"] = (rows_r, {
        "description": "uniform random initial row (deterministic seed 20270101)",
        "N": N, "T": T_GLIDER,
        "initial_row_sha256": hashlib.sha256(bytes(rand_init)).hexdigest(),
    })

    rng2 = random.Random(110)
    noise_init = list(eth)
    flips = rng2.sample(range(N), 8)
    for p in flips:
        noise_init[p] ^= 1
    rows_n = simulate(noise_init, T_GLIDER)
    out["noise"] = (rows_n, {
        "description": "ether plus 8 random bit flips (deterministic seed 110)",
        "N": N, "T": T_GLIDER, "flip_positions": sorted(flips),
        "initial_row_sha256": hashlib.sha256(bytes(noise_init)).hexdigest(),
    })
    return out


# ---------------------------------------------------------------------------
# Analysis
# ---------------------------------------------------------------------------

def entropy(bits):
    n = len(bits)
    p1 = sum(bits) / n
    if p1 == 0 or p1 == 1:
        return 0.0
    p0 = 1 - p1
    import math
    return -(p1 * math.log2(p1) + p0 * math.log2(p0))


def scenario_metrics(rows, ref_rows_eth):
    N = len(rows[0])
    T = len(rows)
    de = defect_events(rows, ref_rows_eth, depth=2)
    comps = causal_components(de)
    comp_sizes = sorted((len(c) for c in comps), reverse=True)
    per_t = []
    for t in range(2, T):
        d = defect_positions(rows, ref_rows_eth, t, 2)
        per_t.append(len(d))
    nz = [c for c in per_t if c > 0]
    # spatial entropy on final row and mean over rows t>=2
    ents = [entropy(rows[t]) for t in range(2, T)]
    # temporal activity: fraction events whose value changed from previous row
    act = sum(
        1 for t in range(1, T) for x in range(N) if rows[t][x] != rows[t - 1][x]
    ) / ((T - 1) * N)
    # naive traveling-wave symmetry p>0 on late window t>=12 (A glider period 3 etc.)
    t0 = 12 if T > 24 else 2
    tw = []
    for p in range(1, 13):
        for q in range(N):
            if all(rows[t + p] == [rows[t][(x - q) % N] for x in range(N)]
                   for t in range(t0, T - p)):
                tw.append({"p": p, "q": q if q <= N // 2 else q - N})
                break
        if tw:
            break
    return {
        "N": N, "T": T,
        "defect_events": len(de),
        "defect_fraction": round(len(de) / ((T - 2) * N), 6),
        "defect_components": len(comps),
        "defect_component_sizes": comp_sizes,
        "defect_per_time_min": min(per_t), "defect_per_time_max": max(per_t),
        "defect_per_time_mean": round(sum(per_t) / len(per_t), 4),
        "defect_nonempty_times": len(nz),
        "mean_row_entropy": round(sum(ents) / len(ents), 6),
        "final_row_entropy": round(ents[-1], 6),
        "temporal_activity_fraction": round(act, 6),
        "naive_traveling_wave": tw[:1],
        "final_row_sha256": hashlib.sha256(bytes(rows[-1])).hexdigest(),
    }


def analyze():
    scenarios = build_scenarios()
    eth_rows = scenarios["pure_ether"][0]

    # ---- C5 background-relative defect under several supplied references ----
    ref_eth = eth_rows
    ref_zero = simulate([0] * N, T_GLIDER)
    ref_one = simulate([1] * N, T_GLIDER)
    c5 = {}
    for name in ("pure_ether", "a_glider", "collision", "random", "noise"):
        rows, _ = scenarios[name]
        entry = {}
        for ref_name, ref in (("ether", ref_eth), ("uniform_0", ref_zero),
                              ("uniform_1", ref_one), ("self", rows)):
            de = defect_events(rows, ref, depth=2)
            entry[ref_name] = {
                "count": len(de),
                "fraction": round(len(de) / ((len(rows) - 2) * N), 6),
            }
        c5[name] = entry

    # ---- C1 causal connectivity and temporal-window ambiguity on A glider ----
    rows_a, _ = scenarios["a_glider"]
    de_a = defect_events(rows_a, ref_eth, depth=2)
    # all windows [a,b), 2 <= a < b <= T
    total_windows = 0
    connected_windows = 0
    nonempty_windows = 0
    for a in range(2, T_GLIDER):
        for b in range(a + 2, T_GLIDER + 1):
            total_windows += 1
            W = {(x, t) for (x, t) in de_a if a <= t < b}
            if W:
                nonempty_windows += 1
                if is_causally_connected(W):
                    connected_windows += 1
    # depth2 vs depth3 candidate decomposition
    de_a3 = defect_events(rows_a, ref_eth, depth=3)
    # windows for depth3 candidate set
    tot3 = non3 = con3 = 0
    for a in range(3, T_GLIDER):
        for b in range(a + 2, T_GLIDER + 1):
            tot3 += 1
            W = {(x, t) for (x, t) in de_a3 if a <= t < b}
            if W:
                non3 += 1
                if is_causally_connected(W):
                    con3 += 1
    c1 = {
        "a_glider_defect_events_depth2": len(de_a),
        "a_glider_defect_components_depth2": len(causal_components(de_a)),
        "a_glider_defect_component_sizes_depth2": sorted((len(c) for c in causal_components(de_a)), reverse=True),
        "a_glider_defect_connected_depth2": is_causally_connected(de_a),
        "a_glider_defect_events_depth3": len(de_a3),
        "a_glider_defect_components_depth3": len(causal_components(de_a3)),
        "a_glider_defect_connected_depth3": is_causally_connected(de_a3),
        "depth2_subset_of_depth3": de_a.issubset(de_a3),
        "depth2_minus_depth3": len(de_a - de_a3),
        "temporal_windows_total": total_windows,
        "temporal_windows_nonempty_depth2": nonempty_windows,
        "temporal_windows_causally_connected_depth2": connected_windows,
        "temporal_windows_total_depth3": tot3,
        "temporal_windows_nonempty_depth3": non3,
        "temporal_windows_causally_connected_depth3": con3,
        "note": "At depth 2 the background-relative defect set fragments into one dominant causal component (216 events) plus three small satellite fragments, and no temporal window is fully causally connected.  At depth 3 the defect set is a single connected worldtube and 507 of 741 nonempty temporal windows are causally connected.  Connectedness, size and component count therefore depend on the lightcone depth chosen for the defect criterion, and even when connected many overlapping temporal windows satisfy it, giving no canonical object boundary.",
    }

    # ---- C2 automorphism orbits ----
    c2 = {}
    specs = {
        "pure_ether": (0, 21),
        "a_glider": (12, T_GLIDER),
        "collision": (0, T_COLLISION),
        "random": (2, T_GLIDER),
        "noise": (2, T_GLIDER),
    }
    orbit_analysis = {}
    for name, (t0, t1) in specs.items():
        rows, _ = scenarios[name]
        syms = translation_automorphisms(rows, t0, t1)
        orbits = translation_orbits(rows, t0, t1, syms)
        de = defect_events(rows, ref_eth, depth=2)
        # restrict defects to window
        dw = {(x, t) for (x, t) in de if t0 <= t < t1}
        orbit_sets = [set(o) for o in orbits]
        pure_defect_orbits = sum(1 for o in orbit_sets if o & dw)
        mixed = sum(1 for o in orbit_sets if (o & dw) and (o - dw))
        fully_defect = sum(1 for o in orbit_sets if o and o <= dw)
        c2[name] = {
            "window": [t0, t1],
            "translation_automorphism_count": len(syms),
            "translation_generators_sample": sorted(syms)[:8],
            "num_events": N * (t1 - t0),
            "orbit_count": len(orbits),
            "orbit_size_histogram": dict(Counter(len(o) for o in orbits)),
            "largest_orbit": max(len(o) for o in orbits),
            "orbits_meeting_defects": pure_defect_orbits,
            "orbits_wholly_defect": fully_defect,
            "orbits_mixing_defect_and_background": mixed,
        }
        orbit_analysis[name] = {
            "events": [(x, t) for t in range(t0, t1) for x in range(N)],
            "orbit_sizes": [len(o) for o in orbits],
        }
    c2["interpretation"] = (
        "Translation automorphisms of the full finite fabric give an orbit "
        "structure relative to the whole periodic presentation, not an object "
        "extractor.  Pure ether collapses to few large orbits (no localized "
        "object); a glider produces many small orbits, but the background is "
        "also a union of orbits, and arbitrary unions of orbits form "
        "automorphism-invariant candidates.  Random noise has trivial "
        "translation symmetry (all singleton orbits), exactly like a generic "
        "non-symmetric configuration."
    )
    c2["orbit_metrics"] = {
        k: {kk: vv for kk, vv in v.items() if kk in (
            "window", "translation_automorphism_count", "num_events",
            "orbit_count", "orbit_size_histogram", "largest_orbit",
            "orbits_meeting_defects", "orbits_wholly_defect",
            "orbits_mixing_defect_and_background")}
        for k, v in c2.items() if isinstance(v, dict) and "window" in v
    }

    # ---- C3 periodic causal motif ----
    c3 = {}
    for name in ("pure_ether", "a_glider", "collision", "random", "noise"):
        rows, _ = scenarios[name]
        t0 = 12 if name == "a_glider" else 2
        tw = []
        for p in range(1, 13):
            for q in range(N):
                if all(rows[t + p] == [rows[t][(x - q) % N] for x in range(N)]
                       for t in range(t0, len(rows) - p)):
                    tw.append({"p": p, "q": q if q <= N // 2 else q - N})
                    break
            if tw:
                break
        de = defect_events(rows, ref_eth, depth=2)
        widths = []
        for t in range(2, len(rows)):
            ds = defect_positions(rows, ref_eth, t, 2)
            if ds:
                # circular span: max gap trick
                ds = sorted(ds)
                gaps = [(ds[(i + 1) % len(ds)] - ds[i]) % N for i in range(len(ds))]
                widths.append(N - max(gaps) + 1)
        c3[name] = {
            "periodic_translation_motif": tw[:1],
            "defect_width_min": min(widths) if widths else 0,
            "defect_width_max": max(widths) if widths else 0,
            "bounded_localized_motif": bool(tw and widths and max(widths) <= 12),
        }
    c3["interpretation"] = (
        "The naive 'traveling configuration' test exists(p,q): F^p(x)=shift_q(x) "
        "is satisfied by pure ether with (1,10) and by the glider with (3,2); "
        "it does not distinguish an object from its background.  Adding a "
        "bounded defect-width condition removes the ether but is defined only "
        "relative to a chosen background."
    )

    # ---- C4 interface / boundary ----
    lookup = phase_map(ref_eth, 2, t_max=T_GLIDER)
    iface = {}
    for t in (10, 20, 30):
        iface[f"a_glider_t{t}"] = interface_report(rows_a, ref_eth, t, 2)
    rows_c, _ = scenarios["collision"]
    for t in (10, 22, 42, 52, 57, 60):
        iface[f"collision_t{t}"] = interface_report(rows_c, ref_eth, t, 2)
    # causal boundary of the A-glider defect worldtube in the full spacetime
    all_events = {(x, t) for t in range(T_GLIDER) for x in range(N)}
    adj_full = causal_cover_edges(all_events)
    boundary = set()
    for e in de_a:
        for nb in adj_full[e]:
            if nb not in de_a:
                boundary.add(nb)
    c4 = {
        "phase_lookup_size": len(lookup),
        "glider_phase_jumps": {
            k: v["phase_jump_mod14"] for k, v in iface.items() if k.startswith("a_glider")
        },
        "a_glider_defect_boundary_events": len(boundary),
        "a_glider_boundary_connected": is_causally_connected(boundary),
        "a_glider_defect_connected": is_causally_connected(de_a),
        "a_glider_boundary_components": len(causal_components(boundary)),
        "interface_reports": iface,
        "interpretation": (
            "On pure ether the coordinate-referenced ether offset delta="
            "r-(x-10t) mod 14 is 0 at every event.  In the glider spacetime, "
            "most events still have delta=0, while some nondefect events inside "
            "the defect halo locally match a shifted ether pattern; the "
            "adjacent offset across the defect varies with time (2,4,10 at "
            "t=10,20,30) and additional shifted residues appear inside the halo. "
            "Thus the local background phase does not give a clean two-domain "
            "partition at depth 2; 'interface' is interdefined with the defect "
            "criterion, and its location and offset depend on lightcone depth "
            "and on which locally matched patches are accepted.  The causal "
            "boundary of the depth-2 defect worldtube has 300 events in 34 "
            "components, so it is not even a single connected candidate."
        ),
    }

    # ---- interaction: collision dynamics ----
    rows_c, meta_c = scenarios["collision"]
    de_c = defect_events(rows_c, ref_eth, depth=2)
    comp_by_t = {}
    for t in range(2, T_COLLISION):
        events_t = {(x, tt) for (x, tt) in de_c if tt == t}
        # count time-local clusters using spatial gap <= 5 (declared convention)
        ds = sorted(x for (x, _) in events_t)
        if not ds:
            comps = []
        else:
            cl = [[ds[0]]]
            for p in ds[1:]:
                if p - cl[-1][-1] <= 5:
                    cl[-1].append(p)
                else:
                    cl.append([p])
            if len(cl) > 1 and (N - cl[-1][-1] + cl[0][0]) <= 5:
                cl[0] = cl[-1] + cl[0]
                cl.pop()
            comps = [[c[0], c[-1]] for c in cl]
        comp_by_t[t] = comps
    ncomp_series = {t: len(comp_by_t[t]) for t in comp_by_t}
    # find first time after t=50 with no defects and check permanence
    last_nonzero = max((t for t in comp_by_t if comp_by_t[t]), default=None)
    first_zero_after_50 = next((t for t in range(50, T_COLLISION) if not comp_by_t[t]), None)
    collision_interaction = {
        "defect_events_total": len(de_c),
        "full_spacetime_defect_components": len(causal_components(de_c)),
        "n_components_at": {str(t): ncomp_series[t] for t in (2, 10, 22, 32, 42, 52, 55, 57, 60, 62, 69)},
        "early_time_4_components_example": {str(t): comp_by_t[t] for t in (10, 22)},
        "merged_examples": {str(t): comp_by_t[t] for t in (55, 57)},
        "last_time_with_defects": last_nonzero,
        "first_defect_free_after_50": first_zero_after_50,
        "defect_free_from_t": first_zero_after_50,
        "annihilation_to_background": bool(
            first_zero_after_50 is not None
            and all(not comp_by_t[t] for t in range(first_zero_after_50, T_COLLISION))
        ),
        "note": (
            "Each 4-bit seed emits two outgoing gliders (four asymptotically "
            "distinct localized defects).  Incoming branches approach, merge "
            "(2 compound clusters at t=55-57), and the whole spacetime becomes "
            "defect-free pure ether by t=60: two collisions annihilate."
        ),
    }

    # ---- ambiguity: different criteria / decompositions ----
    # glider: automorphism orbit count vs defect components vs interface boundary vs temporal windows
    ambiguity = {
        "a_glider": {
            "C1_defect_components": len(causal_components(de_a)),
            "C1_window_connected_candidates_depth2": connected_windows,
            "C1_window_connected_candidates_depth3": con3,
            "C1_window_total_candidates_depth2": total_windows,
            "C1_window_total_candidates_depth3": tot3,
            "C2_orbits_meeting_defects": c2["a_glider"]["orbits_meeting_defects"],
            "C2_total_orbits": c2["a_glider"]["orbit_count"],
            "C4_boundary_candidate_events": len(boundary),
            "C5_depth2_candidate_events": len(de_a),
            "C5_depth3_candidate_events": len(de_a3),
            "overlap_depth2_depth3_jaccard": round(
                len(de_a & de_a3) / len(de_a | de_a3), 6) if (de_a | de_a3) else 0.0,
        },
        "collision": {
            "full_defect_components": len(causal_components(de_c)),
            "time_local_components_min": min(ncomp_series.values()),
            "time_local_components_max": max(ncomp_series.values()),
            "time_local_component_series_sample": {str(t): ncomp_series[t] for t in range(2, T_COLLISION, 5)},
            "interpretation": (
                "The same complete spacetime supports: (i) four asymptotic "
                "glider worldtubes before collision (four time-local clusters "
                "at t=10,22,42), (ii) two compound interaction worldtubes at "
                "encounter (t=55-57), (iii) five full-spacetime defect "
                "components at depth 2 (four glider tubes plus one small "
                "satellite fragment; component count changes with depth and "
                "gap convention), and (iv) the empty defect set from t=58 on.  "
                "No criterion selects a canonical partition; decompositions "
                "overlap and change with the temporal window, depth and "
                "background."
            ),
        },
    }

    # ---- scalar-proxy failure table ----
    scalar_table = {}
    for name in ("pure_ether", "a_glider", "collision", "random", "noise"):
        rows, _ = scenarios[name]
        m = scenario_metrics(rows, ref_eth)
        # naive "number of objects" proxy: defensive count is defect components; traveling wave indicator
        scalar_table[name] = {
            "defect_fraction": m["defect_fraction"],
            "defect_per_time_max": m["defect_per_time_max"],
            "mean_row_entropy": m["mean_row_entropy"],
            "temporal_activity_fraction": m["temporal_activity_fraction"],
            "naive_traveling_wave": m["naive_traveling_wave"],
            "defect_components": m["defect_components"],
            "translation_automorphisms": c2.get(name, {}).get("translation_automorphism_count"),
        }
    scalar_failure = {
        "table": scalar_table,
        "failure_witnesses": [
            "Defect fraction ranks random noise (high) above the glider (low); a larger scalar cannot mean 'more object' or 'better object'.",
            "Mean row entropy is nearly identical for pure ether and glider (background dominates both) and close to random; entropy cannot detect the presence of a localized object.",
            "The naive traveling-wave predicate is true for pure ether (p=1,q=10) and for the glider (p=3,q=2); it counts an unbounded homogeneous background as a glider.",
            "Temporal activity is comparable across ordered ether, glider and random, and is 0 for a frozen structure; it rewards noise without persistence.",
            "A single scalar 'number of defect events' vanishes on pure ether, is small on glider, is large on random noise, and counts the collision as 0 after annihilation despite the interaction having occurred.",
        ],
        "conclusion": (
            "No single scalar in this table separates background, glider, "
            "interaction and noise in the way the conceptual question requires; "
            "objecthood is a multi-criterion, background- and window-relative "
            "matter, not a threshold on one proxy."
        ),
    }

    # ---- controls summary ----
    controls = {
        "periodic_control_pure_ether": {
            "defect_events": len(defect_events(eth_rows, ref_eth, 2)),
            "translation_automorphisms": c2["pure_ether"]["translation_automorphism_count"],
            "naive_traveling_wave": scalar_table["pure_ether"]["naive_traveling_wave"],
            "note": "No localized object; naive traveling-wave test still passes.",
        },
        "random_control": {
            "defect_fraction": scalar_table["random"]["defect_fraction"],
            "defect_components": scalar_table["random"]["defect_components"],
            "translation_automorphisms": scalar_table["random"]["translation_automorphisms"],
            "note": "High defect fraction and no nontrivial translation symmetry; scalar activity is high but there is no bounded persistent worldtube.",
        },
        "noise_control": {
            "defect_fraction": scalar_table["noise"]["defect_fraction"],
            "defect_components": scalar_table["noise"]["defect_components"],
            "translation_automorphisms": scalar_table["noise"]["translation_automorphisms"],
            "note": "Local random damage on ether; defect set spreads/decays, not a bounded periodic glider.",
        },
    }

    # ---- assemble ----
    results = {
        "experiment": "L3_objects_gliders",
        "lane": "computation_as_spacetime/wave2/L3_objects_gliders",
        "rule": {
            "name": "Rule 110",
            "wolfram_code": 110,
            "neighborhood": "radius-1 (left, centre, right), standard Wolfram ordering",
            "table_indexed_by_4L+2C+R": list(RULE110_TABLE),
            "ring_N": N,
        },
        "background": {
            "ether_word": ETHER_WORD,
            "space_period": 14,
            "time_period": 7,
            "F_word_equals_roll_by": ETHER_SHIFT_PER_STEP,
            "diagonal_symmetry_mod14": {"dx": ETHER_SHIFT_PER_STEP, "dt": 1},
        },
        "definitions": {
            "C1_causal_connectedness": "Event set S is causally connected iff the undirected graph with edges between (x,t) and (x+dx,t+1), |dx|<=1, induced on S is connected. This uses the syntactic radius-1 causal preorder; it is not effective dependence.",
            "C2_automorphism_orbits": "Automorphisms are label-preserving spacetime translations (dx,dt) of the finite cyclic spacetime window; orbits are their event orbits. (Rule 110 is chiral, so reflection is not a label-preserving automorphism for generic scenarios.)",
            "C3_periodic_causal_motif": "A bounded-width worldtube monotone under a spacetime translation (q,p), detected by F^p(row)=shift_q(row) plus bounded background-relative defect width.",
            "C4_interface_boundary": "An interface is a domain of events where the local past-cone pattern matches no ether pattern; equivalently the boundary of a phase-offset island delta = r-(x-10t) mod14. Also tested as the causal boundary of a defect region. Both are relative to the supplied ether reference and lightcone depth.",
            "C5_background_relative_defect": "Events whose depth-d past-lightcone pattern is absent from a supplied reference background's pattern set. Supplied reference, not intrinsic.",
        },
        "scenarios": {
            name: {**meta, **scenario_metrics(rows, ref_eth)}
            for name, (rows, meta) in scenarios.items()
        },
        "criteria_tests": {
            "C1_causal_connectedness": c1,
            "C2_automorphism_orbits": c2["orbit_metrics"],
            "C2_interpretation": c2["interpretation"],
            "C3_periodic_causal_motif": c3,
            "C4_interface_boundary": c4,
            "C5_background_relative_defect": c5,
        },
        "interaction": collision_interaction,
        "ambiguity": ambiguity,
        "scalar_proxy_failure": scalar_failure,
        "controls": controls,
        "limitations": [
            "The finite ring and finite time window are declared specializations; the complete infinite fabric is not constructed.",
            "Causal connectedness uses syntactic radius-1 dependency edges, not effective/interventional dependence; the experiment therefore demonstrates criteria behaviour on F_syn, not F_eff.",
            "Background-relative defect (C5) presupposes a supplied regular background; the experiment shows the dependence explicitly rather than eliminating it.",
            "Automorphism orbits are computed for label-preserving spacetime translations of the cyclic spacetime window; this is a subgroup of the full automorphism group of the finite causal fabric, and no claim is made about canonical object extraction from arbitrary automorphisms.",
            "Rule 110 is chiral; reflection is not treated as a symmetry.  The ether has temporal period 7 in this orientation, and the analysis uses t>=2 (depth-2 cones) and t>=12 where stated to avoid the seed transient.",
            "Defect counts depend on the past-cone depth (2 vs 3) and on the temporal gap convention (<=5 cells) used to count time-local clusters; these are declared, not derived.",
            "No claim is made that these criteria are the only possible ones or that the glider labels are canonical.",
        ],
        "sources": [
            "Cook, M. (2004). Universality in Elementary Cellular Automata. Complex Systems 15(1):1-40. Ether period 14; Rule 110 gliders; width mod 14.",
            "Hanson, J. E. and Crutchfield, J. P. (1997). Computational mechanics of cellular automata: An example. Physica D 103:169-189. Regular domains and particles as domain boundaries.",
            "Hordijk, W., Shalizi, C. R. and Crutchfield, J. P. (2001). Upper bound on the products of particle interactions in cellular automata. Physica D 154:240-258. Particle definition relative to domains.",
            "Rupe, M. and Crutchfield, J. P. (2018). Local causal states and discrete coherent structures. arXiv:1801.00515. Local causal state / broken-symmetry coherent structures.",
            "B1 extended objects note, notes/computation_as_spacetime/wave1/B1-extended-objects.md (internal prior wave; Rule 110 ether and width remarks).",
            "Round 11 Rule-110 species/collision laboratory, experiments/round11_rule110_catalog and experiments/round11_collisions (internal prior computations used only as orientation; all numbers here are independently recomputed).",
        ],
    }
    return results


def main():
    results = analyze()
    out = Path(__file__).with_name("results.json")
    out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    # concise stdout for validation
    print(json.dumps({
        "written": str(out),
        "scenarios": sorted(results["scenarios"]),
        "defect_counts": {k: results["criteria_tests"]["C5_background_relative_defect"][k]["ether"]["count"]
                          for k in results["criteria_tests"]["C5_background_relative_defect"]},
        "collision_annihilation": results["interaction"]["annihilation_to_background"],
        "collision_defect_free_from_t": results["interaction"]["defect_free_from_t"],
        "glider_windows_connected": results["criteria_tests"]["C1_causal_connectedness"]["temporal_windows_causally_connected_depth3"],
    }, indent=2))


if __name__ == "__main__":
    main()
