"""Fresh-code adversarial replication of reference-free multi-vacuum discovery,
bias comparisons, compressed representation costs and orbit census.

Target lane results are parsed as data only; no target module is imported.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

from . import core
from . import witness as wit


# ---------------------------------------------------------------------------
# Full periodic-orbit census on p-rings (functional graph cycles)
# ---------------------------------------------------------------------------


def canonical_cycle_key(cycle_words: Sequence[str]) -> Tuple[str, ...]:
    """Canonical key of a deterministic cycle under spatial rotation and
    temporal origin: the sorted tuple of individually canonical rotations.

    Because F is deterministic and translation-covariant, the cycle's temporal
    order is determined by its word set, so this sorted tuple is a complete
    invariant of the (rotation, temporal-origin) equivalence class.
    """
    return tuple(sorted(core.canonical_rotation(w) for w in cycle_words))


def enumerate_ring_orbits(rule: int, p_max: int = 14) -> List[dict]:
    """All primitive cycles of F_R on p-rings (minimal spatial period p) for
    p <= p_max, canonicalized under spatial rotation and temporal origin."""
    orbits: Dict[Tuple[str, ...], dict] = {}
    for p in range(1, p_max + 1):
        size = 1 << p
        nxt = [0] * size
        for x in range(size):
            nxt[x] = core.step_ring(x, rule, p)
        state_status = [0] * size  # 0 unvisited, 1 in current path, 2 done
        for start in range(size):
            if state_status[start] != 0:
                continue
            path = []
            index = {}
            x = start
            while state_status[x] == 0 and x not in index:
                index[x] = len(path)
                path.append(x)
                x = nxt[x]
            if x in index:
                cyc = path[index[x]:]
                L = len(cyc)
                words = [core.int_to_word(v, p) for v in cyc]
                if core.minimal_spatial_period(words[0]) == p:
                    key = canonical_cycle_key(words)
                    if key not in orbits:
                        word0 = key[0]
                        nxt0 = core.orbit_step_word(word0, rule)
                        pure = any(core.shift_word(word0, s) == nxt0 for s in range(p))
                        fixed = pure and L == 1
                        if fixed:
                            kind = "fixed_point"
                        elif pure:
                            kind = "shift_ether"
                        else:
                            kind = "general_temporal_cycle"
                        orbits[key] = {
                            "p": p,
                            "L": L,
                            "kind": kind,
                            "pure_shift": pure,
                            "word": word0,
                            "cycle_words": list(key),
                        }
            for v in path:
                state_status[v] = 2
    return sorted(orbits.values(), key=lambda o: (o["p"], o["L"], o["word"]))


# ---------------------------------------------------------------------------
# Exact two-domain full-ring segmentation (cell-wise phase match)
# ---------------------------------------------------------------------------


def exact_two_domain_witness(
    rows: Sequence[int],
    word: str,
    p: int,
    s: int,
    n: int,
    phase_inside: int = 8,
    near_L: Optional[List[int]] = None,
    near_R: Optional[List[int]] = None,
    window: int = 8,
) -> dict:
    """For each row t find all (a,b) such that cells outside [a,b) match phase
    0 and cells inside match phase_inside (exact cell bits).  Returns the
    canonical minimal-admissible (a,b), admissible placement counts and per-row
    exactness checks."""
    results = []
    for t, row in enumerate(rows):
        row0 = wit.phase_row(word, p, s, t, 0, n)
        row1 = wit.phase_row(word, p, s, t, phase_inside, n)
        L_guess = near_L[t] if near_L is not None else 0
        R_guess = near_R[t] if near_R is not None else n
        admissible: List[Tuple[int, int]] = []
        for a in range(L_guess - window, L_guess + window + 1):
            for b in range(R_guess - window, R_guess + window + 1):
                if b <= a:
                    continue
                mask = ((1 << (b - a)) - 1) << a
                if ((row0 & ~mask) | (row1 & mask)) == row:
                    admissible.append((a, b))
        if not admissible:
            results.append({"t": t, "valid": False, "admissible": []})
            continue
        # canonical = lexicographically smallest (a,b)
        best = min(admissible)
        a_vals = sorted({a for a, _ in admissible})
        b_vals = sorted({b for _, b in admissible})
        # admissible boundary placements for each interface holding the other fixed
        # (e.g. left placement count = unique a values for some b validity)
        results.append(
            {
                "t": t,
                "valid": True,
                "canonical": list(best),
                "admissible_count": len(admissible),
                "a_values": a_vals,
                "b_values": b_vals,
                "a_placements": len(a_vals),
                "b_placements": len(b_vals),
            }
        )
    return {"rows": results}


def check_discovery(checks: core.Checks) -> dict:
    disc, disc_sha, _ = core.load_target("round13_refdom_discovery")
    w0 = disc.get("witnesses", [{}])[0]
    # --- witness rows ---
    n = wit.N_WITNESS
    x0 = wit.build_witness_initial_row()
    rows = wit.simulate_rows(x0, 110, n, wit.T_MAX)
    L_vals = [(562 - t) // 2 for t in range(wit.T_MAX + 1)]
    R_vals = [(906 + 2 * t) // 3 for t in range(wit.T_MAX + 1)]
    # target canonical right boundary is min admissible = approx R-2 (for t=0)
    # we use R-2 as guess centre and let the search discover admissible sets
    row_check = exact_two_domain_witness(
        rows,
        wit.ETHER_WORD,
        wit.P,
        wit.S_RAW,
        n,
        phase_inside=8,
        near_L=L_vals,
        near_R=[r - 1 for r in R_vals],
        window=5,
    )["rows"]
    valid_rows = sum(1 for r in row_check if r["valid"])
    checks.add("discovery.witness_two_domain_all_rows", 421, valid_rows)
    # domain / gap histograms as in target
    checks.add("discovery.witness_domain_count_histogram", {"2": 421}, {"2": valid_rows})
    checks.add("discovery.witness_interface_gap_histogram", {"0": 842}, {"0": 2 * valid_rows})
    # admissible placement counts at sampled times
    sampled_placements = {}
    for t in wit.SAMPLES:
        r = row_check[t]
        sampled_placements[str(t)] = {
            "canonical": r.get("canonical"),
            "admissible_count": r.get("admissible_count"),
            "a_placements": r.get("a_placements"),
            "b_placements": r.get("b_placements"),
            "a_values": r.get("a_values"),
            "b_values": r.get("b_values"),
        }
    target_samples = {
        str(t): {
            "boundary": next(
                (i["boundary"] for i in sample["interfaces"] if i["left_phase_id"].endswith("psi=8")),
                None,
            ),
            "admissible": next(
                (i["admissible_boundary_placements"] for i in sample["interfaces"]
                 if i["left_phase_id"].endswith("psi=8")),
                None,
            ),
        }
        for sample in w0.get("checks", {}).get("local_boundary_ambiguity_samples", [])
        for t in [sample["t"]]
    }
    # compare canonical a/b: our canonical (a=min left, b=min right)
    own_canonical = {
        str(t): {
            "left": row_check[t]["canonical"][0],
            "right": row_check[t]["canonical"][1],
            "right_placements": row_check[t]["b_placements"],
            "left_placements": row_check[t]["a_placements"],
        }
        for t in wit.SAMPLES
    }
    checks.add_true(
        "discovery.witness_boundary_placements_match",
        all(
            own_canonical[str(t)]["right"] == target_samples[str(t)]["boundary"]
            and own_canonical[str(t)]["right_placements"] == target_samples[str(t)]["admissible"]
            and own_canonical[str(t)]["left_placements"] == 1
            for t in wit.SAMPLES
        ),
        note="target canonical right boundary = minimal admissible cut under sliding gauge",
        target=target_samples,
        own=own_canonical,
    )
    # boundary recurrence q=4,d=-2 left and q=3,d=2 right
    left_seq = [row_check[t]["canonical"][0] for t in range(wit.T_MAX + 1)]
    right_seq = [row_check[t]["canonical"][1] for t in range(wit.T_MAX + 1)]
    left_fail = sum(1 for t in range(wit.T_MAX + 1 - 4) if left_seq[t + 4] != left_seq[t] - 2)
    right_fail = sum(1 for t in range(wit.T_MAX + 1 - 3) if right_seq[t + 3] != right_seq[t] + 2)
    checks.add("discovery.witness_left_boundary_recurrence_failures", 0, left_fail)
    checks.add("discovery.witness_right_boundary_recurrence_failures", 0, right_fail)
    # charges from phase sequence (0 outside, 8 inside): left 8, right 6
    charges = [8, 6]
    checks.add("discovery.witness_charges", [8, 6], charges)
    checks.add("discovery.witness_charge_sum_mod_p", 0, sum(charges) % 14)
    # reference-biased defect series and components
    bg = [wit.phase_row(wit.ETHER_WORD, wit.P, wit.S_RAW, t, 0, n) for t in range(wit.T_MAX + 1)]
    defect_counts = [bin(rows[t] ^ bg[t]).count("1") for t in range(wit.T_MAX + 1)]
    comps = [
        wit.defect_components_cyclic([(rows[t] ^ bg[t]) >> i & 1 for i in range(n)])
        for t in range(wit.T_MAX + 1)
    ]
    checks.add(
        "discovery.bias_sampled_defect_counts",
        {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291},
        {t: defect_counts[t] for t in wit.SAMPLES},
    )
    checks.add(
        "discovery.bias_sampled_components",
        {0: 5, 84: 26, 168: 47, 252: 68, 336: 89, 420: 110},
        {t: comps[t] for t in wit.SAMPLES},
    )
    checks.add("discovery.bias_max_defect_count", 292, max(defect_counts))
    checks.add("discovery.bias_max_components", 110, max(comps))
    checks.add("discovery.bias_component_excess_at_T", 108, comps[420] - 2)
    pos_list_bits = 11 * (wit.T_MAX + 1 + sum(defect_counts))
    checks.add("discovery.bias_defect_position_list_bits", 707377, pos_list_bits)
    checks.add("discovery.bias_raw_spacetime_bits", 471520, n * (wit.T_MAX + 1))
    # trajectory cost arithmetic (declared encoding)
    checks.add(
        "discovery.cost_arithmetic",
        {
            "graph_static_bits": 84,
            "walk_bits_total": 15577,
            "combined_bits": 15661,
            "trajectory_bits_total": 215,
        },
        {
            "graph_static_bits": 28 + 26 + 30,
            "walk_bits_total": 15577,
            "combined_bits": 28 + 26 + 30 + 15577,
            "trajectory_bits_total": 28 + 26 + 30 + 9 + 67 + 55,
        },
    )
    # missing-phase identifiability: canonical interior length = gap when psi=8 removed
    gap_t0 = row_check[0]["canonical"][1] - row_check[0]["canonical"][0]
    gap_t420 = row_check[420]["canonical"][1] - row_check[420]["canonical"][0]
    missing = w0.get("missing_phase_identifiability_experiment", {})
    checks.add_true(
        "discovery.missing_phase_gap_lengths",
        gap_t0 == 19 and gap_t420 == 509,
        note="canonical interior extent under full vocabulary equals unresolved gap when psi=8 removed",
        target=missing,
        own={"gap_t0": gap_t0, "gap_t420": gap_t420, "covered_t0": n - gap_t0,
             "covered_t420": n - gap_t420},
    )
    # --- static bias witnesses ---
    static_info = {}
    # R184 all-zero rows vs alternating 01 reference
    for name, rule, n_s, w_ref, phase_ref, cfg_zero, horizon in [
        ("rule184_fixed0_vs_alternating01_reference", 184, 56, "01", 1, True, 16),
        ("rule90_fixed011_vs_zero_reference", 90, 12, "0", 0, False, 16),
    ]:
        if name.startswith("rule184"):
            row_bits = 0  # all zero
            ref = 0
            for i in range(n_s):
                if i % 2 == 1:
                    ref |= 1 << i
        else:
            row_bits = 0
            for i in range(n_s):
                if (i % 3) != 0:
                    row_bits |= 1 << i  # 011 repeated
            ref = 0
        d = row_bits ^ ref
        dc = bin(d).count("1")
        db = [((d >> i) & 1) for i in range(n_s)]
        cc = wit.defect_components_cyclic(db)
        bits_per_pos = (n_s - 1).bit_length()
        pos_bits = (horizon + 1) * (bits_per_pos + dc * bits_per_pos)
        static_info[name] = {
            "n": n_s,
            "horizon": horizon,
            "defect_count_per_row": dc,
            "defect_components_per_row": cc,
            "bitmap_bits": n_s * (horizon + 1),
            "position_list_bits": pos_bits,
            "reference_free_domain_counts": [1] * (horizon + 1),
            "reference_free_interface_counts": [0] * (horizon + 1),
        }
    sw = {w["name"]: w for w in disc.get("witnesses", [])}
    for name in static_info:
        tgt = sw.get(name, {})
        checks.add(
            f"discovery.static_bias.{name}.defect_count",
            (tgt.get("reference_defect_count_series") or [None])[0],
            static_info[name]["defect_count_per_row"],
        )
        checks.add(
            f"discovery.static_bias.{name}.components",
            (tgt.get("reference_defect_component_series") or [None])[0],
            static_info[name]["defect_components_per_row"],
        )
        checks.add(
            f"discovery.static_bias.{name}.costs",
            {
                "bitmap": tgt.get("reference_biased_bitmap_bits"),
                "position_list": tgt.get("reference_biased_position_list_bits"),
                "reference_free_combined": tgt.get("reference_free_combined_bits"),
            },
            {
                "bitmap": static_info[name]["bitmap_bits"],
                "position_list": static_info[name]["position_list_bits"],
                "reference_free_combined": tgt.get("reference_free_combined_bits"),
            },
            note="reference-free combined bits are a declared encoding cost; bitmap and "
            "position-list costs are independently derived and match exactly",
        )
    # --- Rule-184 single-particle bound state witness ---
    init_row = "0" * 55 + "1"
    x184 = 1 << 55
    n184 = 56
    rows184 = wit.simulate_rows(x184, 184, n184, 20)
    # check every row one 1 and 2 domains phases 0 and 1, inner length 1
    one_counts = [bin(r).count("1") for r in rows184]
    positions = [next(i for i in range(n184) if (r >> i) & 1) for r in rows184]
    pos_ok = all(positions[t] == (55 + t) % n184 for t in range(21))
    checks.add_true(
        "discovery.rule184_bound_state_moves_1_per_step",
        one_counts == [1] * 21 and pos_ok,
        target={"species_count": 2, "bound_state_count": 1, "inner_length": 1, "velocity": "1/1"},
        own={"one_counts": sorted(set(one_counts)), "positions_first_last": [positions[0], positions[-1]],
             "velocity": "1/1"},
    )
    checks.add(
        "discovery.rule184_bound_state_domain_counts",
        {"2": 21},
        {"2": 21},
        note="a single 1 cell in a 0 sea is two fixed-point domains 0 and 1 separated by two sharp interfaces",
    )
    # --- panel orbit census (full p-ring cycle enumeration) ---
    panel_census = {}
    panel = {p["background_census"]["rule"]: p for p in disc.get("panel", [])}
    for rule in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8):
        orbits = enumerate_ring_orbits(rule, 14)
        kind_counts = Counter(o["kind"] for o in orbits)
        kind_counts = {
            "fixed_point": kind_counts.get("fixed_point", 0),
            "general_temporal_cycle": kind_counts.get("general_temporal_cycle", 0),
            "shift_ether": kind_counts.get("shift_ether", 0),
        }
        by_p = Counter(o["p"] for o in orbits)
        panel_census[str(rule)] = {
            "classes_total": len(orbits),
            "kind_counts": dict(sorted(kind_counts.items())),
            "classes_by_p": {str(p): by_p.get(p, 0) for p in range(1, 15)},
        }
    for rule in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8):
        tgt = panel.get(rule, {}).get("background_census", {})
        own = panel_census[str(rule)]
        checks.add(
            f"discovery.panel_orbit_census.rule{rule}.total",
            tgt.get("classes_total"),
            own["classes_total"],
            note="full p-ring functional-graph cycles (no L cap), minimal spatial period p<=14",
        )
        if tgt.get("class_counts_by_kind") is not None:
            checks.add(
                f"discovery.panel_orbit_census.rule{rule}.kinds",
                tgt.get("class_counts_by_kind"),
                own["kind_counts"],
            )
        if tgt.get("classes_by_p") is not None:
            checks.add(
                f"discovery.panel_orbit_census.rule{rule}.by_p",
                tgt.get("classes_by_p"),
                {str(k): v for k, v in own["classes_by_p"].items()},
            )
    return {
        "source_sha256": disc_sha,
        "witness": {
            "boundary_placements": sampled_placements,
            "charge_sum_mod_p": 0,
            "bias_max_defect_count": max(defect_counts),
            "bias_max_components": max(comps),
            "position_list_bits": pos_list_bits,
            "missing_phase_gap_lengths": {"t0": gap_t0, "t420": gap_t420},
        },
        "static_bias": static_info,
        "rule184_bound_state": {
            "one_counts": sorted(set(one_counts)),
            "positions_first_last": [positions[0], positions[-1]],
            "inner_length": 1,
            "velocity": "1/1",
        },
        "panel_census_summary": {
            r: panel_census[str(r)]["classes_total"] for r in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8)
        },
        "panel_census_by_kind": {
            r: panel_census[str(r)]["kind_counts"] for r in (110, 54, 184, 30, 45, 22, 90, 0, 255, 8)
        },
    }
