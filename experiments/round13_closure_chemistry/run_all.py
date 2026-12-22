"""Generate ``data/results.json`` and ``manifest.json`` for lane round13_closure_chemistry."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

from . import closure
from . import core

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]

LANE = "round13_closure_chemistry"
COMMAND = "python3 -m experiments.round13_closure_chemistry.run_all"

SOURCE_FILES = [
    "experiments/round13_closure_chemistry/__init__.py",
    "experiments/round13_closure_chemistry/core.py",
    "experiments/round13_closure_chemistry/closure.py",
    "experiments/round13_closure_chemistry/run_all.py",
    "experiments/round13_closure_chemistry/notes.md",
    "experiments/round13_closure_chemistry/claims.tsv",
    "tests/test_round13_closure_chemistry.py",
]

ROUND11_RESULTS = "experiments/round11_collisions/data/results.json"

PANEL = [
    {"rule": 110, "role": "required_primary_ether"},
    {"rule": 54, "role": "required_ether_temporal_cycle"},
    {"rule": 184, "role": "required_shift_ether_rich"},
    {"rule": 30, "role": "required_chaotic"},
    {"rule": 45, "role": "required_chaotic"},
    {"rule": 22, "role": "required_chaotic"},
    {"rule": 90, "role": "required_additive"},
    {"rule": 0, "role": "negative_trivial_fixed_0"},
    {"rule": 255, "role": "negative_trivial_fixed_1"},
    {"rule": 8, "role": "negative_trivial_fixed_0"},
    {"rule": 170, "role": "control_all_primitive_shift"},
    {"rule": 204, "role": "control_all_primitive_fixed"},
]

PRIMARY_CAPS = dict(closure.DEFAULT_CAPS)
PRIMARY_CAPS.update(
    {
        "max_rounds": 3,
        "max_product_experiments_per_round": 900,
    }
)

PANEL_CAPS = dict(closure.DEFAULT_CAPS)
PANEL_CAPS.update(
    {
        "molecule_seed_len_max": 5,
        "interface_seed_len_max": 2,
        "max_rounds": 2,
        "product_horizon": 160,
        "product_n": 640,
        "product_center": 320,
        "product_margin": 60,
        "chain_window": 30,
    }
)

CONTROL_CAPS = dict(PANEL_CAPS)
CONTROL_CAPS.update(
    {
        "molecule_seed_len_max": 2,
        "interface_seed_len_max": 1,
        "max_rounds": 1,
    }
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical_shape_cycle(shapes: Sequence[Sequence[int]]) -> Tuple[Tuple[int, ...], ...]:
    cyc = tuple(tuple(int(v) for v in sh) for sh in shapes)
    q = len(cyc)
    if q == 0:
        return tuple()
    return min(tuple(cyc[(i + u) % q] for i in range(q)) for u in range(q))


def round11_species_signatures() -> Dict[str, List[Dict]]:
    path = ROOT / ROUND11_RESULTS
    data = json.loads(path.read_text(encoding="utf-8"))
    out: Dict[str, List[Dict]] = {}
    for sp in data["species_discovery"]["rule110"]["species"]:
        out.setdefault("species_discovery_rule110", []).append(
            {
                "species_id": sp["species_id"],
                "q": int(sp["q"]),
                "e": int(sp["e"]),
                "width": int(sp["defect_width"]),
                "canonical_shape_cycle": canonical_shape_cycle(sp["canonical_shape_cycle"]),
                "source": "round11_species_discovery_rule110",
            }
        )
    for sp in data["rule110"]["collision_table"]["emergent_species"]:
        out.setdefault("emergent_rule110", []).append(
            {
                "species_id": sp["species_id"],
                "q": int(sp["q"]),
                "e": int(sp["e"]),
                "width": int(sp["defect_width"]),
                "canonical_shape_cycle": canonical_shape_cycle(sp["shapes"]),
                "source": "round11_emergent_rule110",
            }
        )
    return out


def build_mapping_and_comparison(primary: Dict) -> Dict:
    r11_path = ROOT / ROUND11_RESULTS
    r11 = json.loads(r11_path.read_text(encoding="utf-8"))
    sigs = round11_species_signatures()
    all_r11 = sigs.get("species_discovery_rule110", []) + sigs.get("emergent_rule110", [])
    index: Dict[Tuple, List[Dict]] = {}
    for s in all_r11:
        index.setdefault((s["q"], s["e"], s["canonical_shape_cycle"]), []).append(s)
    mapping_rows = []
    for sp in primary["species"]:
        row = {
            "our_species_id": sp["species_id"],
            "kind": sp["kind"],
            "charge": sp["charge"],
            "q": sp["q"],
            "e": sp["e"],
            "width": sp["width"],
            "round_first_seen": sp["round_first_seen"],
            "origin": sp["origin"],
            "round11_species_id": None,
            "round11_source": None,
            "match_basis": None,
        }
        if sp["kind"] == "molecule":
            key = (sp["q"], sp["e"], canonical_shape_cycle(sp["shape_cycle"]))
            matches = index.get(key, [])
            if matches:
                row["round11_species_id"] = matches[0]["species_id"]
                row["round11_source"] = matches[0]["source"]
                row["match_basis"] = (
                    "exact equality of (q, e, canonical cyclic defect shape cycle)"
                )
            else:
                row["match_basis"] = "no Round-11 molecule signature match within caps"
        else:
            row["match_basis"] = (
                "domain-interface morphism (nonzero charge) has no Round-11 "
                "reference-biased species counterpart"
            )
        mapping_rows.append(row)
    mapped_r11_ids = {r["round11_species_id"] for r in mapping_rows if r["round11_species_id"]}
    r11_ids = [s["species_id"] for s in all_r11]
    unmapped_r11 = [sid for sid in r11_ids if sid not in mapped_r11_ids]
    # Find the Round-11 S05+S03 unresolved pair versus our domain-interface resolution.
    by_id = {sp["species_id"]: sp for sp in primary["species"]}
    r11_to_our: Dict[str, List[str]] = {}
    for r in mapping_rows:
        if r["round11_species_id"]:
            r11_to_our.setdefault(r["round11_species_id"], []).append(r["our_species_id"])
    s05_ours = set(r11_to_our.get("R110-S05", []))
    s03_ours = set(r11_to_our.get("R110-S03", []))
    s04_ours = set(r11_to_our.get("R110-S04", []))
    verdict_change_witness = None
    composite_witness = None
    experiments = primary.get("experiments", [])
    for exp in experiments:
        if exp["outcome_class"] == "domain_interface":
            ins = set(exp["incoming_ids"])
            if verdict_change_witness is None and (ins & s05_ours) and (ins & s03_ours):
                verdict_change_witness = {
                    "experiment_id": exp["experiment_id"],
                    "sector": exp["sector"],
                    "round": exp["round"],
                    "incoming_ids": exp["incoming_ids"],
                    "outgoing_ids": exp["outgoing_ids"],
                    "outcome_class": exp["outcome_class"],
                    "residual": exp["residual"],
                    "objects": exp["objects"],
                    "round11_counterpart": {
                        "species_pair": ["R110-S05", "R110-S03"],
                        "round11_outcome_kind": "unresolved",
                        "round11_unresolved_entry_count": 42,
                        "note": (
                            "Round-11 reference-biased residual windows classify every "
                            "alignment pair of S05+S03 as unresolved growing residual; "
                            "the domain/morphism-aware closure resolves the same "
                            "collision into three known interface morphisms."
                        ),
                    },
                }
        if exp["outcome_class"] == "composite_bound":
            ins = set(exp["incoming_ids"])
            if composite_witness is None and (ins & s05_ours) and (ins & s04_ours):
                composite_witness = {
                    "experiment_id": exp["experiment_id"],
                    "sector": exp["sector"],
                    "round": exp["round"],
                    "incoming_ids": exp["incoming_ids"],
                    "outgoing_ids": exp["outgoing_ids"],
                    "outcome_class": exp["outcome_class"],
                    "residual": exp["residual"],
                    "objects": exp["objects"],
                    "round11_counterpart": {
                        "species_pair": ["R110-S05", "R110-S04"],
                        "round11_outcome_kind": "emergent_resolved",
                        "round11_emergent_species_id": "R110-N03",
                    },
                }
    r11_summary = r11["summary"]
    round1 = primary["rounds"][0] if primary.get("rounds") else {}
    return {
        "round11_results_file": ROUND11_RESULTS,
        "round11_results_sha256": sha256_file(r11_path),
        "round11_conventions": {
            "background": "reference-biased phase-0 ether defect D_t = X_t XOR B_t",
            "vocabulary": "localised defect species only; no domain-interface morphisms",
        },
        "mapping_table": mapping_rows,
        "round11_ids_mapped": sorted(mapped_r11_ids),
        "round11_ids_unmapped": unmapped_r11,
        "unmapped_reasons": {
            "R110-S01": "wider-seed species outside the declared elementary seed caps",
            "R110-S02": "q=30 wider-seed species outside the declared elementary seed caps",
            "R110-N01": "not produced within the declared 3-round closure caps/alignments",
            "R110-N02": "not produced within the declared 3-round closure caps/alignments",
        },
        "outcome_comparison": {
            "round11_rule110_collision_entries": r11_summary["rule110_collision_entries"],
            "round11_rule110_outcome_counts": r11_summary["rule110_outcome_counts"],
            "our_round1_experiments": round1.get("experiments_run"),
            "our_round1_outcome_counts": round1.get("outcome_class_counts"),
            "note": (
                "Experiment sets are not identical (different vocabulary, caps, rings/lines, "
                "and alignment coverage); comparison is of declared outcome classes, not a "
                "one-to-one replay."
            ),
        },
        "domain_interface_verdict_change_witness": verdict_change_witness,
        "composite_bound_mapping_witness": composite_witness,
    }


def witness_ring_1120_certificate(primary: Dict) -> Dict:
    """Exact certificate for the shifted-6 ether interval made of two interfaces."""
    bg = core.select_background(110, 14)
    p = bg["p"]
    s = bg["s"]
    pi = bg["phase_ints"]
    N = 1120

    def pbit(phase: int, i: int) -> int:
        return (pi[phase % p] >> (i % p)) & 1

    x = 0
    for i in range(N):
        bit = pbit(8, i) if 281 <= i < 302 else pbit(0, i)
        if bit:
            x |= 1 << i
    rows = [x]
    for _ in range(420):
        x = core.ring_step(x, 110, N)
        rows.append(x)
    checkpoint_times = [0, 84, 168, 252, 336, 420]
    expected_counts = {0: 11, 84: 67, 168: 123, 252: 179, 336: 235, 420: 291}
    observed_counts = {}
    l_positions = []
    r_positions = []
    piecewise_failures = 0
    for t in range(421):
        At = (s * t) % p
        row = rows[t]
        bad = [i for i in range(N) if ((row >> i) & 1) != pbit(At, i)]
        l = min(bad)
        r = max(bad) + 1
        l_positions.append(l)
        r_positions.append(r)
        inside_ok = all(((row >> i) & 1) == pbit((At + 8) % p, i) for i in range(l, r))
        if not inside_ok:
            piecewise_failures += 1
        if t in expected_counts:
            observed_counts[t] = len(bad)
    left_kinematics = sorted({l_positions[t + 4] - l_positions[t] for t in range(421 - 4)})
    right_kinematics = sorted({r_positions[t + 3] - r_positions[t] for t in range(421 - 3)})
    # Match the two sharp interface species discovered by the rule-only scan.
    def find_interface(charge: int, q: int, e: int) -> Dict:
        for sp in primary["species"]:
            if (
                sp["kind"] == "interface"
                and sp["charge"] == charge
                and sp["q"] == q
                and sp["e"] == e
            ):
                return {
                    "species_id": sp["species_id"],
                    "charge": sp["charge"],
                    "q": sp["q"],
                    "e": sp["e"],
                    "width": sp["width"],
                    "alignments": len(sp["alignments"]),
                }
        return {}

    left_species = find_interface(8, 4, -2)
    right_species = find_interface(6, 3, 2)
    return {
        "ring_size": N,
        "initial_interval": [281, 302],
        "interior_shift_phase": 8,
        "checkpoint_times": checkpoint_times,
        "expected_defect_counts": expected_counts,
        "observed_defect_counts": observed_counts,
        "defect_counts_match": observed_counts == expected_counts,
        "piecewise_formula_failures": piecewise_failures,
        "left_interface_charge": 8,
        "right_interface_charge": 6,
        "charge_sum_mod_p": (8 + 6) % p,
        "left_cut_kinematics_q4_deltas": left_kinematics,
        "right_cut_kinematics_q3_deltas": right_kinematics,
        "left_velocity": "-1/2",
        "right_velocity": "2/3",
        "left_interface_species": left_species,
        "right_interface_species": right_species,
        "ring_row_sha256_t0": hashlib.sha256(
            core.int_to_word(rows[0], N).encode("ascii")
        ).hexdigest(),
        "ring_row_sha256_t420": hashlib.sha256(
            core.int_to_word(rows[420], N).encode("ascii")
        ).hexdigest(),
        "interpretation": (
            "Under the domain/morphism-aware vocabulary this configuration is exactly "
            "a composition of the two known interfaces 0->8 (q4,e-2) and 8->0 (gauged "
            "0->6, q3,e2); under the Round-11 reference-biased defect vocabulary it is "
            "an unbounded growing defect with no finite particle description."
        ),
    }


def alternative_background_census(
    rule: int, target_word: str, p_max: int, caps: Dict
) -> Dict:
    candidates = core.enumerate_pure_shift_backgrounds(rule, p_max)
    chosen = None
    for c in candidates:
        if c["word"] == target_word:
            chosen = dict(c)
            break
    if chosen is None:
        return {"rule": rule, "target_word": target_word, "found": False}
    p = chosen["p"]
    chosen["phase_ints"] = tuple(core.rotate_int(chosen["word_int"], r, p) for r in range(p))
    chosen["pure_shift_classes_within_p_max"] = len(candidates)
    chosen["candidate_summary"] = []
    disc_caps = dict(caps)
    disc = core.discover_elementary_species(rule, chosen, disc_caps)
    return {
        "rule": rule,
        "target_word": target_word,
        "found": True,
        "p": chosen["p"],
        "s": chosen["s"],
        "L": chosen["L"],
        "molecules": len(disc["molecules"]),
        "interfaces": len(disc["interfaces"]),
        "stats": disc["stats"],
    }


def aliasing_and_negative_checks(primary: Dict, panel_by_rule: Dict) -> Dict:
    caps = PRIMARY_CAPS
    # Background-choice aliasing checks (bounded elementary discovery only).
    alt_specs = [
        (184, "01", 8),
        (54, "0011", 8),
        (110, "0111", 14),
    ]
    background_alias = []
    for rule, word, p_max in alt_specs:
        selected_case = panel_by_rule.get(rule, primary)
        selected_bg = selected_case["background"]
        alt_disc = alternative_background_census(rule, word, p_max, caps)
        selected_mols = selected_case["discovery_stats"]["molecules"]
        selected_ifs = selected_case["discovery_stats"]["interfaces"]
        background_alias.append(
            {
                "rule": rule,
                "selected_background": {
                    "word": selected_bg["word"],
                    "p": selected_bg["p"],
                    "s": selected_bg["s"],
                },
                "selected_elementary_counts": {
                    "molecules": selected_mols,
                    "interfaces": selected_ifs,
                },
                "alternative_background": alt_disc,
                "vocabulary_changed": (
                    alt_disc.get("found", False)
                    and (
                        alt_disc.get("molecules") != selected_mols
                        or alt_disc.get("interfaces") != selected_ifs
                    )
                ),
            }
        )
    # Phase / translation gauge alignment checks on a declared primary species.
    bg = core.select_background(110, 14)
    line = core.LineBackground(110, bg, caps["line_n"], caps["line_center"])
    gauge_checks = 0
    gauge_failures = 0
    sample_species = next(
        (sp for sp in primary["species"] if sp["kind"] == "molecule"), None
    )
    if sample_species is not None:
        aligns = sample_species["alignments"]
        key = (
            sample_species["q"],
            sample_species["e"],
            canonical_shape_cycle(sample_species["shape_cycle"]),
        )
        for u, a in aligns[: min(4, len(aligns))]:
            mask = core.shape_mask(sample_species["shape_cycle"][u])
            anchor = core._place_anchor(line.center, a, bg["p"])
            row = line.phase_row_int(0) ^ ((mask << anchor) & line.mask)
            horizon = max(caps["align_horizon"], sample_species["q"] + caps["align_min_checks"] + 4)
            rows = line.simulate(row, 0, 0, horizon)
            det = core.detect_rigid_line(
                rows,
                line.n,
                bg["p"],
                bg["s"],
                q_max=sample_species["q"],
                min_checks=caps["align_min_checks"],
                margin=caps["line_margin"],
                t0_max=0,
            )
            gauge_checks += 1
            if det is None:
                gauge_failures += 1
                continue
            sig = core.molecule_signature(rows, det, line, 0, caps["line_margin"])
            if sig is None:
                gauge_failures += 1
                continue
            got = (sig["q"], sig["e"], canonical_shape_cycle(sig["shape_cycle"]))
            if got != key:
                gauge_failures += 1
    # Reflection is not a declared symmetry (exact rule conjugation table).
    reflected_rule = 0
    for triple in range(8):
        l = (triple >> 2) & 1
        c = (triple >> 1) & 1
        h = triple & 1
        bit = core.rule_bit(110, l, c, h)
        refl_triple = (h << 2) | (c << 1) | l
        if bit:
            reflected_rule |= 1 << refl_triple
    return {
        "background_choice_aliasing": background_alias,
        "translation_phase_gauge_alignment_checks": {
            "species_id": sample_species["species_id"] if sample_species else None,
            "checks": gauge_checks,
            "failures": gauge_failures,
        },
        "reflection_rule110_to_rule124": reflected_rule,
        "reflection_is_symmetry_of_rule110": reflected_rule == 110,
        "negative_control_vacuous_rules": [
            rule
            for rule, case in panel_by_rule.items()
            if case["classification"]["closure_status"] == "vacuous"
        ],
    }


def build_manifest(results_path: Path, results: Dict) -> Dict:
    manifest = {
        "lane": LANE,
        "command": COMMAND,
        "results_file": "data/results.json",
        "results_sha256": sha256_file(results_path),
        "source_sha256": {
            rel: sha256_file(ROOT / rel) for rel in SOURCE_FILES if (ROOT / rel).exists()
        },
        "parameters": {
            "primary_rule": 110,
            "primary_caps": PRIMARY_CAPS,
            "panel_caps": PANEL_CAPS,
            "control_caps": CONTROL_CAPS,
            "panel": PANEL,
            "round11_results_file": ROUND11_RESULTS,
            "round11_results_sha256": results["comparison_round11"]["round11_results_sha256"],
        },
    }
    return manifest


def main() -> None:
    primary = closure.run_closure_case(
        110, PRIMARY_CAPS, "required_primary_ether", include_experiments=True
    )
    panel_by_rule: Dict[int, Dict] = {110: primary}
    panel_run_records = []
    for entry in PANEL:
        rule = int(entry["rule"])
        role = entry["role"]
        if rule == 110:
            case = primary
        else:
            caps = CONTROL_CAPS if role.startswith("control_") else PANEL_CAPS
            case = closure.run_closure_case(rule, caps, role, include_experiments=False)
            panel_by_rule[rule] = case
        panel_run_records.append(
            {
                "rule": rule,
                "role": role,
                "panel_section": "controls" if role.startswith("control_") else "required_panel",
                "background": case["background"],
                "elementary_species": sum(
                    1 for sp in case["species"] if sp["origin"] == "seed"
                ),
                "species_total": len(case["species"]),
                "final_species": case["final_registry_summary"]["species_total"],
                "species_kind_counts": {
                    "molecules": case["final_registry_summary"]["molecules"],
                    "interfaces": case["final_registry_summary"]["interfaces"],
                },
                "rounds": case["rounds"],
                "classification": case["classification"],
                "three_body_audit": case["three_body_audit"],
            }
        )
    comparison = build_mapping_and_comparison(primary)
    witness = witness_ring_1120_certificate(primary)
    aliasing = aliasing_and_negative_checks(primary, panel_by_rule)
    results = {
        "lane": LANE,
        "round": 13,
        "owner": "round13-closure-chemistry",
        "evidence_type": (
            "exact integer / boolean / rational (Fraction) arithmetic and SHA-256 "
            "certificates over declared finite rings/lines; no floating point"
        ),
        "status_labels": [
            "proved",
            "independently reproduced",
            "numerically supported",
            "conjectural",
            "refuted",
        ],
        "conventions": {
            "eca_rule": "f_R(l,c,h) = (R >> (4*l + 2*c + h)) & 1",
            "ring": (
                "cell i is bit i of an integer, cell 0 leftmost; neighbours i-1,i+1 "
                "mod N; shift_s(w)[i] = w[(i-s) mod p] (pattern moves right for s>0)"
            ),
            "line": (
                "finite n-cell line with exact infinite vacuum boundary padding: left "
                "neighbour of cell 0 is phase_{A+s*t}[-1], right neighbour of cell n-1 "
                "is phase_{B+s*t}[n] at time t"
            ),
            "vacuum_phase": (
                "pure-shift background w of minimal period p with F_R(w)=shift_s(w); "
                "phase r in Z_p has word phase_r[i]=w[(i-r) mod p] and evolves "
                "r -> r+s mod p"
            ),
            "morphism": (
                "a 0->delta vacuum-phase morphism (molecule if delta=0, interface if "
                "delta!=0) is a rigid translation class of rows asymptotic to phase 0 "
                "on the left and phase delta on the right; canonical signature = "
                "(kind, charge, q, e, canonical cyclic defect/interface shape cycle)"
            ),
            "morphism_gauge": (
                "spatial translation, temporal phase rotation and background phase "
                "shift are gauged; relative charge delta=B-A mod p is invariant; "
                "reflection is not a declared symmetry of Rule 110 (reflected rule is 124)"
            ),
            "closure_operator": (
                "P_{n+1} = P_n union Products_2(P_n,P_n) union declared three-body / "
                "interface probes; synchronous rounds build proposals from the "
                "vocabulary at the start of the round; new species are committed only "
                "after a fully certified outcome"
            ),
            "product_outcome_classes": [
                "annihilation",
                "emergent_known",
                "emergent_new",
                "composite_bound",
                "domain_interface",
                "unresolved",
                "foreign",
            ],
            "arithmetic": "exact integer, boolean and Fraction rational; SHA-256 over canonical JSON/ASCII",
            "background_selection": (
                "pure-shift vacuum classes only: maximal minimal period p <= p_max "
                "(p_max=14 for Rule 110 primary, 8 for panel), then maximal temporal "
                "period L, then lexicographically smallest word; not intrinsic and "
                "explicitly background-sensitive (see aliasing_and_negative_checks)"
            ),
        },
        "caps": {
            "primary_caps": PRIMARY_CAPS,
            "panel_caps": PANEL_CAPS,
            "control_caps": CONTROL_CAPS,
            "panel": PANEL,
        },
        "primary_rule110": primary,
        "panel": panel_run_records,
        "panel_cases_by_rule": {
            str(r): {
                key: case[key]
                for key in (
                    "rule",
                    "panel_role",
                    "background",
                    "discovery_stats",
                    "registry_round_summaries",
                    "species",
                    "rounds",
                    "classification",
                    "self_constructing_witnesses",
                    "final_registry_summary",
                    "three_body_audit",
                    "exemplar_experiments",
                )
            }
            for r, case in sorted(panel_by_rule.items())
        },
        "comparison_round11": comparison,
        "domain_interface_witness_ring1120": witness,
        "aliasing_and_negative_checks": aliasing,
    }
    results_path = BASE / "data" / "results.json"
    results_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.write_text(
        json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    manifest = build_manifest(results_path, results)
    (BASE / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
