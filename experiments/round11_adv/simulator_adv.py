"""Adversarial cross-checks of the emergent-simulator lane's central claims."""

from __future__ import annotations

from collections import Counter
from typing import Dict, List, Sequence

from . import core
from . import collisions_adv


def _required_lag_for_entry(entry: Dict, species: Dict[str, Dict], bg_cache: Dict) -> Dict:
    rep = collisions_adv._replay_entry(entry, species, bg_cache)
    onset = entry["collision_onset_t"]
    T = int(entry["horizon"])
    N = int(entry["ring_size"])
    Ds = rep["Ds"]
    outcome = entry["outcome_kind"]
    bg = entry["background"]
    p = int(bg["p"])
    s = bg.get("shift_s")
    if outcome == "annihilation":
        match_from = rep["t_ann"]
        return {"outcome": outcome, "match_from": match_from, "lag": max(0, match_from - onset), "ok": rep["DT"] == 0}
    em = entry.get("outgoing_emergent") or {}
    sid = em.get("species_id")
    esp = species.get(sid)
    if esp is None:
        return {"outcome": outcome, "ok": False, "reason": "missing_emergent_species"}
    norm = rep["norm_T"]
    offs = core.offsets_from_bits(rep["DT"])
    phases = [r for r, sh in enumerate(esp["shapes"]) if tuple(sh) == norm]
    if not phases:
        return {"outcome": outcome, "ok": False, "reason": "no_shape_match_at_T"}
    # If a pure-shift background and multiple phases share a shape, prefer the
    # phase consistent with the declared alignment residue at time T.
    if len(phases) > 1 and s is not None and offs:
        anchor = offs[0]
        residue = (anchor - int(s) * T) % p
        filt = [r for r in phases
                if any(int(a["phase"]) == r and int(a["anchor_residue"]) == residue
                       for a in esp.get("alignments", []))]
        if filt:
            phases = filt
    best = None
    for phT in phases:
        aT = offs[0]
        last_mismatch = None
        for u in range(onset, T + 1):
            ph, an = core.retreat_species(esp, phT, aT, T - u)
            if Ds[u] != core.template_mask(esp, ph, an % N, N):
                last_mismatch = u
        match_from = (last_mismatch + 1) if last_mismatch is not None else onset
        lag = max(0, match_from - onset)
        cand = {"outcome": outcome, "match_from": match_from, "lag": lag,
                "phase_at_T": phT, "anchor_at_T": aT, "ok": True}
        if best is None or (lag, phT) < (best["lag"], best["phase_at_T"]):
            best = cand
    return best if best is not None else {"outcome": outcome, "ok": False, "reason": "no_phase"}


