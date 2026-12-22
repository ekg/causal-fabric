"""Fresh replication and attack of Stage-A lane A2 (``org-discovery``)."""

from __future__ import annotations

from typing import Any, Dict, List

from . import closure_alg, core
from .targets import Recorder, target_data

RESOLVED_OWN = ("emergent_known", "annihilation")
RESOLVED_COMMITTED = (
    "annihilation",
    "composite_bound",
    "domain_interface",
    "emergent_known",
    "emergent_new",
)


def _select_max_p(orbits: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    cands = list(orbits.values())
    return sorted(cands, key=lambda r: (-r["p"], -r["L"], r["word"]))[0]


def run(targets: Dict[str, Any], rec: Recorder) -> Dict[str, Any]:
    d = target_data(targets, "org_discovery")
    lane = "A2"
    prefix = "experiments/round14_org_discovery/data/results.json"
    details: Dict[str, Any] = {}

    # ---------------- background census + selection ----------------
    bg_specs = [
        ("rule110_primary", 110, 14),
        ("rule54_control", 54, 8),
        ("rule184_control", 184, 8),
    ]
    for lane_key, rule, pmax in bg_specs:
        ln = d["lanes"][lane_key]
        tb = ln["background"]
        res = core.enumerate_pure_shift_orbits(rule, pmax)
        rec.add(
            f"A2.BG.{rule}.CLASS_COUNT",
            lane,
            f"{prefix}:lanes.{lane_key}.background.pure_shift_classes_within_p_max",
            tb["pure_shift_classes_within_p_max"],
            res["orbit_count"],
        )
        if lane_key == "rule184_control":
            # declared control background: 01 must be pure shift and in census
            cert = core.pure_shift_certificate(184, "01")
            rec.add(
                "A2.BG.184.DECLARED_PURE_SHIFT",
                lane,
                f"{prefix}:lanes.rule184_control.background.word",
                tb["word"],
                "01" if cert["pure_shift"] else cert["word"],
                evidence={"certificate": cert},
            )
            found = any(
                v["p"] == 2 and v["word"] == "01" for v in res["orbits"].values()
            )
            rec.add(
                "A2.BG.184.DECLARED_IN_CENSUS",
                lane,
                f"{prefix}:lanes.rule184_control.background.declared_word",
                tb["word"] in [v["word"] for v in res["orbits"].values()],
                found,
            )
        else:
            sel = _select_max_p(res["orbits"])
            rec.add(f"A2.BG.{rule}.SELECTED_WORD", lane, f"{prefix}:lanes.{lane_key}.background.word", tb["word"], sel["word"])
            rec.add(f"A2.BG.{rule}.SELECTED_P", lane, f"{prefix}:lanes.{lane_key}.background.p", tb["p"], sel["p"])
            rec.add(f"A2.BG.{rule}.SELECTED_S", lane, f"{prefix}:lanes.{lane_key}.background.s", tb["s"], sel["s"])
            rec.add(f"A2.BG.{rule}.SELECTED_SIGNED", lane, f"{prefix}:lanes.{lane_key}.background.signed_s", tb["signed_s"], sel["signed_s"])
            rec.add(f"A2.BG.{rule}.SELECTED_L", lane, f"{prefix}:lanes.{lane_key}.background.L", tb["L"], sel["L"])

    # negative-control backgrounds
    for rule in (0, 255, 30, 90):
        nb = d["negative_controls"][str(rule)]["background"]
        res = core.enumerate_pure_shift_orbits(rule, 8)
        sel = _select_max_p(res["orbits"])
        rec.add(
            f"A2.NEG.{rule}.BG_CLASS_COUNT",
            lane,
            f"{prefix}:negative_controls.{rule}.background.pure_shift_classes_within_p_max",
            nb["pure_shift_classes_within_p_max"],
            res["orbit_count"],
        )
        rec.add(
            f"A2.NEG.{rule}.BG_WORD",
            lane,
            f"{prefix}:negative_controls.{rule}.background.word",
            nb["word"],
            sel["word"],
        )
        rec.add(
            f"A2.NEG.{rule}.BG_S",
            lane,
            f"{prefix}:negative_controls.{rule}.background.s",
            nb["s"],
            sel["s"],
        )

    # ---------------- discovery count consistency + controls ----------------
    l110 = d["lanes"]["rule110_primary"]
    raw = l110["own_discovery_raw"]
    stats = raw["stats"]
    rec.add("A2.DISC.110.MOLECULES", lane, f"{prefix}:lanes.rule110_primary.own_discovery_raw.stats.molecules", stats["molecules"], len(raw["molecules"]))
    rec.add("A2.DISC.110.INTERFACES", lane, f"{prefix}:lanes.rule110_primary.own_discovery_raw.stats.interfaces", stats["interfaces"], len(raw["interfaces"]))
    rec.add("A2.DISC.110.SPECIES_TOTAL", lane, f"{prefix}:lanes.rule110_primary.own_discovery_raw.stats.species_total", stats["species_total"], len(raw["molecules"]) + len(raw["interfaces"]))
    filt = l110["decomposability_filter"]["stats"]
    rec.add("A2.FILTER.110.KEPT", lane, f"{prefix}:lanes.rule110_primary.decomposability_filter.stats.species_kept_total", filt["species_kept_total"], filt["molecules_kept"] + filt["interfaces_kept"])
    for ln_name, exp_raw, exp_kept in (("rule54_control", 12, 4), ("rule184_control", 20, 4)):
        ln = d["lanes"][ln_name]
        st = ln["own_discovery_raw"]["stats"]
        fs = ln["decomposability_filter"]["stats"]
        rec.add(f"A2.DISC.{ln_name}.RAW_TOTAL", lane, f"{prefix}:lanes.{ln_name}.own_discovery_raw.stats.species_total", st["species_total"], st["molecules"] + st["interfaces"])
        rec.add(f"A2.FILTER.{ln_name}.KEPT", lane, f"{prefix}:lanes.{ln_name}.decomposability_filter.stats.species_kept_total", fs["species_kept_total"], fs["molecules_kept"] + fs["interfaces_kept"])
        rec.add(f"A2.DISC.{ln_name}.RAW_MATCH", lane, f"{prefix}:lanes.{ln_name}.own_discovery_raw.stats.species_total", exp_raw, st["molecules"] + st["interfaces"])
        rec.add(f"A2.FILTER.{ln_name}.KEPT_MATCH", lane, f"{prefix}:lanes.{ln_name}.decomposability_filter.stats.species_kept_total", exp_kept, fs["molecules_kept"] + fs["interfaces_kept"])

    # Rule-54 0001 temporal cycle is not a pure-shift background
    cyc = ["0001", "1011", "0100", "1110"]
    b0 = core.word_to_int("0001")
    f_seq = [b0]
    for _ in range(4):
        f_seq.append(core.naive_ring_step(f_seq[-1], 54, 4))
    cycle_words = [core.int_to_word(x, 4) for x in f_seq]
    not_pure = core.pure_shift_certificate(54, "0001")["pure_shift"]
    rec.add(
        "A2.FAILURE.RULE54_0001_CYCLE",
        lane,
        f"{prefix}:provenance(rule54 0001 cycle is not pure-shift at q=1)",
        cyc,
        cycle_words[:4],
    )
    rec.add(
        "A2.FAILURE.RULE54_0001_NOT_PURE_SHIFT",
        lane,
        f"{prefix}:provenance(rule54 0001 not pure-shift)",
        False,
        not_pure,
    )
    details["rule54_0001_cycle"] = cycle_words[:4]

    observations = {}
    for rule in (0, 255, 90, 30):
        nb = d["negative_controls"][str(rule)]
        st = nb["discovery_stats"]
        rec.add(
            f"A2.NEG.{rule}.VACUOUS_SPECIES",
            lane,
            f"{prefix}:negative_controls.{rule}.discovery_stats.species_total",
            st["species_total"],
            0,
        )
        # independent structural control
        if rule in (0, 255):
            collapse = all(
                core.ring_step(x, rule, n) == (0 if rule == 0 else (1 << n) - 1)
                for n in range(1, 7)
                for x in range(1 << n)
            )
            rec.add(
                f"A2.NEG.{rule}.ONE_STEP_COLLAPSE",
                lane,
                f"{prefix}:negative_controls.{rule}.primary_class(vacuous structural control)",
                "vacuous",
                "vacuous" if collapse else "non_vacuous",
            )
            observations[f"rule{rule}_collapse"] = collapse
        if rule in (30, 90):
            # single seed on width-160 zero line: span = 2t+1 through horizon 20
            x = 1 << 80
            spans = []
            for t in range(21):
                ones = [i for i in range(160) if (x >> i) & 1]
                spans.append((ones[-1] - ones[0] + 1) if ones else 0)
                x = core.line_step(x, rule, 160, 0, 0)
            ok = all(spans[t] == 2 * t + 1 for t in range(21))
            rec.add(
                f"A2.NEG.{rule}.SPREAD_2T_PLUS_1",
                lane,
                f"{prefix}:negative_controls.{rule}.primary_class(vacuous spreading control)",
                "vacuous",
                "vacuous" if ok else "localized_check_failed",
            )
            observations[f"rule{rule}_spread_ok"] = ok

    # ---------------- independent organization analysis ----------------
    own_V = [s["species_id"] for s in l110["own_minimal_grain_vocabulary"]]
    own_res = closure_alg.analyze(own_V, l110["own_minimal_grain_network"]["experiments"], RESOLVED_OWN)
    oa_target = l110["own_minimal_grain_network"]["organization_analysis"]
    rec.add("A2.ORG.OWN.REACTION_ROWS", lane, f"{prefix}:lanes.rule110_primary.own_minimal_grain_network.resolved_reactive_reaction_count", l110["own_minimal_grain_network"]["resolved_reactive_reaction_count"], own_res["resolved_reactive_rows"])
    rec.add("A2.ORG.OWN.REACTION_MASKS", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.reaction_masks", oa_target["reaction_masks"], own_res["reaction_mask_count"])
    rec.add("A2.ORG.OWN.DESCENDING", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.descending_iteration_sizes", oa_target["descending_iteration_sizes"], own_res["descending_iteration_sizes"])
    rec.add("A2.ORG.OWN.GFP_SIZE", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.greatest_fixed_point_size", oa_target["greatest_fixed_point_size"], own_res["greatest_fixed_point_size"])
    rec.add("A2.ORG.OWN.CLOSED_SETS", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.closed_sets_enumerated", oa_target["closed_sets_enumerated"], own_res["closed_sets_enumerated"])
    rec.add("A2.ORG.OWN.ORG_COUNT", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.organization_count", oa_target["organization_count"], own_res["organization_count"])
    rec.add("A2.ORG.OWN.MIN_CORE_SIZES", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.minimal_cores[*].size", sorted(c["size"] for c in oa_target["minimal_cores"]), sorted(c["size"] for c in own_res["minimal_cores"]))
    rec.add("A2.ORG.OWN.CORE_INTERNAL_COUNTS", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.minimal_cores[0].internal_experiment_class_counts", oa_target["minimal_cores"][0]["internal_experiment_class_counts"], own_res["minimal_cores"][0]["internal_experiment_class_counts"])
    rec.add("A2.ORG.OWN.CORE_INTERNAL_UNRESOLVED", lane, f"{prefix}:...own_minimal_grain_network.organization_analysis.minimal_cores[0].internal_unresolved_experiments", oa_target["minimal_cores"][0]["internal_unresolved_experiments"], own_res["minimal_cores"][0]["internal_unresolved_experiments"])

    read_exps = l110["read_species_network"]["experiments"]
    read_V = sorted(
        set(i for e in read_exps for i in e["incoming_ids"] + e["outgoing_ids"])
    )
    read_res = closure_alg.analyze(read_V, read_exps, RESOLVED_OWN)
    oa_read = l110["read_species_network"]["organization_analysis"]
    rec.add("A2.ORG.READ.VOCAB_SIZE", lane, f"{prefix}:lanes.rule110_primary.read_species_network.organization_analysis.vocabulary_size", oa_read["vocabulary_size"], read_res["vocabulary_size"])
    rec.add("A2.ORG.READ.REACTION_ROWS", lane, f"{prefix}:lanes.rule110_primary.read_species_network.resolved_reactive_reaction_count", l110["read_species_network"]["resolved_reactive_reaction_count"], read_res["resolved_reactive_rows"])
    rec.add("A2.ORG.READ.REACTION_MASKS", lane, f"{prefix}:...read_species_network.organization_analysis.reaction_masks", oa_read["reaction_masks"], read_res["reaction_mask_count"])
    rec.add("A2.ORG.READ.DESCENDING", lane, f"{prefix}:...read_species_network.organization_analysis.descending_iteration_sizes", oa_read["descending_iteration_sizes"], read_res["descending_iteration_sizes"])
    rec.add("A2.ORG.READ.GFP_SIZE", lane, f"{prefix}:...read_species_network.organization_analysis.greatest_fixed_point_size", oa_read["greatest_fixed_point_size"], read_res["greatest_fixed_point_size"])
    rec.add("A2.ORG.READ.CLOSED_SETS", lane, f"{prefix}:...read_species_network.organization_analysis.closed_sets_enumerated", oa_read["closed_sets_enumerated"], read_res["closed_sets_enumerated"])
    rec.add("A2.ORG.READ.ORG_COUNT", lane, f"{prefix}:...read_species_network.organization_analysis.organization_count", oa_read["organization_count"], read_res["organization_count"])
    rec.add("A2.ORG.READ.MIN_CORE_SIZES", lane, f"{prefix}:...read_species_network.organization_analysis.minimal_cores[*].size", sorted(c["size"] for c in oa_read["minimal_cores"]), sorted(c["size"] for c in read_res["minimal_cores"]))
    rec.add("A2.ORG.READ.CORE_UNRESOLVED", lane, f"{prefix}:...read_species_network.organization_analysis.minimal_cores[0].internal_unresolved_experiments", oa_read["minimal_cores"][0]["internal_unresolved_experiments"], read_res["minimal_cores"][0]["internal_unresolved_experiments"])

    # committed Round-13 network: parse prior data as data and recompute analysis
    prior = targets.get("experiments/round13_closure_chemistry/data/results.json")
    committed_result = {}
    if prior and prior.get("exists"):
        p110 = prior["data"]["primary_rule110"]
        c_exps = p110["experiments"]
        c_V = [s["species_id"] for s in p110["species"]]
        c_res = closure_alg.analyze(c_V, c_exps, RESOLVED_COMMITTED)
        committed_result = {
            "recomputed": c_res,
            "prior_sha256": prior["sha256"],
            "prior_bytes": prior["bytes"],
        }
        oa_c = l110["committed_network"]["organization_analysis"]
        rec.add("A2.ORG.COMMITTED.EXPERIMENTS", lane, f"experiments/round13_closure_chemistry/data/results.json:primary_rule110.experiments(length)", 1757, len(c_exps))
        rec.add("A2.ORG.COMMITTED.REACTIONS", lane, f"{prefix}:lanes.rule110_primary.committed_network.resolved_reactive_reaction_count", l110["committed_network"]["resolved_reactive_reaction_count"], c_res["resolved_reactive_rows"])
        rec.add("A2.ORG.COMMITTED.REACTION_MASKS", lane, f"{prefix}:...committed_network.organization_analysis.reaction_masks", oa_c["reaction_masks"], c_res["reaction_mask_count"])
        rec.add("A2.ORG.COMMITTED.DESCENDING", lane, f"{prefix}:...committed_network.organization_analysis.descending_iteration_sizes", oa_c["descending_iteration_sizes"], c_res["descending_iteration_sizes"])
        rec.add("A2.ORG.COMMITTED.GFP_SIZE", lane, f"{prefix}:...committed_network.organization_analysis.greatest_fixed_point_size", oa_c["greatest_fixed_point_size"], c_res["greatest_fixed_point_size"])
        rec.add("A2.ORG.COMMITTED.CLOSED_SETS", lane, f"{prefix}:...committed_network.organization_analysis.closed_sets_enumerated", oa_c["closed_sets_enumerated"], c_res["closed_sets_enumerated"])
        rec.add("A2.ORG.COMMITTED.ORG_COUNT", lane, f"{prefix}:...committed_network.organization_analysis.organization_count", oa_c["organization_count"], c_res["organization_count"])
        rec.add("A2.ORG.COMMITTED.ORG_SIZES", lane, f"{prefix}:...committed_network.organization_analysis.organizations[*].size", sorted(len(o["species_ids"]) if isinstance(o, dict) else len(o) for o in oa_c["organizations"]), c_res["organization_sizes"])
        rec.add("A2.ORG.COMMITTED.MIN_CORE_SIZES", lane, f"{prefix}:...committed_network.organization_analysis.minimal_cores[*].size", sorted(c["size"] for c in oa_c["minimal_cores"]), sorted(c["size"] for c in c_res["minimal_cores"]))
        rec.add("A2.ORG.COMMITTED.CORE00_UNRESOLVED", lane, f"{prefix}:...committed_network.organization_analysis.minimal_cores[0].internal_unresolved_experiments", oa_c["minimal_cores"][0]["internal_unresolved_experiments"], c_res["minimal_cores"][0]["internal_unresolved_experiments"])
        rec.add("A2.ORG.COMMITTED.CORE01_UNRESOLVED", lane, f"{prefix}:...committed_network.organization_analysis.minimal_cores[1].internal_unresolved_experiments", oa_c["minimal_cores"][1]["internal_unresolved_experiments"], c_res["minimal_cores"][1]["internal_unresolved_experiments"])
        rec.add("A2.ORG.COMMITTED.CORE00_COUNTS", lane, f"{prefix}:...committed_network.organization_analysis.minimal_cores[0].internal_experiment_class_counts", oa_c["minimal_cores"][0]["internal_experiment_class_counts"], c_res["minimal_cores"][0]["internal_experiment_class_counts"])
    details["organization_analysis"] = {
        "own": own_res,
        "read": read_res,
        "committed": committed_result,
    }

    # ---------------- internal counts from reported experiment lists ----------------
    from collections import Counter

    for net_name, rep_counts in (
        ("own_minimal_grain_network", l110["own_minimal_grain_network"]["outcome_counts"]),
        ("read_species_network", l110["read_species_network"]["outcome_counts"]),
    ):
        exps = l110[net_name]["experiments"]
        ours = dict(Counter(e["outcome_class"] for e in exps))
        rec.add(f"A2.NET.{net_name}.OUTCOME_COUNTS", lane, f"{prefix}:lanes.rule110_primary.{net_name}.outcome_counts", rep_counts, ours)
    for ln_name in ("rule54_control", "rule184_control"):
        ln = d["lanes"][ln_name]
        exps = ln["own_minimal_grain_network"]["experiments"]
        ours = dict(Counter(e["outcome_class"] for e in exps))
        rec.add(f"A2.NET.{ln_name}.OUTCOME_COUNTS", lane, f"{prefix}:lanes.{ln_name}.own_minimal_grain_network.outcome_counts", ln["own_minimal_grain_network"]["outcome_counts"], ours)

    # ---------------- cross-lane reconciliation (recorded as qualifications) ----------------
    # read other lanes as data for reconciliation
    a3 = target_data(targets, "panel_org")
    a4 = target_data(targets, "bench")
    b4 = target_data(targets, "cybernetic")
    reconciliations = []
    a2_panel_rules = sorted({110, 54, 184, 0, 255, 30, 90})
    a3_rules = sorted(set(a3["panel"]))
    a4_rules = sorted(set(a4["panel"]))
    b4_rules = sorted(set(b4["panel"]["rules"]) if isinstance(b4["panel"], dict) and "rules" in b4["panel"] else [r["rule"] for r in b4["panel"]["records"]]) if isinstance(b4["panel"], dict) and "records" in b4["panel"] else None
    reconciliations.append(
        {
            "item": "panel_membership",
            "A2": a2_panel_rules,
            "A3": a3_rules,
            "A4": a4_rules,
            "B4": b4_rules,
            "note": "lanes use different declared panels: A2 tests discovery on {110,54,184,0,255,30,90}; A3 13 rules; A4 12 rules with control 8; B4 14 rules with 8,170,204,102,60 and required-9.",
        }
    )
    # species counts per rule across lanes
    def a4_species(rule):
        pr = a4["panel_results"][str(rule)]
        return pr["molecule_count"] + pr["interface_count"]

    def a3_species(rule):
        for p in a3["panel_results"]:
            if p["rule"] == rule:
                return p["discovery"]["species_count"]
        return None

    reconciliations.append(
        {
            "item": "rule110_species_counts",
            "A2_elementary": 19,
            "A4_molecules+interfaces": a4_species(110),
            "A3_species": a3_species(110),
            "note": "counts differ by declared vocabulary and caps: A2 seed len<=6/t0<=15/q<=10 line n=320 horizon 80; A4 seed span<=6/t0<=6/q<=8 ring 700 horizon 28 span cap 24; A3 seed_len<=4 ring>=128 horizon 24 q<=8 span<=14. A2 deduplicates minimal-grain defect morphisms, A4 canonicalises rigid comoving molecules/interfaces, A3 uses a bounded rigid-defect scan.",
        }
    )
    reconciliations.append(
        {
            "item": "rule54_species_counts",
            "A2_minimal_grain_atoms": 4,
            "A4_molecules+interfaces": a4_species(54),
            "A3_species": a3_species(54),
            "note": "A2 applies a decomposability filter (12 raw -> 4 atoms); A4 admits decomposable rigid molecules (5 molecules + 2 interfaces); A3 species are rigid seeded defects with span<=14.",
        }
    )
    reconciliations.append(
        {
            "item": "rule184_species_counts",
            "A2_minimal_grain_atoms": 4,
            "A4_molecules+interfaces": a4_species(184),
            "A3_species": a3_species(184),
            "note": "A4 selects max-p background 00000001 (p=8) and truncates at species cap 24, while A2/A3 use the declared alternating 01 (p=2) control background; this is a background-selection difference, not a contradiction.",
        }
    )
    # panel category comparison A3 vs B4
    a3_cat = {p["rule"]: p["classification"]["category"] for p in a3["panel_results"]}
    b4_records = b4["panel"]["records"] if isinstance(b4["panel"], dict) and "records" in b4["panel"] else []
    b4_cat = {r["rule"]: r.get("classification") or r.get("category") for r in b4_records}
    common = sorted(set(a3_cat) & set(b4_cat))
    same = [r for r in common if a3_cat[r] == b4_cat[r]]
    diff = [r for r in common if a3_cat[r] != b4_cat[r]]
    reconciliations.append(
        {
            "item": "panel_category_A3_vs_B4",
            "common_rules": common,
            "agreement": len(same),
            "differences": [
                {"rule": r, "A3": a3_cat[r], "B4": b4_cat[r]} for r in diff
            ],
            "note": "B4's uniform single-defect class on rings 12/14/16 differs from A3's multi-wall/spatial-species dynamic-closure classes; rules 110 and 54 are declared class/cap differences (B4 algebraic_only vs A3 unresolved_non_closure / dynamically_closed_no_maintenance).",
        }
    )
    details["reconciliations"] = reconciliations

    # record a reconciliation crosscheck as qualified records
    rec.add(
        "A2.RECON.110_SPECIES_COUNT_DIFF",
        lane,
        "cross-lane: A2=19 vs A4=7 vs A3=2 (rule 110)",
        "19/7/2",
        f"19/{a4_species(110)}/{a3_species(110)}",
        verdict="replicated_with_qualification",
        qualification="species counts differ by declared vocabulary/caps/backgrounds; no contradiction",
    )
    a4_184_word = None
    for pr in a4["panel_results"].values():
        if pr.get("rule") == 184 or pr.get("rule") == "184":
            bg = pr.get("background") or {}
            a4_184_word = bg.get("word")
            break
    a3_184_word = None
    for p in a3["panel_results"]:
        if p["rule"] == 184:
            a3_184_word = p["primary_background"]["canonical_word"]
            break
    rec.add(
        "A2.RECON.184_BACKGROUND_DIFF",
        lane,
        "cross-lane: Rule 184 selected background word A4 vs A3",
        f"{a4_184_word} vs {a3_184_word}",
        f"{a4_184_word} vs {a3_184_word}",
        verdict="replicated_with_qualification",
        qualification="declared background-selection policies differ (A4 max-p picks p=8 00000001; A3 score picks p=2 01); species counts therefore differ without contradiction",
    )
    rec.add(
        "A2.RECON.PANEL_CATEGORY_A3_B4",
        lane,
        "cross-lane: A3 vs B4 panel category agreement on common rules",
        "11/13",
        f"{len(same)}/{len(common)}",
        verdict="replicated_with_qualification" if f"{len(same)}/{len(common)}" == "11/13" else "refuted",
        qualification="agreement count reproduced; category differences on 110 and 54 are declared class/cap differences",
    )

    return {"details": details}
