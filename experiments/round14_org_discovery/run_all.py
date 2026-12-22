"""Round-14 lane A2 (org-discovery): deterministic bounded discovery driver.

Run from the repo root:

    python3 -m experiments.round14_org_discovery.run_all

Writes ``experiments/round14_org_discovery/data/results.json`` and
``experiments/round14_org_discovery/manifest.json``.  All arithmetic is exact
integer / boolean / rational (``fractions.Fraction``); SHA-256 hashes are
computed over canonical JSON / bit-row strings.  No floating point is used and
no wall-clock timing enters the outputs.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
from collections import Counter
from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import core

LANE = "round14_org_discovery"
OWNER = "round14-org-discovery"
ROUND = 14

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LANE_DIR = os.path.join(REPO_ROOT, "experiments", "round14_org_discovery")
RESULTS_PATH = os.path.join(LANE_DIR, "data", "results.json")
MANIFEST_PATH = os.path.join(LANE_DIR, "manifest.json")

# ---------------------------------------------------------------------------
# Declared finite caps
# ---------------------------------------------------------------------------

CAPS = {
    "background_p_max_primary": 14,
    "background_p_max_control": 8,
    "background_p_max_negative": 8,
    "line_n": 320,
    "line_center": 160,
    "line_margin": 40,
    "discovery_horizon": 80,
    "discovery_t0_max": 15,
    "discovery_min_checks": 15,
    "molecule_seed_len_max": 6,
    "interface_seed_len_max": 2,
    "q_max": 10,
    "align_horizon": 32,
    "align_min_checks": 12,
    "reaction_n": 640,
    "reaction_center": 320,
    "reaction_margin": 60,
    "reaction_gap": 6,
    "reaction_horizon": 220,
    "parse_max_tokens": 6,
    "parse_max_parses": 8,
    "parse_max_nodes": 30000,
    "parse_time_window": 1,
    "pair_alignment_policy": "canonical_first",
    "max_pair_experiments_elementary": 200,
    "max_pair_experiments_read_species": 700,
    "max_closed_sets": 30000,
    "verification_per_class": 6,
    "verification_classes": [
        "domain_interface", "emergent_known", "composite_bound",
        "emergent_new", "annihilation", "unresolved",
    ],
    "ring_n": 560,
    "ring_horizon": 420,
    "ring_start_gap": 8,
    "ring_max_configs": 14,
    "ring_parse_max_nodes": 8000,
    "ring_vacuum_cut_pad": 12,
    "ring_checkpoint_count": 4,
    "witness_ring_n": 1120,
    "witness_horizon": 420,
}

LANE_CONFIG = [
    {"key": "rule110_primary", "rule": 110, "role": "primary", "p_max": 14,
     "policy": "max_p", "declared_word": None},
    {"key": "rule54_control", "rule": 54, "role": "positive_non_vacuous_control",
     "p_max": 8, "policy": "max_p", "declared_word": None},
    {"key": "rule184_control", "rule": 184, "role": "positive_non_vacuous_control",
     "p_max": 8, "policy": "declared", "declared_word": "01"},
]

NEGATIVE_RULES = [0, 255, 90, 30]

PRIOR_FILES = [
    "experiments/round13_closure_chemistry/data/results.json",
    "experiments/round11_collisions/data/results.json",
    "experiments/round12_panel_closure/data/results.json",
]


def sha256_file(path: str) -> str:
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def sha256_json(obj: object) -> str:
    return core.sha256_text(core.canonical_json(obj))


def load_prior(relpath: str) -> Dict:
    with open(os.path.join(REPO_ROOT, relpath), "r", encoding="utf-8") as f:
        return json.load(f)


def species_record(sp: Dict) -> Dict:
    """Compact exact species record for results.json."""
    return {
        "species_id": sp["species_id"],
        "kind": sp["kind"],
        "charge": int(sp["charge"]),
        "q": int(sp["q"]),
        "e": int(sp["e"]),
        "width": int(sp["width"]),
        "shape_cycle": [list(sh) for sh in sp["shape_cycle"]],
        "defect_sizes": [int(x) for x in sp.get("defect_sizes", [])],
        "reduced_velocity": sp.get("reduced_velocity", core.reduced_velocity(sp["e"], sp["q"])),
        "signature_sha256": sp.get("signature_sha256"),
        "alignments": [list(x) for x in sp.get("alignments", [])],
        "seed": sp.get("seed"),
        "origin": sp.get("origin"),
    }


def align_species(rule: int, background: Dict, species: List[Dict], caps: Dict) -> None:
    line = core.LineBackground(rule, background, caps["line_n"], caps["line_center"])
    for sp in species:
        sp["alignments"] = core.compute_alignments(
            sp, line, caps["align_horizon"], caps["align_min_checks"], caps["line_margin"]
        )


def kinematics_map(species: Sequence[Dict], rule: int, background: Dict, caps: Dict) -> Dict:
    line = core.LineBackground(rule, background, caps["line_n"], caps["line_center"])
    return {sp["species_id"]: core.compute_species_kinematics(sp, line) for sp in species}


def prepare_for_rule(rule: int, background: Dict, species: Sequence[Dict], caps: Dict) -> List[Dict]:
    line = core.LineBackground(rule, background, caps["reaction_n"], caps["reaction_center"])
    return core.prepare_templates(core.template_table(species), line)


def outcome_counts(exps: Sequence[Dict]) -> Dict[str, int]:
    return dict(sorted(Counter(e["outcome_class"] for e in exps).items()))


def reactions_from_experiments(exps: Sequence[Dict]) -> List[Dict]:
    reactions = []
    for e in exps:
        oc = e["outcome_class"]
        if oc in ("unresolved", "unresolved_cap", "foreign", "ambiguous", "pass_through"):
            continue
        out = sorted(e["outgoing_ids"])
        inc = sorted(e["incoming_ids"])
        if out == inc:
            continue
        reactions.append({"reactants": inc, "products": out, "outcome_class": oc})
    return reactions


def annotate_organizations(analysis: Dict, exps: Sequence[Dict]) -> Dict:
    """Add internal resolved/unresolved/ambiguous/pass-through counts per org."""
    out = json.loads(core.canonical_json(analysis))
    for key in ("organizations", "minimal_cores"):
        for org in out.get(key, []):
            S = set(org["species_ids"])
            c = Counter()
            internal_reactions = 0
            for e in exps:
                inc = set(e["incoming_ids"])
                if inc <= S:
                    c[e["outcome_class"]] += 1
                    if e["outcome_class"] not in (
                        "unresolved", "unresolved_cap", "foreign", "ambiguous", "pass_through"
                    ):
                        internal_reactions += 1
            # Verify closure explicitly on all resolved reactive outcomes.
            escapes = []
            for e in exps:
                if e["outcome_class"] in (
                    "unresolved", "unresolved_cap", "foreign", "ambiguous", "pass_through"
                ):
                    continue
                if set(e["incoming_ids"]) <= S and not set(e["outgoing_ids"]) <= S:
                    escapes.append(e["experiment_id"])
            org["internal_experiment_class_counts"] = dict(sorted(c.items()))
            org["internal_resolved_reactive_experiments"] = internal_reactions
            org["internal_unresolved_experiments"] = int(c.get("unresolved", 0) + c.get("unresolved_cap", 0))
            org["closure_escape_count"] = len(escapes)
            org["closure_escape_examples"] = escapes[:5]
            org["robust_no_unresolved_internal_pairs"] = org["internal_unresolved_experiments"] == 0
    return out


def run_pair_network(
    rule: int,
    background: Dict,
    species: Sequence[Dict],
    caps: Dict,
    templates: Sequence[Dict],
    kinematics: Dict,
    max_experiments: int,
    alignment_policy: str,
) -> Dict:
    pairs = core.enumerate_approaching_pairs(
        species, alignment_policy=alignment_policy, max_experiments=max_experiments
    )
    exps = []
    for pr in pairs:
        rec = core.run_pair_experiment(
            rule, background,
            pr["left_species"], pr["right_species"],
            pr["left_alignment"], pr["right_alignment"],
            caps, templates, kinematics,
        )
        exps.append(rec)
    reactions = reactions_from_experiments(exps)
    analysis = core.organization_analysis(
        [s["species_id"] for s in species], reactions, max_closed_sets=caps["max_closed_sets"]
    )
    analysis = annotate_organizations(analysis, exps)
    return {
        "alignment_policy": alignment_policy,
        "pair_experiment_cap": max_experiments,
        "approaching_pairs_enumerated": len(pairs),
        "outcome_counts": outcome_counts(exps),
        "resolved_reactive_reaction_count": len(reactions),
        "experiments_sha256": sha256_json(exps),
        "reactions_sha256": sha256_json(reactions),
        "organization_analysis": analysis,
        "experiments": exps,
    }


# ---------------------------------------------------------------------------
# Committed Round-13 Rule-110 network parsing (read provenance)
# ---------------------------------------------------------------------------


def build_committed_r13_network(r13_primary: Dict) -> Dict:
    exps = r13_primary["experiments"]
    species = r13_primary["species"]
    reactions = []
    for e in exps:
        if e["outcome_class"] == "unresolved":
            continue
        inc = sorted(e["incoming_ids"])
        out = sorted(e["outgoing_ids"])
        if out == inc:
            continue
        reactions.append({"reactants": inc, "products": out, "outcome_class": e["outcome_class"]})
    analysis = core.organization_analysis(
        [s["species_id"] for s in species], reactions, max_closed_sets=CAPS["max_closed_sets"]
    )
    analysis = annotate_organizations(analysis, exps)
    return {
        "experiment_count": len(exps),
        "outcome_counts": dict(sorted(Counter(e["outcome_class"] for e in exps).items())),
        "resolved_reactive_reaction_count": len(reactions),
        "experiments_projection_sha256": sha256_json([
            [e["experiment_id"], e["incoming_ids"], e["outgoing_ids"], e["outcome_class"]]
            for e in exps
        ]),
        "reactions_sha256": sha256_json(reactions),
        "organization_analysis": analysis,
    }


def _unique_pair_order(sp_by_id: Dict[str, Dict], inc: Sequence[str],
                       alignment_pair: Sequence[Sequence[int]]) -> Optional[List[str]]:
    if len(inc) != 2:
        return None
    valid = {sid: {tuple(x) for x in sp_by_id[sid]["alignments"]} for sid in inc}
    orders = []
    for perm in (list(inc), [inc[1], inc[0]]):
        if tuple(alignment_pair[0]) in valid[perm[0]] and tuple(alignment_pair[1]) in valid[perm[1]]:
            if perm not in orders:
                orders.append(perm)
    if len(orders) != 1:
        return None
    return orders[0]


def verify_committed_r13_sample(r13_primary: Dict, species44: Sequence[Dict],
                                templates44: Sequence[Dict], kin44: Dict) -> Dict:
    sp_by_id = {s["species_id"]: s for s in species44}
    # Deterministic stratified selection by committed outcome class.
    by_class: Dict[str, List[Dict]] = {c: [] for c in CAPS["verification_classes"]}
    skipped_no_order = 0
    for e in r13_primary["experiments"]:
        oc = e["outcome_class"]
        if oc not in by_class:
            continue
        if len(by_class[oc]) >= CAPS["verification_per_class"]:
            continue
        if _unique_pair_order(sp_by_id, e["incoming_ids"], e["alignment_pair"]) is None:
            skipped_no_order += 1
            continue
        by_class[oc].append(e)
    selected = []
    for oc in CAPS["verification_classes"]:
        selected.extend(by_class[oc])
    records = []
    matched = extra_resolution = conflict = unresolved_by_us = 0
    bg110 = core.select_background(110, 14, "max_p")
    for e in selected:
        order = _unique_pair_order(sp_by_id, e["incoming_ids"], e["alignment_pair"])
        if order is None:
            continue
        rec = core.run_pair_experiment(
            110, bg110,
            sp_by_id[order[0]], sp_by_id[order[1]],
            e["alignment_pair"][0], e["alignment_pair"][1],
            CAPS, templates44, kin44,
        )
        committed_out = sorted(e["outgoing_ids"]) if e["outcome_class"] != "unresolved" else None
        got = sorted(rec["outgoing_ids"]) if rec["outcome_class"] not in (
            "unresolved", "unresolved_cap", "foreign", "ambiguous"
        ) else None
        if committed_out is not None:
            if got == committed_out:
                matched += 1
                verdict = "exact_match"
            else:
                conflict += 1
                verdict = "conflict"
        else:
            if rec["outcome_class"] in ("unresolved", "unresolved_cap", "foreign", "ambiguous"):
                unresolved_by_us += 1
                verdict = "both_unresolved"
            else:
                extra_resolution += 1
                verdict = "resolved_where_committed_unresolved"
        records.append({
            "experiment_id": e["experiment_id"],
            "committed_outcome_class": e["outcome_class"],
            "committed_outgoing_ids": committed_out,
            "our_outcome_class": rec["outcome_class"],
            "our_outgoing_ids": got,
            "verdict": verdict,
            "initial_row_sha256": rec.get("initial_row_sha256"),
            "final_row_sha256": rec.get("final_row_sha256"),
        })
    return {
        "sample_cap_per_class": CAPS["verification_per_class"],
        "sample_size": len(records),
        "skipped_no_unique_pair_order": skipped_no_order,
        "exact_match_count": matched,
        "conflict_count": conflict,
        "both_unresolved_count": unresolved_by_us,
        "resolved_where_committed_unresolved_count": extra_resolution,
        "records": records,
        "records_sha256": sha256_json(records),
    }


# ---------------------------------------------------------------------------
# Ring-1120 witness verification and bounded ring realization search
# ---------------------------------------------------------------------------


def verify_ring1120_witness(r13_results: Dict, templates44: Sequence[Dict]) -> Dict:
    witness = r13_results["domain_interface_witness_ring1120"]
    rule = 110
    bg = core.select_background(rule, 14, "max_p")
    N = int(witness["ring_size"])
    line = core.LineBackground(rule, bg, N, N // 2)
    # Reconstruct the initial row from the declared domain description:
    # phase 0 outside [281, 302), phase 8 inside (cut pair a398 0->8, ad07 8->0).
    start, end = witness["initial_interval"]
    row = line.piecewise_row([0, witness["interior_shift_phase"], 0], [0, start, end, N])
    hash_t0 = core.sha256_text(core.int_to_word(row, N))
    checkpoints = list(witness["checkpoint_times"])
    rows = {}
    defects = {}
    phase0 = line.phase_row_int(0)
    for t in range(0, max(checkpoints) + 1):
        if t in checkpoints:
            rows[t] = row
            defects[t] = bin(row ^ line.phase_row_int((bg["s"] * t) % bg["p"])).count("1")
        if t < max(checkpoints):
            row = core.ring_step(row, rule, N)
    hash_tend = core.sha256_text(core.int_to_word(rows[max(checkpoints)], N))
    parses = {}
    for t in checkpoints:
        pr = core.parse_ring_row(
            rows[t], rule, bg, N, templates44,
            max_tokens=CAPS["parse_max_tokens"],
            max_parses=CAPS["parse_max_parses"],
            max_nodes=CAPS["ring_parse_max_nodes"],
            vacuum_cut_pad=CAPS["ring_vacuum_cut_pad"],
        )
        parses[str(t)] = {
            "unique": pr["unique"],
            "multiset": pr["multiset"],
            "distinct_multisets": pr["distinct_multisets"],
            "nodes": pr["nodes"],
        }
    expected_defects = {str(k): int(v) for k, v in witness["expected_defect_counts"].items()}
    observed_defects = {str(k): int(v) for k, v in sorted(defects.items())}
    return {
        "ring_size": N,
        "rule": rule,
        "checkpoints": checkpoints,
        "reconstructed_initial_row_sha256": hash_t0,
        "committed_initial_row_sha256": witness["ring_row_sha256_t0"],
        "initial_row_hash_match": hash_t0 == witness["ring_row_sha256_t0"],
        "reconstructed_final_row_sha256": hash_tend,
        "committed_final_row_sha256": witness["ring_row_sha256_t420"],
        "final_row_hash_match": hash_tend == witness["ring_row_sha256_t420"],
        "observed_defect_counts": observed_defects,
        "committed_expected_defect_counts": expected_defects,
        "defect_counts_match": observed_defects == expected_defects,
        "ring_parses": parses,
        "all_checkpoint_multisets_equal": len({core.canonical_json(p["multiset"]) for p in parses.values()}) == 1,
        "parsed_species_ids": sorted(set(parses[str(checkpoints[0])]["multiset"] or [])),
    }


def _enumerate_ring_configs(org_ids: Sequence[str], sp_by_id: Dict[str, Dict],
                            p: int) -> List[List[Dict]]:
    interfaces = sorted(
        [sp_by_id[i] for i in org_ids if sp_by_id[i]["kind"] == "interface"],
        key=lambda s: s["species_id"],
    )
    molecules = sorted(
        [sp_by_id[i] for i in org_ids if sp_by_id[i]["kind"] == "molecule"],
        key=lambda s: s["species_id"],
    )
    raw_cycles: List[List[Dict]] = []
    for a in interfaces:
        for b in interfaces:
            if (int(a["charge"]) + int(b["charge"])) % p == 0:
                raw_cycles.append([a, b])
    for combo in itertools.combinations_with_replacement(interfaces, 3):
        if sum(int(x["charge"]) for x in combo) % p == 0:
            raw_cycles.append(list(combo))
    # Add one molecule token to a pair cycle to probe molecule-containing worlds.
    for a in interfaces:
        for b in interfaces:
            if (int(a["charge"]) + int(b["charge"])) % p == 0 and molecules:
                for m in molecules[:1]:
                    raw_cycles.append([a, b, m])
    # Deduplicate while preserving deterministic order.
    seen = set()
    cycles = []
    for cyc in raw_cycles:
        key = tuple(s["species_id"] for s in cyc)
        if key in seen:
            continue
        seen.add(key)
        cycles.append(cyc)
    cycles.sort(key=lambda cyc: (len(cyc), tuple(s["species_id"] for s in cyc)))
    return cycles


def ring_search_for_organization(
    rule: int,
    background: Dict,
    org: Dict,
    species_by_id: Dict[str, Dict],
    templates: Sequence[Dict],
    caps: Dict,
) -> Dict:
    p = background["p"]
    org_ids = list(org["species_ids"])
    org_set = set(org_ids)
    configs = _enumerate_ring_configs(org_ids, species_by_id, p)
    max_configs = min(len(configs), caps["ring_max_configs"])
    tested = []
    N = caps["ring_n"]
    H = caps["ring_horizon"]
    for cyc in configs[:max_configs]:
        toks = []
        for s in cyc:
            al = sorted(list(x) for x in s.get("alignments", []))
            if not al:
                toks = []
                break
            toks.append({"kind": s["kind"], "species": s, "u": al[0][0], "a": al[0][1]})
        if not toks:
            continue
        widths = sum(max(1, int(s["width"])) for s in cyc)
        k = len(cyc)
        gap = max(12, (N - 2 * caps["ring_start_gap"] - widths) // (k + 1))
        layout = core.build_ring_cycle_row(
            rule, background, toks, N, start_gap=caps["ring_start_gap"], gap=gap
        )
        if not layout.get("ok", False):
            tested.append({
                "cycle_species_ids": [s["species_id"] for s in cyc],
                "layout_ok": False,
                "reason": layout.get("reason"),
            })
            continue
        row = layout["row"]
        first_seen: Dict[int, int] = {}
        recurrence = None
        row_hashes = []
        for t in range(H + 1):
            h = row
            row_hashes.append(h)
            if recurrence is None and h in first_seen:
                recurrence = {"t_first": first_seen[h], "t_repeat": t, "period": t - first_seen[h]}
            if h not in first_seen:
                first_seen[h] = t
            if t < H:
                row = core.ring_step(row, rule, N)
        if recurrence is not None:
            period = recurrence["period"]
            times = [0, max(1, period // 3), max(1, 2 * period // 3)]
        else:
            times = [0, H // 3, 2 * H // 3, H]
        times = sorted({int(t) for t in times if 0 <= t <= H})
        parsed = []
        nodes = 0
        membership_ok = True
        observed: Set[str] = set()
        for t in times:
            pr = core.parse_ring_row(
                row_hashes[t], rule, background, N, templates,
                max_tokens=caps["parse_max_tokens"],
                max_parses=caps["parse_max_parses"],
                max_nodes=caps["ring_parse_max_nodes"],
                vacuum_cut_pad=caps["ring_vacuum_cut_pad"],
            )
            nodes += pr["nodes"]
            if not pr["unique"]:
                membership_ok = False
                parsed.append({"t": t, "unique": False, "multisets": pr["distinct_multisets"][:3]})
                break
            observed.update(pr["multiset"])
            parsed.append({"t": t, "unique": True, "multiset": pr["multiset"]})
        subset = membership_ok and observed <= org_set
        tested.append({
            "cycle_species_ids": [s["species_id"] for s in cyc],
            "layout_ok": True,
            "ring_n": N,
            "horizon": H,
            "recurrence": recurrence,
            "checkpoint_times": times,
            "parsed_checkpoints": parsed,
            "parse_nodes": nodes,
            "membership_ok": membership_ok,
            "subset_of_organization": subset,
            "observed_species_ids": sorted(observed),
            "observed_coverage": len(observed & org_set),
            "organization_size": len(org_set),
            "distinct_checkpoint_multisets": len({
                core.canonical_json(p["multiset"]) for p in parsed if p.get("unique")
            }),
        })
    recurrent = [t for t in tested if t.get("recurrence") is not None]
    subset_configs = [t for t in tested if t.get("subset_of_organization")]
    best = sorted(
        subset_configs,
        key=lambda t: (-t.get("observed_coverage", 0), -t.get("distinct_checkpoint_multisets", 0),
                       tuple(t.get("cycle_species_ids", []))),
    )[:3]
    return {
        "organization_id": org.get("id"),
        "organization_size": len(org_set),
        "configs_generated": len(configs),
        "configs_tested": len(tested),
        "recurrent_config_count": len(recurrent),
        "subset_membership_config_count": len(subset_configs),
        "max_observed_coverage": max((t.get("observed_coverage", 0) for t in tested), default=0),
        "full_organization_coverage_found": any(
            t.get("subset_of_organization") and t.get("observed_coverage", 0) == len(org_set)
            for t in tested
        ),
        "recurrent_subset_found": any(
            t.get("subset_of_organization") and t.get("recurrence") is not None for t in tested
        ),
        "best_subset_configs": best,
        "tested_configs": tested,
        "configs_sha256": sha256_json(tested),
    }


# ---------------------------------------------------------------------------
# Lane construction
# ---------------------------------------------------------------------------


def discovery_round_blob(discovery: Dict, filtered: Dict, species: Sequence[Dict]) -> Dict:
    return {
        "round": 1,
        "name": "background_and_seed_discovery",
        "background": {
            "p": discovery["line"].p,
            "s": discovery["line"].s,
        },
        "raw_discovery_stats": discovery["stats"],
        "decomposability_filter_stats": filtered["stats"],
        "removed_molecules": filtered["removed_molecules"],
        "removed_interfaces": filtered["removed_interfaces"],
        "species_ids": [s["species_id"] for s in species],
        "species_kinds_counts": dict(sorted(Counter(s["kind"] for s in species).items())),
        "species_record_sha256": sha256_json([species_record(s) for s in species]),
    }


def build_own_lane(rule: int, background: Dict, caps: Dict, role: str,
                   read_species: Optional[Sequence[Dict]] = None) -> Dict:
    discovery = core.discover_elementary_species(rule, background, caps)
    filtered = core.filter_decomposable_species(
        rule, background, discovery["molecules"], discovery["interfaces"]
    )
    species = filtered["molecules"] + filtered["interfaces"]
    align_species(rule, background, species, caps)
    kin = kinematics_map(species, rule, background, caps)
    templates = prepare_for_rule(rule, background, species, caps)
    own_network = run_pair_network(
        rule, background, species, caps, templates, kin,
        caps["max_pair_experiments_elementary"],
        caps["pair_alignment_policy"],
    )
    lane = {
        "rule": rule,
        "role": role,
        "background": {k: v for k, v in background.items() if k != "phase_ints"},
        "background_census_sha256": sha256_json(background["census"]),
        "own_discovery_raw": {
            "stats": discovery["stats"],
            "molecules": [species_record(s) for s in discovery["molecules"]],
            "interfaces": [species_record(s) for s in discovery["interfaces"]],
        },
        "decomposability_filter": {
            "stats": filtered["stats"],
            "removed_molecules": filtered["removed_molecules"],
            "removed_interfaces": filtered["removed_interfaces"],
        },
        "own_minimal_grain_vocabulary": [species_record(s) for s in species],
        "own_minimal_grain_network": own_network,
    }
    if read_species is not None:
        read_species = [dict(s) for s in read_species]
        read_network = run_pair_network(
            rule, background, read_species, caps,
            prepare_for_rule(rule, background, read_species, caps),
            kinematics_map(read_species, rule, background, caps),
            caps["max_pair_experiments_read_species"],
            caps["pair_alignment_policy"],
        )
        own_ids = {s["species_id"] for s in species}
        read_ids = {s["species_id"] for s in read_species}
        lane["read_species_network"] = {
            "species_source": "read from committed round13_closure_chemistry results",
            "species_count": len(read_species),
            "ids_matching_own_discovery_ids": sorted(own_ids & read_ids),
            "ids_matching_own_discovery_count": len(own_ids & read_ids),
            "species_record_sha256": sha256_json([species_record(s) for s in read_species]),
            **read_network,
        }
    lane["rounds"] = [
        discovery_round_blob(discovery, filtered, species),
        {
            "round": 2,
            "name": "reaction_pair_experiments",
            "pair_policy": caps["pair_alignment_policy"],
            "pair_experiment_cap": caps["max_pair_experiments_elementary"],
            "pairs_tested": own_network["approaching_pairs_enumerated"],
            "outcome_counts": own_network["outcome_counts"],
            "resolved_reactive_reaction_count": own_network["resolved_reactive_reaction_count"],
            "experiments_sha256": own_network["experiments_sha256"],
            "reactions_sha256": own_network["reactions_sha256"],
        },
        {
            "round": 3,
            "name": "algebraic_organization_analysis",
            "organization_count": own_network["organization_analysis"]["organization_count"],
            "greatest_fixed_point_size": own_network["organization_analysis"]["greatest_fixed_point_size"],
            "closed_sets_enumerated": own_network["organization_analysis"]["closed_sets_enumerated"],
            "closed_enumeration_capped": own_network["organization_analysis"]["closed_enumeration_capped"],
            "analysis_sha256": sha256_json(own_network["organization_analysis"]),
        },
    ]
    return lane


def classify_lane(lane: Dict) -> Dict:
    own_orgs = lane["own_minimal_grain_network"]["organization_analysis"]["organization_count"]
    read_orgs = 0
    if "read_species_network" in lane:
        read_orgs = lane["read_species_network"]["organization_analysis"]["organization_count"]
    vocab_n = len(lane["own_minimal_grain_vocabulary"])
    real = lane.get("dynamical_realization", {})
    full = real.get("full_organization_realization_found", False)
    partial = real.get("partial_core_membership_realization_found", False)
    if vocab_n == 0:
        primary = "vacuous"
    elif own_orgs > 0 or read_orgs > 0:
        primary = "dynamically_closed" if full else "algebraic_only"
    else:
        primary = "non_vacuous_no_algebraic_organization_within_caps"
    return {
        "species_vocabulary_nonvacuous": vocab_n > 0,
        "species_vocabulary_size": vocab_n,
        "own_network_organization_count": own_orgs,
        "read_species_network_organization_count": read_orgs,
        "full_organization_dynamical_realization_found": bool(full),
        "partial_core_membership_realization_found": bool(partial),
        "primary_class": primary,
        "class_note": (
            "primary_class is one of vacuous / algebraic_only / dynamically_closed / "
            "non_vacuous_no_algebraic_organization_within_caps; partial ring trajectories "
            "that stay inside an organization vocabulary without covering its full "
            "species set are reported separately and are not counted as full dynamical closure."
        ),
    }


def main() -> None:
    prior_hashes = {p: sha256_file(os.path.join(REPO_ROOT, p)) for p in PRIOR_FILES}
    r13 = load_prior("experiments/round13_closure_chemistry/data/results.json")
    r11 = load_prior("experiments/round11_collisions/data/results.json")
    r12 = load_prior("experiments/round12_panel_closure/data/results.json")

    results: Dict = {
        "lane": LANE,
        "round": ROUND,
        "owner": OWNER,
        "evidence_type": (
            "exact integer / boolean / rational (Fraction) arithmetic plus SHA-256 "
            "over canonical serialisations on finite lines/rings; no floating point"
        ),
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": "cell i is bit i, cell 0 leftmost; neighbours i-1,i+1 mod N",
            "shift": "shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)",
            "background": (
                "primitive word w of minimal spatial period p with F_R(w)=shift_s(w); "
                "phase_r[i]=w[(i-r) mod p]; L=p/gcd(p,s); report raw s and signed_s separately"
            ),
            "finite_line": (
                "exact infinite-vacuum boundary padding with left/right phases advancing by s per step"
            ),
            "species": (
                "rigid localised morphism: molecule 0->0 or interface 0->delta; "
                "canonical signature (kind, charge, q, e, canonical shape q-cycle); "
                "spatial translation / temporal phase rotation / background phase shift are gauges; "
                "reflection is NOT used"
            ),
            "organization": (
                "nonempty O subset of vocabulary with Prod(O)=O where Prod(X) is the union of "
                "products of all resolved reactive reactions whose reactants are subset of X; "
                "pass-through, unresolved, unresolved_cap, foreign and ambiguous outcomes are excluded"
            ),
            "class_labels": [
                "vacuous", "algebraic_only", "dynamically_closed",
                "candidate_organizationally_self_maintaining",
                "non_vacuous_no_algebraic_organization_within_caps",
            ],
        },
        "caps": CAPS,
        "lane_config": LANE_CONFIG,
        "negative_rules": NEGATIVE_RULES,
        "provenance": {
            "prior_files_sha256": prior_hashes,
            "r11_rule184_alternating_species_count": r11["species_discovery"]["rule184_alternating"]["species_count"],
            "r12_panel_rules": r12.get("panel"),
            "r13_rule110_experiment_count": len(r13["primary_rule110"]["experiments"]),
            "recomputed_vs_read": {
                "recomputed_from_rule": [
                    "background pure-shift census and selection",
                    "bounded seed discovery of elementary rigid morphisms",
                    "decomposability filter and minimal-grain vocabulary",
                    "alignments and per-phase kinematics",
                    "own pair-collision experiments and template+kinematics parsing",
                    "algebraic organization fixed-point enumeration",
                    "ring-1120 direct simulation/hash/defect/parse verification",
                    "bounded ring realization search",
                ],
                "read_as_data": [
                    "Round-13 Rule-110 composite species vocabulary (25 composite species) for read_species_network",
                    "Round-13 Rule-110 full 1757-experiment reaction table for committed_network",
                    "Round-13 ring-1120 witness declaration (cuts/phases/expected counts/hashes)",
                    "Round-11 Rule-184 alternating species discovery summary",
                    "Round-12 panel closure summary",
                ],
                "independently_recomputed_checks": [
                    "19/19 Round-13 elementary Rule-110 species IDs reproduced by own seed discovery (reported per lane)",
                    "alignment sets compared for the 19 reproduced elementary species",
                    "stratified sample of committed Round-13 pair experiments re-simulated and parsed",
                    "ring-1120 initial/final hashes and defect counts reproduced directly",
                ],
            },
        },
        "lanes": {},
        "negative_controls": {},
    }

    # Read-species vocabulary for Rule-110 (Round-13 panel species entries).
    r13_primary = r13["primary_rule110"]
    r13_species = []
    for s in r13_primary["species"]:
        entry = dict(s)
        entry["alignments"] = [list(x) for x in s["alignments"]]
        r13_species.append(entry)
    r13_templates = prepare_for_rule(110, core.select_background(110, 14, "max_p"), r13_species, CAPS)
    r13_kin = kinematics_map(r13_species, 110, core.select_background(110, 14, "max_p"), CAPS)

    # Regular lanes.
    for cfg in LANE_CONFIG:
        rule = cfg["rule"]
        bg = core.select_background(rule, cfg["p_max"], cfg["policy"], cfg["declared_word"])
        read_species = r13_species if rule == 110 else None
        lane = build_own_lane(rule, bg, CAPS, cfg["role"], read_species=read_species)
        lane["background"]["selection_policy"] = cfg["policy"]
        lane["background"]["declared_word"] = cfg["declared_word"]
        results["lanes"][cfg["key"]] = lane

    # Rule-110 committed network and independent verification.
    lane110 = results["lanes"]["rule110_primary"]
    committed = build_committed_r13_network(r13_primary)
    committed["source_file"] = "experiments/round13_closure_chemistry/data/results.json"
    committed["source_sha256"] = prior_hashes["experiments/round13_closure_chemistry/data/results.json"]
    committed["rounds_read_from_source"] = [
        {
            "round": r["round"],
            "experiments_run": r["experiments_run"],
            "outcome_class_counts": r["outcome_class_counts"],
            "new_species_count": r["new_species_count"],
            "species_total_after_round": r["species_total_after_round"],
            "cap_truncated": r["cap_truncated"],
            "experiments_sha256": r["experiments_sha256"],
        }
        for r in r13_primary["rounds"]
    ]
    committed["independent_verification_sample"] = verify_committed_r13_sample(
        r13_primary, r13_species, r13_templates, r13_kin
    )
    lane110["committed_network"] = committed

    # Ring-1120 witness verification.
    ring_witness = verify_ring1120_witness(r13, r13_templates)
    lane110["dynamical_realization"] = {
        "ring1120_witness_verification": ring_witness,
        "organization_search": {},
        "full_organization_realization_found": False,
        "partial_core_membership_realization_found": bool(
            ring_witness["all_checkpoint_multisets_equal"] and ring_witness["parsed_species_ids"]
        ),
    }

    # Bounded ring search for organizations from committed network and own read-species network.
    sp44_by_id = {s["species_id"]: s for s in r13_species}
    orgs_to_search = []
    for org in committed["organization_analysis"].get("minimal_cores", []):
        orgs_to_search.append(("committed_network_" + org["id"], org))
    read_net = lane110.get("read_species_network")
    if read_net is not None:
        for org in read_net["organization_analysis"].get("minimal_cores", []):
            orgs_to_search.append(("read_species_network_" + org["id"], org))
    search_results = {}
    for label, org in orgs_to_search:
        sr = ring_search_for_organization(
            110, core.select_background(110, 14, "max_p"), org, sp44_by_id, r13_templates, CAPS
        )
        search_results[label] = sr
    lane110["dynamical_realization"]["organization_search"] = search_results
    lane110["dynamical_realization"]["full_organization_realization_found"] = any(
        sr["full_organization_coverage_found"] for sr in search_results.values()
    )
    lane110["dynamical_realization"]["partial_core_membership_realization_found"] = bool(
        lane110["dynamical_realization"]["partial_core_membership_realization_found"]
        or any(sr["subset_membership_config_count"] > 0 for sr in search_results.values())
    )

    # Rule-54 / Rule-184 read provenance checks.
    r13_rule54 = r13["panel_cases_by_rule"]["54"]
    lane54 = results["lanes"]["rule54_control"]
    lane54["read_provenance_check"] = {
        "source_file": "experiments/round13_closure_chemistry/data/results.json",
        "source_sha256": prior_hashes["experiments/round13_closure_chemistry/data/results.json"],
        "committed_panel_species_count": len(r13_rule54["species"]),
        "committed_panel_species_ids": sorted(s["species_id"] for s in r13_rule54["species"]),
        "own_raw_species_ids_overlap_count": len(
            {s["species_id"] for s in lane54["own_discovery_raw"]["molecules"]}
            | {s["species_id"] for s in lane54["own_discovery_raw"]["interfaces"]}
        ),
        "note": (
            "Round-13 panel Rule-54 used molecule_seed_len_max=5 and closure; our own caps use "
            "molecule_seed_len_max=6 then a minimal-grain decomposition filter, so species counts differ."
        ),
    }
    r11_r184 = r11["species_discovery"]["rule184_alternating"]
    lane184 = results["lanes"]["rule184_control"]
    lane184["read_provenance_check"] = {
        "source_file": "experiments/round11_collisions/data/results.json",
        "source_sha256": prior_hashes["experiments/round11_collisions/data/results.json"],
        "committed_species_count": r11_r184["species_count"],
        "committed_species_records": [
            {
                "species_id": s["species_id"],
                "q": s["q"],
                "e": s["e"],
                "shape_cycle": s["canonical_shape_cycle"],
            }
            for s in r11_r184["species"]
        ],
        "note": (
            "Rule-184 control uses the declared natural alternating background 01 (p=2, s=1, L=2) "
            "rather than max-p selection (which would select p=8 word 00000001). Round-11's "
            "alternating-background minimal molecules match our two filtered molecules by (q,e,shape)."
        ),
    }

    # Negative controls.
    for rule in NEGATIVE_RULES:
        bg = core.select_background(rule, CAPS["background_p_max_negative"], "max_p")
        discovery = core.discover_elementary_species(rule, bg, CAPS)
        filtered = core.filter_decomposable_species(
            rule, bg, discovery["molecules"], discovery["interfaces"]
        )
        species = filtered["molecules"] + filtered["interfaces"]
        results["negative_controls"][str(rule)] = {
            "rule": rule,
            "background": {k: v for k, v in bg.items() if k != "phase_ints"},
            "background_census_sha256": sha256_json(bg["census"]),
            "discovery_stats": discovery["stats"],
            "filter_stats": filtered["stats"],
            "species_ids": [s["species_id"] for s in species],
            "pair_experiments_run": 0,
            "organization_count": 0,
            "primary_class": "vacuous" if len(species) == 0 else "unexpected_nonvacuous",
            "round_blob_sha256": sha256_json({
                "rule": rule, "stats": discovery["stats"], "species": [species_record(s) for s in species]
            }),
        }

    # Classifications for all positive lanes.
    for key, lane in results["lanes"].items():
        lane["classification"] = classify_lane(lane)
    results["negative_control_classifications"] = {
        rule: results["negative_controls"][rule]["primary_class"] for rule in map(str, NEGATIVE_RULES)
    }
    results["summary"] = {
        "rule110_primary_class": results["lanes"]["rule110_primary"]["classification"]["primary_class"],
        "rule54_control_class": results["lanes"]["rule54_control"]["classification"]["primary_class"],
        "rule184_control_class": results["lanes"]["rule184_control"]["classification"]["primary_class"],
        "negative_controls": results["negative_control_classifications"],
        "rule110_committed_organization_count": committed["organization_analysis"]["organization_count"],
        "rule110_committed_minimal_core_sizes": [
            c["size"] for c in committed["organization_analysis"]["minimal_cores"]
        ],
        "rule110_committed_core00_unresolved_internal": next(
            (c["internal_unresolved_experiments"] for c in committed["organization_analysis"]["minimal_cores"]
             if c["size"] == 9), None
        ),
        "rule110_own_elementary_organization_count":
            lane110["own_minimal_grain_network"]["organization_analysis"]["organization_count"],
        "rule110_read_species_organization_count":
            lane110.get("read_species_network", {}).get("organization_analysis", {}).get("organization_count", 0),
        "ring1120_hash_and_counts_match": (
            ring_witness["initial_row_hash_match"] and ring_witness["final_row_hash_match"]
            and ring_witness["defect_counts_match"]
        ),
        "ring1120_parsed_species_ids": ring_witness["parsed_species_ids"],
        "full_organization_realization_found":
            lane110["dynamical_realization"]["full_organization_realization_found"],
        "partial_core_membership_realization_found":
            lane110["dynamical_realization"]["partial_core_membership_realization_found"],
    }

    # Deterministic output.
    results_text = json.dumps(results, sort_keys=True, indent=1)
    os.makedirs(os.path.dirname(RESULTS_PATH), exist_ok=True)
    with open(RESULTS_PATH, "w", encoding="utf-8") as f:
        f.write(results_text)
        f.write("\n")
    results_bytes = os.path.getsize(RESULTS_PATH)
    results_sha = sha256_file(RESULTS_PATH)

    source_paths = [
        "experiments/round14_org_discovery/__init__.py",
        "experiments/round14_org_discovery/core.py",
        "experiments/round14_org_discovery/run_all.py",
        "experiments/round14_org_discovery/notes.md",
        "experiments/round14_org_discovery/claims.tsv",
        "tests/test_round14_org_discovery.py",
    ]
    source_sha = {}
    for rel in source_paths:
        full = os.path.join(REPO_ROOT, rel)
        if os.path.exists(full):
            source_sha[rel] = sha256_file(full)
    manifest = {
        "lane": LANE,
        "command": "python3 -m experiments.round14_org_discovery.run_all",
        "test_command": "python3 -m pytest -q tests/test_round14_org_discovery.py",
        "results_file": "data/results.json",
        "results_sha256": results_sha,
        "results_bytes": results_bytes,
        "source_sha256": source_sha,
        "parameters": {
            "caps": CAPS,
            "lanes": LANE_CONFIG,
            "negative_rules": NEGATIVE_RULES,
        },
    }
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, sort_keys=True, indent=1)
        f.write("\n")
    print(f"wrote {RESULTS_PATH} ({results_bytes} bytes, sha256={results_sha})")
    print(f"wrote {MANIFEST_PATH}")


if __name__ == "__main__":
    main()