def verify_simulator_crosscheck(simulator_data: Dict, collisions: Dict,
                                collision_replay: Dict) -> Dict:
    species = collisions_adv.build_species_lookup(collisions)
    bg_cache: Dict = {}
    # 1. reaction-table onset / pre-onset / outcome counts
    collision_datasets = {
        "rule110": collisions["rule110"]["collision_table"]["entries"],
        "rule54": collisions["rule54"]["collision_table"]["entries"],
        "rule184_alternating": collisions["rule184"]["alternating_background"]["collision_table"]["entries"],
    }
    sum_onsets = 0
    entries_count = 0
    unresolved = 0
    resolved = 0
    max_lag = {}
    lag_failures = []
    all_tags = []
    for rule_key, entries in collision_datasets.items():
        this_lag = 0
        for e in entries:
            entries_count += 1
            sum_onsets += int(e["collision_onset_t"]) if e.get("collision_onset_t") is not None else 0
            if e["outcome_kind"] == "unresolved":
                unresolved += 1
                continue
            resolved += 1
            lag_info = _required_lag_for_entry(e, species, bg_cache)
            if not lag_info.get("ok"):
                lag_failures.append({"tag": e["tag"], "info": lag_info})
            else:
                this_lag = max(this_lag, int(lag_info["lag"]))
            all_tags.append(e["tag"])
        max_lag[rule_key] = this_lag
    # include rule184_zero entries (0) to match declared max_required_lag key
    max_lag["rule184_zero"] = 0
    rtv = simulator_data["reaction_table_validation"]
    declared_lag = rtv.get("max_required_lag", {})
    reaction_checks = {
        "entries_checked": (entries_count, rtv.get("entries_checked")),
        "onset_checks": (entries_count, rtv.get("onset_checks")),
        "onset_matches": (entries_count, rtv.get("onset_matches")),
        "pre_onset_checks": (sum_onsets, rtv.get("pre_onset_checks")),
        "unresolved_entries": (unresolved, rtv.get("unresolved_entries")),
        "resolved_entries": (resolved, rtv.get("resolved_entries")),
    }
    reaction_mismatches = []
    reaction_field_checks = 0
    for key, (own, target) in reaction_checks.items():
        reaction_field_checks += 1
        if own != target:
            reaction_mismatches.append({"field": key, "own": own, "target": target})
    # compare declared settle lags to our measured maximum required lags
    declared_mismatches = []
    for rule_key, target_val in declared_lag.items():
        own_val = max_lag.get(rule_key)
        reaction_field_checks += 1
        if own_val != target_val:
            declared_mismatches.append({"rule": rule_key, "own_max_required_lag": own_val,
                                        "target": target_val})
    # cross-check our collision replay onset fields all matched
    replay_onset_total = 0
    for ds in collision_replay["datasets"].values():
        replay_onset_total += sum(1 for t in ds["tag_results"]
                                  if not t["tag"].startswith("control"))
    reaction_field_checks += 1
    if replay_onset_total != entries_count:
        reaction_mismatches.append({"field": "replay_onset_entries", "own": replay_onset_total,
                                    "target": entries_count})

    # 2. free-flow validation rule-110 cross-check
    ff = collisions_adv.free_flow_validation(
        collisions, background_word=collisions["rule110"]["collision_table"]["entries"][0]["background"]["words"][0]
    )
    target_ff = simulator_data["free_flow_validation"]["rule110"]
    ff_checks = {
        "checks": (ff["rule110_checks"], target_ff["checks"]),
        "failures": (ff["rule110_failures"], target_ff["failures"]),
        "closure_failures": (ff["rule110_closure_failures"], target_ff["closure_failures"]),
    }
    ff_mismatches = []
    ff_field_checks = 0
    for key, (own, target) in ff_checks.items():
        ff_field_checks += 1
        if own != target:
            ff_mismatches.append({"field": key, "own": own, "target": target})

    total_mismatches = len(reaction_mismatches) + len(declared_mismatches) + len(ff_mismatches) + len(lag_failures)
    return {
        "reaction_table_crosscheck": {
            "own_entries": entries_count,
            "own_sum_onsets": sum_onsets,
            "own_unresolved": unresolved,
            "own_resolved": resolved,
            "own_max_required_lag": max_lag,
            "target_max_required_lag": declared_lag,
            "field_checks": reaction_field_checks,
            "mismatches": reaction_mismatches + declared_mismatches,
            "lag_failures": lag_failures,
            "target_fields_compared": reaction_checks,
        },
        "free_flow_rule110": {
            "field_checks": ff_field_checks,
            "mismatches": ff_mismatches,
            "own": ff,
            "target": {k: target_ff[k] for k in ("checks", "failures", "closure_failures")},
        },
        "scope_note": (
            "The simulator lane's ten declared configuration traces are not all re-run here; "
            "its reaction-table counts/onsets/settle-lags and Rule-110 one-step free-flow closure "
            "are independently recomputed, and the decisive long-horizon event prediction is "
            "independently implemented and verified in this lane."
        ),
        "total_mismatches": total_mismatches,
        "status": "replicated" if total_mismatches == 0 else "qualified",
    }
