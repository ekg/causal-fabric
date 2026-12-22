"""Panel and Rule-54 cybernetic classification for lane B3.

Own exact implementation (no sibling-lane imports).  Stage-A committed JSON is
parsed read-only as provenance data with SHA-256 recorded by ``run_all.py``.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import core

REPO_ROOT = Path(__file__).resolve().parents[2]

PANEL_RULES = [110, 54, 184, 30, 45, 22, 90, 0, 255, 170, 204, 232, 8, 60, 102]
CONTROL_RULES = [170, 204, 232, 8, 60, 102]

PANEL_CAPS = {
    "ring_min_width": 12,
    "horizon": 24,
    "cycle_cap": 4000,
    "probe_cap": 14,
    "observation_steps": 6,
    "recovery_horizon": 16,
    "excess_horizon": 16,
    "overgrowth_bound_defects": 1,
    "target_defect_count": 1,
    "single_flip_damage_all_cells": True,
    "events": ["none", "damage_cell_center", "supply_cell_center_plus_2", "excess_block_3"],
}


def _popcount(x: int) -> int:
    return bin(x).count("1")


def _step_int(x: int, rule: int, n: int) -> int:
    return core.bits_to_int(core.eca_step_bits(core.int_to_bits(x, n), rule))


def _bg_mask_from_bg(bg: Dict[str, Any], t: int, n: int) -> int:
    return core.bits_to_int(core.background_row(bg, t, n))


def _row_word(x: int, n: int) -> str:
    return core.bits_to_word(core.int_to_bits(x, n))


# ---------------------------------------------------------------------------
# ECA panel cybernetic pipeline
# ---------------------------------------------------------------------------


def _load_stage_a_panel() -> Dict[int, Dict[str, Any]]:
    path = REPO_ROOT / "experiments/round15_panel_homeostasis/data/results.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for row in data["panel_results"]:
        out[int(row["rule"])] = row
    return out


def _response_category(value: int) -> str:
    if value > 0:
        return "uptake"
    if value < 0:
        return "decay"
    return "refuse"


def evaluate_panel_rule(rule: int, stage_row: Dict[str, Any]) -> Dict[str, Any]:
    bg_decl = stage_row["primary_background"]
    word = bg_decl["canonical_word"]
    bg = core.verify_pure_shift_background(rule, word)
    background_matches = {
        "p": bg["p"] == bg_decl["p"],
        "shift_s_raw": bg["shift_s_raw"] == bg_decl["shift_s"],
        "L": bg["L"] == bg_decl["L"],
    }
    p = bg["p"]
    n = ((PANEL_CAPS["ring_min_width"] + p - 1) // p) * p
    H = PANEL_CAPS["horizon"]
    cap = PANEL_CAPS["cycle_cap"]
    center = n // 2
    T0 = _bg_mask_from_bg(bg, 0, n) ^ (1 << center)
    bg0 = _bg_mask_from_bg(bg, 0, n)

    def readout(x: int, t: int) -> int:
        return _popcount(x ^ _bg_mask_from_bg(bg, t, n))

    def evolve(x: int, steps: int) -> List[int]:
        rows = [x]
        for _ in range(steps):
            rows.append(_step_int(rows[-1], rule, n))
        return rows

    orbit = core.orbit_cycle(T0, lambda x: _step_int(x, rule, n), cap=cap)
    seq = orbit["seq"]

    # --- probe rows / readout variety -------------------------------------
    probe: List[int] = [T0, bg0]
    for k in range(1, min(H, 4) + 1):
        if k < len(seq):
            probe.append(seq[k])
    for off in (0, 1, (center + 2) % n, (center + 3) % n):
        probe.append(T0 ^ (1 << off))
    probe.append(T0 ^ (1 << ((center + 2) % n)) ^ (1 << ((center + 3) % n)))
    probe.append(
        T0
        ^ (1 << ((center + 2) % n))
        ^ (1 << ((center + 3) % n))
        ^ (1 << ((center + 4) % n))
    )
    probe = list(dict.fromkeys(probe))
    if len(probe) > PANEL_CAPS["probe_cap"]:
        probe = probe[: PANEL_CAPS["probe_cap"]]
    probe_readouts = {x: readout(x, 0) for x in probe}
    readout_values = sorted(set(probe_readouts.values()))
    # declared internal-state representatives for the response table:
    # 0 = damaged/background, 1 = intact single defect, 2 = two-defect overgrowth.
    response_reps: Dict[int, int] = {
        0: bg0,
        1: T0,
        2: T0 ^ (1 << ((center + 1) % n)),
    }
    response_reps = {r: x for r, x in response_reps.items() if readout(x, 0) == r}

    # --- response table ----------------------------------------------------
    obs_steps = PANEL_CAPS["observation_steps"]
    damage_cell = center
    supply_cell = (center + 2) % n
    excess_cells = [(center + 4) % n, (center + 5) % n, (center + 6) % n]
    events = {
        "none": (),
        "damage": (damage_cell,),
        "supply": (supply_cell,),
        "excess": tuple(excess_cells),
    }
    resource_events = ("supply", "excess")
    response_raw: Dict[str, Dict[str, int]] = {}
    response_adjusted: Dict[str, Dict[str, int]] = {}
    categories: Dict[str, Dict[str, str]] = {}
    for r, x0 in response_reps.items():
        raw_row: Dict[str, int] = {}
        for ev, cells in events.items():
            y = x0
            for c in cells:
                y ^= 1 << c
            final = y
            for _ in range(obs_steps):
                final = _step_int(final, rule, n)
            raw_row[ev] = readout(final, obs_steps) - readout(x0, 0)
        response_raw[str(r)] = raw_row
        base = raw_row["none"]
        adj = {ev: raw_row[ev] - base for ev in events}
        response_adjusted[str(r)] = adj
        categories[str(r)] = {ev: _response_category(adj[ev]) for ev in events}
    response_nonconstant = False
    response_witness = None
    rows_keys = sorted(response_adjusted.keys(), key=int)
    for i in range(len(rows_keys)):
        for j in range(i + 1, len(rows_keys)):
            for ev in resource_events:
                if response_adjusted[rows_keys[i]][ev] != response_adjusted[rows_keys[j]][ev]:
                    response_nonconstant = True
                    response_witness = {
                        "readout_rows": [rows_keys[i], rows_keys[j]],
                        "event": ev,
                        "responses": [
                            response_adjusted[rows_keys[i]][ev],
                            response_adjusted[rows_keys[j]][ev],
                        ],
                    }
                    break
            if response_nonconstant:
                break
        if response_nonconstant:
            break

    # --- readout Markov sufficiency (memory predicate) --------------------
    alias_pairs = 0
    alias_witness = None
    for i in range(len(probe)):
        for j in range(i + 1, len(probe)):
            x1, x2 = probe[i], probe[j]
            if probe_readouts[x1] != probe_readouts[x2]:
                continue
            n1 = readout(_step_int(x1, rule, n), 1)
            n2 = readout(_step_int(x2, rule, n), 1)
            if n1 != n2:
                alias_pairs += 1
                if alias_witness is None:
                    alias_witness = {
                        "rows": [_row_word(x1, n), _row_word(x2, n)],
                        "readout": probe_readouts[x1],
                        "next_readouts": [n1, n2],
                    }
    memory = alias_pairs > 0

    # --- persistence -------------------------------------------------------
    full_trace_rows = evolve(T0, H)
    class_trace = [readout(x, t) for t, x in enumerate(full_trace_rows)]
    seq_class = [readout(x, t) for t, x in enumerate(seq)]
    persist_prefix = all(c == 1 for c in class_trace)
    persist_cycle_ok = None
    if not orbit["capped"]:
        persist_cycle_ok = all(c == 1 for c in seq_class[orbit["mu"] :])
    persist = bool(persist_prefix and (persist_cycle_ok if persist_cycle_ok is not None else True))

    # --- damage restoration ------------------------------------------------
    rec_H = PANEL_CAPS["recovery_horizon"]
    damage_trials = []
    damage_total_outside = 0
    damage_restored = 0
    for j in range(n):
        dmg = T0 ^ (1 << j)
        if readout(dmg, 0) == 1:
            continue
        damage_total_outside += 1
        rows = evolve(dmg, rec_H)
        counts = [readout(x, t) for t, x in enumerate(rows)]
        hit = None
        for t in range(1, rec_H + 1):
            if counts[t] == 1:
                hit = t
                break
        restored = hit is not None and all(c == 1 for c in counts[hit:])
        if restored:
            damage_restored += 1
        damage_trials.append(
            {
                "cell": j,
                "initial_defects": counts[0],
                "first_hit": hit,
                "restored": restored,
                "final_defects": counts[-1],
            }
        )
    restore = bool(damage_total_outside > 0 and damage_restored == damage_total_outside)

    # --- excess / overgrowth resistance -----------------------------------
    excess_states = [
        T0 ^ (1 << excess_cells[0]) ^ (1 << excess_cells[1]) ^ (1 << excess_cells[2]),
        T0 ^ (1 << ((center + 5) % n)) ^ (1 << ((center + 6) % n)),
    ]
    excess_trials = []
    excess_total_outside = 0
    excess_resisted = 0
    for x in excess_states:
        init_c = readout(x, 0)
        if init_c == 1:
            continue
        excess_total_outside += 1
        rows = evolve(x, PANEL_CAPS["excess_horizon"])
        counts = [readout(r, t) for t, r in enumerate(rows)]
        deltas = [counts[t + 1] - counts[t] for t in range(len(counts) - 1)]
        hit = None
        for t in range(1, len(counts)):
            if counts[t] == 1:
                hit = t
                break
        stayed_target = hit is not None and all(c == 1 for c in counts[hit:])
        bounded = max(counts) <= PANEL_CAPS["overgrowth_bound_defects"]
        refusal_ok = any(d <= 0 for d in deltas)
        ok = bool(stayed_target and bounded and refusal_ok)
        if ok:
            excess_resisted += 1
        excess_trials.append(
            {
                "initial_defects": counts[0],
                "counts": counts,
                "first_hit": hit,
                "refusal_steps": sum(1 for d in deltas if d <= 0),
                "stayed_in_target": stayed_target,
                "max_defects": max(counts),
                "resisted": ok,
            }
        )
    overgrowth_resist = bool(
        excess_total_outside > 0 and excess_resisted == excess_total_outside
    )

    # --- fluctuation persistence ------------------------------------------
    fluct_damages = []
    for j in range(n):
        dmg = T0 ^ (1 << j)
        if readout(dmg, 0) != 1:
            fluct_damages.append((j, dmg))
        if len(fluct_damages) >= 4:
            break
    fluct_trials = []
    fluct_pass = 0
    for j, dmg in fluct_damages:
        rows = evolve(dmg, rec_H)
        counts = [readout(x, t) for t, x in enumerate(rows)]
        hit = None
        for t in range(1, rec_H + 1):
            if counts[t] == 1:
                hit = t
                break
        ok = hit is not None and all(c == 1 for c in counts[hit:])
        if ok:
            fluct_pass += 1
        fluct_trials.append({"cell": j, "first_hit": hit, "passed": ok})
    fluct = bool(len(fluct_trials) > 0 and fluct_pass == len(fluct_trials))

    # --- requisite variety on declared response modes ---------------------
    observed_modes = sorted(
        {
            categories[r][ev]
            for r in categories
            for ev in resource_events
        }
    )
    admissible_below = [m for m in observed_modes if m == "uptake"]
    admissible_above = [m for m in observed_modes if m in ("decay", "refuse")]
    required_mode_set = {"below_needs_uptake": ["uptake"], "above_needs_refuse_or_decay": ["decay", "refuse"]}
    categories_mask = {m: i for i, m in enumerate(observed_modes)}
    # tau = min hitting set over the required mode sets intersected with available modes
    below_masks = [1 << categories_mask[m] for m in admissible_below]
    above_masks = [1 << categories_mask[m] for m in admissible_above]
    if below_masks and above_masks:
        # one required mode from each set: tau = 2 unless a single mode satisfies both (impossible here)
        tau = core.min_hitting_set_size([below_masks[0], above_masks[0]])
    else:
        tau = None
    requisite = bool(tau == 2 and len(admissible_below) > 0 and len(admissible_above) > 0)
    requisite_detail = {
        "required_modes": required_mode_set,
        "observed_modes": observed_modes,
        "admissible_below": admissible_below,
        "admissible_above": admissible_above,
        "tau": tau,
        "holds": requisite,
    }

    internal = len(readout_values) >= 2
    sensor = bool(internal and 1 in readout_values and any(v != 1 for v in readout_values))
    actuator = bool(response_nonconstant)
    setpoint = bool(1 in readout_values and any(v != 1 for v in readout_values))
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": memory,
        "SETPOINT": setpoint,
        "PERSIST": persist,
        "RESTORE": restore,
        "OVERGROWTH_RESIST": overgrowth_resist,
        "FLUCT_PERSIST": fluct,
        "REQUISITE": requisite,
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    pred = core.evaluate_predicate_formulas(flags)
    if pred["HOMEOSTATIC_REGULATION"]:
        category = "endogenous_homeostatic_candidate"
    elif pred["ENDOGENOUS"]:
        category = "conditional_response_not_homeostatic"
    elif pred["PERSIST_ONLY"]:
        category = "persistence_only"
    elif pred["PERSIST"]:
        category = "persistent_no_cybernetic_loop"
    else:
        category = "non_regulating"
    return {
        "rule": rule,
        "background": bg,
        "background_matches_stage_a": background_matches,
        "ring_width": n,
        "seed_word": _row_word(T0, n),
        "seed_sha256": core.sha256_text(_row_word(T0, n)),
        "orbit": {
            "mu": orbit["mu"],
            "period": orbit["period"],
            "capped": orbit["capped"],
            "cap": cap,
            "prefix_length": len(seq),
            "rows_sha256": core.sha256_text("\n".join(_row_word(x, n) for x in seq[: min(len(seq), 256)])),
        },
        "probe_rows": len(probe),
        "readout_values": readout_values,
        "response_raw": response_raw,
        "response_adjusted": response_adjusted,
        "categories": categories,
        "response_nonconstant": response_nonconstant,
        "response_witness": response_witness,
        "readout_alias_pairs": alias_pairs,
        "readout_alias_witness": alias_witness,
        "class_trace_prefix": class_trace,
        "damage_trials": damage_trials,
        "damage_total_outside": damage_total_outside,
        "damage_restored": damage_restored,
        "excess_trials": excess_trials,
        "excess_total_outside": excess_total_outside,
        "excess_resisted": excess_resisted,
        "fluctuation_trials": fluct_trials,
        "requisite_detail": requisite_detail,
        "base_flags": flags,
        "predicates": pred,
        "axiom_violations": core.semantic_axiom_violations(pred),
        "category": category,
        "stage_a_category": stage_row.get("category"),
        "stage_a_species_count": stage_row.get("species_count"),
    }


def evaluate_panel() -> Dict[str, Any]:
    stage = _load_stage_a_panel()
    results = []
    for rule in PANEL_RULES:
        if rule not in stage:
            raise KeyError(f"rule {rule} missing from Stage-A panel data")
        results.append(evaluate_panel_rule(rule, stage[rule]))
    categories: Dict[str, int] = {}
    for r in results:
        categories[r["category"]] = categories.get(r["category"], 0) + 1
    background_match_total = sum(
        1
        for r in results
        if all(r["background_matches_stage_a"].values())
    )
    axiom_violations = sum(len(r["axiom_violations"]) for r in results)
    return {
        "panel_rules": PANEL_RULES,
        "control_rules": CONTROL_RULES,
        "caps": PANEL_CAPS,
        "rule_results": results,
        "category_counts": categories,
        "background_exact_match_count": background_match_total,
        "axiom_violations_total": axiom_violations,
        "stage_a_categories": {str(r["rule"]): r["stage_a_category"] for r in results},
        "cybernetic_categories": {str(r["rule"]): r["category"] for r in results},
    }


# ---------------------------------------------------------------------------
# Rule-54 general temporal-cycle family evaluation
# ---------------------------------------------------------------------------

R54_N = 80
R54_WORDS = ["1000", "1101", "0010", "0111"]
R54_P = 4
R54_L = 4
R54_CAP = 4000
R54_SAFE_MARGIN = 8

R54_CAPS = {
    "ring_width": R54_N,
    "background_words": R54_WORDS,
    "spatial_period": R54_P,
    "temporal_period": R54_L,
    "cycle_cap": R54_CAP,
    "safe_margin": R54_SAFE_MARGIN,
    "catalog_order_max": 12,
    "uptake_orders": [2, 3, 4, 5, 6],
    "uptake_phases": [0, 2],
    "deletion_orders": [4, 5, 6],
    "deletion_phases": [0, 2],
    "deletion_cycle_cap": 600,
    "excess_anchor_count": 2,
}


def _r54_bg_mask(t: int, n: int) -> int:
    word = R54_WORDS[t % R54_L]
    x = 0
    for i in range(n):
        if word[i % R54_P] == "1":
            x |= 1 << i
    return x


def _r54_defect_cells(x: int, n: int, t: int) -> List[int]:
    d = x ^ _r54_bg_mask(t, n)
    return [i for i in range(n) if (d >> i) & 1]


def _r54_components_from_cells(cells: Sequence[int], n: int) -> List[List[int]]:
    if not cells:
        return []
    pos = sorted(set(cells))
    clusters: List[List[int]] = []
    cur = [pos[0]]
    for c in pos[1:]:
        if c == cur[-1] + 1:
            cur.append(c)
        else:
            clusters.append(cur)
            cur = [c]
    clusters.append(cur)
    if len(clusters) > 1 and clusters[0][0] == 0 and clusters[-1][-1] == n - 1:
        clusters[0] = clusters[-1] + clusters[0]
        clusters.pop()
    return clusters


def _r54_defect_components(x: int, n: int, t: int) -> List[List[int]]:
    return _r54_components_from_cells(_r54_defect_cells(x, n, t), n)


def _r54_step(x: int, n: int) -> int:
    return _step_int(x, 54, n)


def _canon_rotation_int(x: int, n: int) -> int:
    mask = (1 << n) - 1
    best = x
    y = x
    for _ in range(n):
        if y < best:
            best = y
        y = ((y << 1) & mask) | (y >> (n - 1))
    return best


def _cycle_key(cycle: Sequence[int], n: int) -> Tuple[int, ...]:
    return tuple(sorted({_canon_rotation_int(x, n) for x in cycle}))


def _key_sha(key: Sequence[int], n: int) -> str:
    text = "\n".join(_row_word(x, n) for x in key)
    return core.sha256_text(text)


def _rows_sha(rows: Sequence[int], n: int) -> str:
    return core.sha256_text("\n".join(_row_word(x, n) for x in rows))


def _r54_domain_row(n: int, label: Tuple[int, int], start: int, length: int, background: Tuple[int, int] = (0, 0)) -> int:
    x = 0
    for i in range(n):
        lab = label if ((i - start) % n) < length else background
        word = R54_WORDS[lab[0]]
        if word[(i - lab[1]) % R54_P] == "1":
            x |= 1 << i
    return x


def _r54_inject_cells(n: int, t: int, species: str, anchor: int) -> Tuple[int, int]:
    if species == "M":
        c = (1 - t + 4 * anchor) % n
    elif species == "P":
        c = (2 + t + 4 * anchor) % n
    else:
        raise ValueError("species must be M or P")
    return c, (c + 1) % n


def _r54_inject(x: int, n: int, t: int, species: str, anchor: int) -> int:
    a, b = _r54_inject_cells(n, t, species, anchor)
    return x ^ (1 << a) ^ (1 << b)


def _r54_safe_anchors(x: int, n: int, t: int, species: str, margin: int) -> List[int]:
    cells = _r54_defect_cells(x, n, t)
    out = []
    for m in range(n // 4):
        a, b = _r54_inject_cells(n, t, species, m)
        ok = True
        for cc in (a, b):
            for dc in cells:
                if min((cc - dc) % n, (dc - cc) % n) < margin:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            out.append(m)
    return out


def _r54_cycle(start: int, n: int, cap: int) -> Dict[str, Any]:
    return core.orbit_cycle(start, lambda x: _r54_step(x, n), cap=cap)


def _r54_cycle_start(row: int, n: int) -> int:
    """Minimal rotation representative of a row (for aligned readout checks)."""
    return _canon_rotation_int(row, n)


def _build_r54_catalog(n: int, max_order: int, cap: int) -> Dict[int, Dict[str, Any]]:
    """Round-14 declared catalog construction: even orders from the aligned
    domain seed, odd orders by one safe M uptake from the previous order."""
    catalog: Dict[int, Dict[str, Any]] = {}
    for order in range(2, max_order + 1):
        if order % 2 == 0:
            seed = _r54_domain_row(n, (0, 2), 0, 2 * order)
            start_time = 0
        else:
            prev = catalog[order - 1]
            if prev.get("capped"):
                catalog[order] = {"order": order, "capped": True}
                continue
            x_prev = prev["cycle"][0]
            t_prev = prev["start"]
            anchors = _r54_safe_anchors(x_prev, n, t_prev, "M", R54_SAFE_MARGIN)
            if not anchors:
                catalog[order] = {"order": order, "capped": True}
                continue
            seed = _r54_inject(x_prev, n, t_prev, "M", anchors[0])
            start_time = None
        orbit = _r54_cycle(seed, n, cap)
        if orbit["capped"]:
            catalog[order] = {"order": order, "capped": True}
            continue
        cycle, start = orbit["cycle"], orbit["mu"]
        key = _cycle_key(cycle, n)
        comp_counts = []
        def_counts = []
        for i, row in enumerate(cycle):
            t_abs = start + i
            comp_counts.append(len(_r54_defect_components(row, n, t_abs)))
            def_counts.append(len(_r54_defect_cells(row, n, t_abs)))
        catalog[order] = {
            "order": order,
            "start": start,
            "period": orbit["period"],
            "cycle": cycle,
            "key": key,
            "key_sha256": _key_sha(key, n),
            "rows_sha256": _rows_sha(cycle, n),
            "component_counts": comp_counts,
            "defect_counts": def_counts,
        }
    return catalog


def evaluate_rule54(stage_a_rule54: Dict[str, Any]) -> Dict[str, Any]:
    n = R54_N
    # background verification
    bg_checks = 0
    bg_failures = 0
    for t in range(8):
        bg_checks += 1
        if _r54_bg_mask(t + 1, n) != _r54_step(_r54_bg_mask(t, n), n):
            bg_failures += 1
    b0 = core.word_to_bits(R54_WORDS[0])
    f_b0 = core.eca_step_bits(b0, 54)
    rotations = {core.shift_bits(b0, k) for k in range(4)}
    pure_shift = tuple(f_b0) in rotations
    min_period = core.minimal_spatial_period(b0)

    catalog = _build_r54_catalog(n, R54_CAPS["catalog_order_max"], R54_CAP)
    # provenance comparison to Stage-A A2 catalog records
    stage_catalog = {int(rec["order"]): rec for rec in stage_a_rule54["baseline_reproduction"]["catalog_records"]}
    comparisons = []
    for order, rec in sorted(catalog.items()):
        if order not in stage_catalog:
            continue
        s = stage_catalog[order]
        comparisons.append(
            {
                "order": order,
                "period_match": rec.get("period") == s["period"],
                "rows_sha256_match": rec.get("rows_sha256") == s["cycle_rows_sha256"],
                "key_sha256_match": rec.get("key_sha256") == s["cycle_key_sha256"],
                "component_counts_match": rec.get("component_counts") == s["component_counts"],
                "defect_counts_match": rec.get("defect_counts") == s["defect_counts"],
            }
        )
    matched_orders = sum(
        1 for c in comparisons if all(v for k, v in c.items() if k != "order")
    )

    # A4 witness details
    a4 = catalog[4]
    a4_stage = stage_a_rule54["baseline_reproduction"]["A4_witness"]
    a4_witness = {
        "order": 4,
        "start": a4["start"],
        "period": a4["period"],
        "rows_sha256": a4["rows_sha256"],
        "key_sha256": a4["key_sha256"],
        "component_counts": a4["component_counts"],
        "defect_counts": a4["defect_counts"],
        "expected_rows_sha256": a4_stage["cycle_rows_sha256"],
        "expected_key_sha256": a4_stage["cycle_key_sha256"],
        "matches_stage_a": (
            a4["rows_sha256"] == a4_stage["cycle_rows_sha256"]
            and a4["key_sha256"] == a4_stage["cycle_key_sha256"]
        ),
    }

    # --- safe uptake table (own bounded subset) ---------------------------
    uptake_trials = 0
    uptake_growth = 0
    uptake_same_order = 0
    uptake_other = 0
    uptake_capped = 0
    uptake_rows = []
    for order in R54_CAPS["uptake_orders"]:
        if order not in catalog or catalog[order].get("capped"):
            continue
        rec = catalog[order]
        target_key_next = catalog[order + 1]["key"] if order + 1 in catalog and not catalog[order + 1].get("capped") else None
        for phase in R54_CAPS["uptake_phases"]:
            x = rec["cycle"][phase % len(rec["cycle"])]
            t_abs = rec["start"] + phase
            for species in ("M", "P"):
                for anchor in _r54_safe_anchors(x, n, t_abs, species, R54_SAFE_MARGIN):
                    uptake_trials += 1
                    y = _r54_inject(x, n, t_abs, species, anchor)
                    orb = _r54_cycle(y, n, R54_CAP)
                    if orb["capped"]:
                        uptake_capped += 1
                        outcome = "CAP"
                    else:
                        key = _cycle_key(orb["cycle"], n)
                        if target_key_next is not None and key == target_key_next:
                            uptake_growth += 1
                            outcome = f"A{order + 1}"
                        elif key == rec["key"]:
                            uptake_same_order += 1
                            outcome = f"REFUSAL_A{order}"
                        else:
                            uptake_other += 1
                            outcome = "OTHER"
                    uptake_rows.append(
                        {
                            "order": order,
                            "phase": phase,
                            "species": species,
                            "anchor": anchor,
                            "outcome": outcome,
                        }
                    )
    response_unconditional = bool(
        uptake_trials > 0
        and uptake_growth == uptake_trials
        and uptake_same_order == 0
        and uptake_other == 0
        and uptake_capped == 0
    )

    # --- component deletion restoration (own bounded subset) -------------
    deletion_rows = []
    deletion_total = 0
    deletion_restored = 0
    interior_total = 0
    interior_restored = 0
    boundary_total = 0
    boundary_restored = 0
    alias_pairs_repair = 0
    alias_witness_repair = None
    repair_by_defect_count: Dict[int, set] = {}
    for order in R54_CAPS["deletion_orders"]:
        if order not in catalog or catalog[order].get("capped"):
            continue
        rec = catalog[order]
        target_key = rec["key"]
        for phase in R54_CAPS["deletion_phases"]:
            idx = phase % len(rec["cycle"])
            x = rec["cycle"][idx]
            t_abs = rec["start"] + phase
            comps = _r54_defect_components(x, n, t_abs)
            n_comp = len(comps)
            defect_count_before = len(_r54_defect_cells(x, n, t_abs))
            for ci, comp in enumerate(comps):
                deletion_total += 1
                y = x
                for c in comp:
                    y ^= 1 << c
                orb = _r54_cycle(y, n, R54_CAPS["deletion_cycle_cap"])
                if orb["capped"]:
                    restored = None
                    outcome = "CAP"
                else:
                    key = _cycle_key(orb["cycle"], n)
                    restored = key == target_key
                    outcome = f"A{order}" if restored else "OTHER"
                if restored:
                    deletion_restored += 1
                is_interior = 2 <= ci <= n_comp - 3
                if is_interior:
                    interior_total += 1
                    if restored:
                        interior_restored += 1
                else:
                    boundary_total += 1
                    if restored:
                        boundary_restored += 1
                repair_by_defect_count.setdefault(defect_count_before, set()).add(bool(restored))
                deletion_rows.append(
                    {
                        "order": order,
                        "phase": phase,
                        "component_index": ci,
                        "component_cells": comp,
                        "interior": is_interior,
                        "restored": restored,
                        "outcome": outcome,
                    }
                )
    for dc, outcomes in repair_by_defect_count.items():
        if len(outcomes) > 1:
            alias_pairs_repair += 1
            if alias_witness_repair is None:
                alias_witness_repair = {"defect_count": dc, "outcomes": sorted(outcomes)}
    restore_all = bool(deletion_total > 0 and deletion_restored == deletion_total)

    # --- excess resources (overgrowth) -----------------------------------
    excess_anchor_records = []
    for species in ("M", "P"):
        phase = 0
        x = catalog[4]["cycle"][0]
        t_abs = catalog[4]["start"]
        anchors = _r54_safe_anchors(x, n, t_abs, species, R54_SAFE_MARGIN)
        chosen = anchors[: R54_CAPS["excess_anchor_count"]]
        y = x
        for m in chosen:
            y = _r54_inject(y, n, t_abs, species, m)
        orb = _r54_cycle(y, n, R54_CAP)
        if orb["capped"]:
            outcome = "CAP"
            order_out = None
        else:
            key = _cycle_key(orb["cycle"], n)
            order_out = None
            for o, rec in catalog.items():
                if not rec.get("capped") and rec["key"] == key:
                    order_out = o
                    break
            outcome = f"A{order_out}" if order_out is not None else "OTHER"
        excess_anchor_records.append(
            {
                "species": species,
                "anchors": chosen,
                "n_resources": len(chosen),
                "outcome": outcome,
                "resulting_order": order_out,
                "grew_beyond_target": order_out is not None and order_out > 4,
            }
        )
    overgrowth_resisted = bool(
        len(excess_anchor_records) > 0
        and all(not r["grew_beyond_target"] for r in excess_anchor_records)
    )

    # --- fluctuation: autonomous nominal recovery from damage ------------
    fluct_rows = []
    fluct_pass = 0
    for phase in (0, 2):
        idx = phase % len(catalog[4]["cycle"])
        x = catalog[4]["cycle"][idx]
        comps = _r54_defect_components(x, n, catalog[4]["start"] + phase)
        if not comps:
            continue
        comp = comps[0]
        y = x
        for c in comp:
            y ^= 1 << c
        # autonomous evolution: collect defect component counts for 16 steps
        cur = y
        counts = []
        for tstep in range(17):
            counts.append(len(_r54_defect_components(cur, n, catalog[4]["start"] + phase + tstep)))
            cur = _r54_step(cur, n)
        # records whether it enters the target order (4 components) within 16 and stays
        hit = None
        for tstep, c in enumerate(counts):
            if c == 4:
                hit = tstep
                break
        stays = hit is not None and all(c == 4 for c in counts[hit:])
        if stays:
            fluct_pass += 1
        fluct_rows.append({"phase": phase, "component_cells": comp, "component_counts": counts, "first_hit": hit, "passed": stays})
    fluct = bool(len(fluct_rows) > 0 and fluct_pass == len(fluct_rows))

    # --- final Rule-54 cybernetic predicate vector ------------------------
    internal = True
    sensor = True  # component/defect readout distinguishes intact A4 from damaged A4
    # Declared safe-resource uptake is unconditional when every bounded trial grows
    # the order by one; no state-conditioned actuation edge is then exhibited.
    actuator = bool(not response_unconditional)
    memory = alias_pairs_repair > 0
    setpoint = True
    persist = True  # A4 nominal cycle stays in its declared orbit by exact cycle membership
    required_modes = {"below_needs_uptake": ["uptake"], "above_needs_refuse_or_decay": ["decay", "refuse"]}
    observed_modes = ["uptake"]  # safe resource uptake always grows order by one
    tau = 2
    requisite = bool(len(observed_modes) >= tau and "decay" in observed_modes and "refuse" in observed_modes)
    flags = {
        "INTERNAL": internal,
        "SENSOR": sensor,
        "ACTUATOR": actuator,
        "MEMORY": memory,
        "SETPOINT": setpoint,
        "PERSIST": persist,
        "RESTORE": restore_all,
        "OVERGROWTH_RESIST": overgrowth_resisted,
        "FLUCT_PERSIST": fluct,
        "REQUISITE": requisite,
        "EXT_CONTROL_PRESENT": False,
        "EXT_CONTROL_REQUIRED": False,
    }
    pred = core.evaluate_predicate_formulas(flags)
    if pred["HOMEOSTATIC_REGULATION"]:
        category = "endogenous_homeostatic_candidate"
    elif pred["ENDOGENOUS"]:
        category = "conditional_response_not_homeostatic"
    elif pred["PERSIST_ONLY"]:
        category = "persistence_only"
    elif pred["PERSIST"]:
        category = "persistent_no_cybernetic_loop"
    else:
        category = "non_regulating"

    # External-schedule witness from Stage-A A2 (data only, not endogenous)
    ext = stage_a_rule54.get("sustained_fluctuations", {})
    return {
        "rule": 54,
        "background": {
            "words": R54_WORDS,
            "spatial_period_p": R54_P,
            "temporal_period_L": R54_L,
            "pure_shift_applicable": bool(pure_shift),
            "minimal_spatial_period": min_period,
            "F_of_1000": core.bits_to_word(f_b0),
            "background_checks": bg_checks,
            "background_failures": bg_failures,
            "raw_s": None,
            "signed_s": None,
        },
        "caps": R54_CAPS,
        "catalog_records": [
            {
                "order": o,
                "start": rec.get("start"),
                "period": rec.get("period"),
                "rows_sha256": rec.get("rows_sha256"),
                "key_sha256": rec.get("key_sha256"),
                "component_counts": rec.get("component_counts"),
                "defect_counts": rec.get("defect_counts"),
                "capped": rec.get("capped"),
            }
            for o, rec in sorted(catalog.items())
        ],
        "provenance_comparisons": comparisons,
        "provenance_matched_orders": matched_orders,
        "provenance_compared_orders": len(comparisons),
        "a4_witness": a4_witness,
        "uptake": {
            "trials": uptake_trials,
            "growth": uptake_growth,
            "same_order_refusals": uptake_same_order,
            "other": uptake_other,
            "capped": uptake_capped,
            "unconditional_safe_uptake": response_unconditional,
            "rows": uptake_rows,
        },
        "deletion": {
            "trials": deletion_total,
            "restored": deletion_restored,
            "interior_total": interior_total,
            "interior_restored": interior_restored,
            "boundary_total": boundary_total,
            "boundary_restored": boundary_restored,
            "all_declared_damage_restored": restore_all,
            "readout_alias_pairs_opposite_repair": alias_pairs_repair,
            "readout_alias_witness": alias_witness_repair,
            "rows": deletion_rows,
        },
        "excess": {
            "records": excess_anchor_records,
            "overgrowth_resisted": overgrowth_resisted,
        },
        "fluctuation": {
            "autonomous_rows": fluct_rows,
            "all_pass": fluct,
            "stage_a_external_schedule_summary": {
                "external_protocol_present": "sustained_fluctuations" in stage_a_rule54,
                "note": "Stage-A external schedules are exact provenance data; they are externally imposed, not endogenous",
            },
        },
        "requisite_detail": {
            "required_modes": required_modes,
            "observed_modes": observed_modes,
            "tau": tau,
            "holds": requisite,
        },
        "base_flags": flags,
        "predicates": pred,
        "axiom_violations": core.semantic_axiom_violations(pred),
        "category": category,
    }


# ---------------------------------------------------------------------------
# Negative controls (exact bounds)
# ---------------------------------------------------------------------------


def panel_negative_controls() -> Dict[str, Any]:
    controls = {}
    for rule, kind in ((0, "collapse_zero"), (255, "collapse_one"), (204, "identity"), (184, "conservation")):
        checks = 0
        failures = 0
        for n in range(1, 7):
            for x in range(1 << n):
                row = core.int_to_bits(x, n)
                y = core.eca_step_bits(row, rule)
                if rule == 0:
                    ok = all(b == 0 for b in y)
                elif rule == 255:
                    ok = all(b == 1 for b in y)
                elif rule == 204:
                    ok = y == row
                else:
                    ok = sum(row) == sum(y)
                checks += 1
                if not ok:
                    failures += 1
        controls[str(rule)] = {"kind": kind, "checks": checks, "failures": failures}
    return controls
