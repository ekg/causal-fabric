"""Run the frozen Wave-4 R4 blinded reconstruction experiment (no port order).

Usage:
    python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py

Dataset, seeds, observer decision rules and bands are frozen in
PREREGISTRATION.md before this script is run.  The script:
  1. generates main `noports` public fabrics (anonymous unordered predecessor
     sets) and an ordered-port reference block from the same seeds;
  2. runs all metadata/blinding checks (id permutation, event-list order,
     preds-list order, label shuffle, forbidden keys/text);
  3. calls the public `noports` observer on serialized public fabrics only and
     the frozen R2 `observer_ordered` on the ordered reference block;
  4. hands predictions and truth separately to the evaluator;
  5. writes `results.json` next to this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import evaluator  # noqa: E402
import generator  # noqa: E402
import observer  # noqa: E402
import observer_ordered  # noqa: E402

PREREG_PATH = HERE / "PREREGISTRATION.md"
RESULTS_PATH = HERE / "results.json"
L5_RESULTS_PATH = HERE.parents[1] / "wave2" / "L5_blinded" / "results.json"
R2_RESULTS_PATH = HERE.parents[1] / "wave3" / "R2_blinded" / "results.json"

# --- frozen dataset specification (see PREREGISTRATION.md) -----------------
STRUCTURED_MASTER_SEEDS = [98001, 98002, 98003, 98004]
CA_RULES = [0, 204, 170, 90, 60, 150, 110]
ASYNC_RULES = ["set1", "toggle", "xor_pair", "and_pair", "maj3", "xor3"]
CONSTRAINT_RULES = ["const_set1", "copy_left", "xor_sides", "and_sides", "majority", "xor_all"]
ORBITS = ["uniform", "single", "two", "three", "sparse", "alternating"]
FAMILY_INDEX = {"ca": 1, "async": 2, "constraint": 3, "ca_reversible": 4, "async_swap": 5}
CA_N, CA_T = 16, 8
ASYNC_N, ASYNC_STEPS = 16, 96

PERIOD2_CONFIGS = [(4, 14), (5, 12), (6, 11), (4, 16), (5, 14), (6, 13)]
PERIOD2_SEEDS = [98101, 98102, 98103, 98104, 98105, 98106]
DUP_DEPTHS = [5, 5, 6, 7]
DUP_SEEDS = [98111, 98112, 98113, 98114]
NOISE_CONFIGS = [
    (48, 0.06), (64, 0.08), (96, 0.10), (48, 0.10), (64, 0.06), (96, 0.08),
    (64, 0.10), (96, 0.06), (48, 0.08), (96, 0.10), (64, 0.08), (48, 0.06),
]
NOISE_SEEDS = list(range(98201, 98213))

LABEL_SHUFFLE_SEED = 441004


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def structured_seed(master: int, family: str, rule_idx: int, orbit: str) -> int:
    return (master * 100000 + FAMILY_INDEX[family] * 1000 + rule_idx * 10 +
            ORBITS.index(orbit))


def build_structured_spec() -> list:
    spec = []
    for rep, master in enumerate(STRUCTURED_MASTER_SEEDS):
        for ridx, rule in enumerate(CA_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"ca-r{rule}-{orbit}-rep{rep}",
                    "generator": "ca", "family": "ca", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "ca", ridx, orbit),
                               "orbit": orbit, "N": CA_N, "T": CA_T},
                })
        for ridx, rule in enumerate(ASYNC_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"async-{rule}-{orbit}-rep{rep}",
                    "generator": "async", "family": "async_rewrite", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "async", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for ridx, rule in enumerate(CONSTRAINT_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"constraint-{rule}-{orbit}-rep{rep}",
                    "generator": "constraint", "family": "constraint_network", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "constraint", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for orbit in ORBITS:
            spec.append({
                "example_id": f"revpairs-{orbit}-rep{rep}",
                "generator": "ca_reversible", "family": "ca_reversible", "replicate": rep,
                "params": {"seed": structured_seed(master, "ca_reversible", 0, orbit),
                           "orbit": orbit, "N": CA_N, "T": CA_T},
            })
            spec.append({
                "example_id": f"asyncswap-{orbit}-rep{rep}",
                "generator": "async_swap", "family": "async_swap", "replicate": rep,
                "params": {"seed": structured_seed(master, "async_swap", 0, orbit),
                           "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
            })
    return spec


def build_control_spec() -> list:
    spec = []
    for i, ((N, layers), seed) in enumerate(zip(PERIOD2_CONFIGS, PERIOD2_SEEDS)):
        spec.append({"example_id": f"control-period2-{i}", "generator": "period2",
                     "family": "control_period2", "replicate": 0,
                     "params": {"seed": seed, "N": N, "layers": layers}})
    for i, (depth, seed) in enumerate(zip(DUP_DEPTHS, DUP_SEEDS)):
        spec.append({"example_id": f"control-duplication-{i}", "generator": "duplication",
                     "family": "control_duplication", "replicate": 0,
                     "params": {"seed": seed, "depth": depth}})
    for i, ((n, p), seed) in enumerate(zip(NOISE_CONFIGS, NOISE_SEEDS)):
        spec.append({"example_id": f"control-noise-{i}", "generator": "noise",
                     "family": "control_noise", "replicate": 0,
                     "params": {"seed": seed, "n": n, "edge_prob": p}})
    return spec


def generate_item(item: dict, unordered: bool = True):
    g = item["generator"]
    params = dict(item["params"])
    params["unordered"] = unordered
    if g == "ca":
        return generator.generate_ca(**params)
    if g == "async":
        return generator.generate_async(**params)
    if g == "constraint":
        return generator.generate_constraint(**params)
    if g == "ca_reversible":
        return generator.generate_reversible_pairs(**params)
    if g == "async_swap":
        return generator.generate_async_swap(**params)
    if g == "period2":
        return generator.generate_period2(**params)
    if g == "duplication":
        return generator.generate_duplication(**params)
    if g == "noise":
        return generator.generate_noise(**params)
    raise ValueError(g)


def permute_public_ids(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    n = len(public["events"])
    perm = list(range(n))
    rng.shuffle(perm)
    events = [{"id": perm[e["id"]], "label": e["label"],
               "preds": [perm[p] for p in e["preds"]]} for e in public["events"]]
    events.sort(key=lambda e: e["id"])
    return {"format": public["format"], "events": events}


def shuffle_event_order(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    events = [dict(e, preds=list(e["preds"])) for e in public["events"]]
    rng.shuffle(events)
    return {"format": public["format"], "events": events}


def shuffle_preds_order(public: dict, seed: int) -> dict:
    """Independently reshuffle each event's anonymous predecessor list."""
    rng = random.Random(seed)
    events = []
    for e in public["events"]:
        ps = list(e["preds"])
        rng.shuffle(ps)
        events.append({"id": e["id"], "label": e["label"], "preds": ps})
    return {"format": public["format"], "events": events}


def shuffled_labels(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    labels = [e["label"] for e in public["events"]]
    rng.shuffle(labels)
    events = [{"id": e["id"], "label": labels[e["id"]], "preds": list(e["preds"])}
              for e in public["events"]]
    return {"format": public["format"], "events": events}


def legacy_summary() -> dict:
    out = {"note": "Retained for historical honesty; R4 does not re-score L5 or R2 data."}
    for name, path in (("L5", L5_RESULTS_PATH), ("R2", R2_RESULTS_PATH)):
        if not path.exists():
            out[name] = {"available": False}
            continue
        data = json.loads(path.read_text())
        entry = {"available": True, "source_path": str(path.relative_to(HERE.parents[3])),
                 "source_sha256": sha256_file(path),
                 "preregistration_sha256": data.get("preregistration", {}).get("sha256")}
        m = data.get("metrics", {})
        if name == "L5":
            entry["preregistered_effective_arity_accuracy_overall"] = (
                m.get("targets", {}).get("effective_arity", {}).get("accuracy"))
            entry["preregistered_effective_arity_accuracy_structured"] = (
                m.get("structured_families", {}).get("effective_arity_accuracy"))
            entry["preregistered_miss"] = "structured arity >= 0.65 predicted; observed 0.5132"
        else:
            loc = m.get("localized_orbit_analysis", {})
            entry["localized_arity_accuracy"] = loc.get("targets", {}).get(
                "effective_arity", {}).get("accuracy")
            entry["identifiability_split"] = {
                k: v.get("effective_arity", {}).get("accuracy")
                for k, v in loc.get("identifiability_split", {}).items()}
            entry["reversed_arrow_accuracy"] = m.get("reversed_presentation", {}).get(
                "arrow", {}).get("accuracy")
            entry["preregistered_misses"] = [
                "underdetermined arity 0.6121 vs <=0.50",
                "uniform arity 0.2105 vs <=0.20",
                "ca_reversible ambiguous rate 25% vs >=70%",
                "reversed arrow 0.5714 vs >=0.70",
                "label-shuffle object 0.7851 vs <=0.65",
            ]
        out[name] = entry
    return out


def main():
    if not PREREG_PATH.exists():
        raise SystemExit("PREREGISTRATION.md missing")
    prereg_sha = sha256_file(PREREG_PATH)

    structured_spec = build_structured_spec()
    control_spec = build_control_spec()

    rule_tokens = generator.known_rule_tokens()
    forbidden_text_tokens = sorted(set(list(generator.FORBIDDEN_PUBLIC_KEYS) + rule_tokens))

    main_examples, main_predictions = [], []
    ref_examples, ref_predictions = [], []
    blinding_violations, text_leaks = [], []
    id_mismatches, order_mismatches, preds_order_mismatches = [], [], []
    shuffle_pairs = []
    public_format_counts = {}

    def _checks(item, public, truth, obs, record_all=True):
        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append(item["example_id"])
        public_format_counts[public["format"]] = public_format_counts.get(public["format"], 0) + 1
        txt = json.dumps(public, sort_keys=True)
        for tok in forbidden_text_tokens:
            if tok in txt:
                text_leaks.append({"example_id": item["example_id"], "token": tok})
        seed_base = zlib.crc32(item["example_id"].encode("utf-8")) & 0xFFFFFFFF
        perm_obs = observer.observe(permute_public_ids(public, seed_base ^ 0xABCDEF))
        if perm_obs["predictions"] != obs["predictions"]:
            id_mismatches.append({"example_id": item["example_id"]})
        order_obs = observer.observe(shuffle_event_order(public, seed_base ^ 0x123456))
        if order_obs["predictions"] != obs["predictions"]:
            order_mismatches.append({"example_id": item["example_id"]})
        preds_obs = observer.observe(shuffle_preds_order(public, seed_base ^ 0x654321))
        if preds_obs["predictions"] != obs["predictions"]:
            preds_order_mismatches.append({"example_id": item["example_id"]})

    # ---------------- main noports block ----------------
    for item in structured_spec + control_spec:
        public, truth = generate_item(item, unordered=True)
        truth = dict(truth)
        truth["replicate"] = item.get("replicate")
        obs = observer.observe(public)
        _checks(item, public, truth, obs)
        if (truth["family"] in evaluator.CORE_FAMILIES and truth.get("localized")):
            seed_base = zlib.crc32(item["example_id"].encode("utf-8")) & 0xFFFFFFFF
            sh_obs = observer.observe(shuffled_labels(public, LABEL_SHUFFLE_SEED + seed_base % 100000))
            shuffle_pairs.append({"example_id": item["example_id"], "truth": truth,
                                  "shuffled_predictions": sh_obs["predictions"]})
        main_predictions.append({"example_id": item["example_id"], "features": obs["features"],
                                 "predictions": obs["predictions"]})
        main_examples.append({"example_id": item["example_id"], "truth": truth})

    # ---------------- ordered reference block ----------------
    for item in structured_spec:
        public, truth = generate_item(item, unordered=False)
        truth = dict(truth)
        truth["replicate"] = item.get("replicate")
        # Reference block is scored against the R2 ordered-port role-aware arrow truth
        truth["arrow_ordered_port_target"] = truth["arrow_ordered"]
        truth_ref = dict(truth)
        truth_ref["arrow"] = truth["arrow_ordered"]
        obs = observer_ordered.observe(public)
        # blinding checks also run on ordered reference public
        seed_base = zlib.crc32(("ref-" + item["example_id"]).encode("utf-8")) & 0xFFFFFFFF
        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append("ref-" + item["example_id"])
        order_obs = observer_ordered.observe(shuffle_event_order(public, seed_base ^ 0x123456))
        if order_obs["predictions"] != obs["predictions"]:
            order_mismatches.append({"example_id": "ref-" + item["example_id"]})
        id_obs = observer_ordered.observe(permute_public_ids(public, seed_base ^ 0xABCDEF))
        if id_obs["predictions"] != obs["predictions"]:
            id_mismatches.append({"example_id": "ref-" + item["example_id"]})
        ref_predictions.append({"example_id": item["example_id"], "features": obs["features"],
                                "predictions": obs["predictions"]})
        ref_examples.append({"example_id": item["example_id"], "truth": truth_ref})

    main_metrics = evaluator.evaluate(main_examples, main_predictions,
                                      block_name="noports_main")
    ref_metrics = evaluator.evaluate(ref_examples, ref_predictions,
                                     block_name="ordered_reference")

    # label-shuffle diagnostic (main noports, localized core)
    if shuffle_pairs:
        sh_truth_arity = [str(r["truth"]["effective_arity"]) for r in shuffle_pairs]
        sh_pred_arity = [evaluator._norm_arity(r["shuffled_predictions"]["effective_arity"])
                         for r in shuffle_pairs]
        sh_truth_obj = [bool(r["truth"]["object_present"]) for r in shuffle_pairs]
        sh_pred_obj = [bool(r["shuffled_predictions"]["object_present"]) for r in shuffle_pairs]
        sh_truth_dim = [r["truth"]["dimension"] for r in shuffle_pairs]
        sh_pred_dim = [r["shuffled_predictions"]["dimension"] for r in shuffle_pairs]
        sh_truth_arrow = [r["truth"]["arrow"] for r in shuffle_pairs]
        sh_pred_arrow = [r["shuffled_predictions"]["arrow"] for r in shuffle_pairs]
        label_shuffle = {
            "n": len(shuffle_pairs),
            "definition": "main noports localized core examples with event labels randomly permuted (fixed seed); same graph/ids/unordered preds",
            "effective_arity_accuracy": round(evaluator._accuracy(sh_truth_arity, sh_pred_arity), 4),
            "object_present_accuracy": round(evaluator._accuracy(
                [str(int(x)) for x in sh_truth_obj], [str(int(x)) for x in sh_pred_obj]), 4),
            "dimension_accuracy": round(evaluator._accuracy(sh_truth_dim, sh_pred_dim), 4),
            "arrow_accuracy": round(evaluator._accuracy(sh_truth_arrow, sh_pred_arrow), 4),
        }
    else:
        label_shuffle = {"n": 0}

    # comparison between main noports and ordered reference on the 504 structured examples
    main_by_id = {p["example_id"]: p for p in main_predictions}
    ref_by_id = {p["example_id"]: p for p in ref_predictions}
    structured_ids = [i["example_id"] for i in structured_spec]
    obj_agree = sum(1 for eid in structured_ids
                    if bool(main_by_id[eid]["predictions"]["object_present"]) ==
                    bool(ref_by_id[eid]["predictions"]["object_present"]))
    arity_agree = sum(1 for eid in structured_ids
                      if evaluator._norm_arity(main_by_id[eid]["predictions"]["effective_arity"]) ==
                      evaluator._norm_arity(ref_by_id[eid]["predictions"]["effective_arity"]))
    dim_agree = sum(1 for eid in structured_ids
                    if main_by_id[eid]["predictions"]["dimension"] ==
                    ref_by_id[eid]["predictions"]["dimension"])
    arrow_agree = sum(1 for eid in structured_ids
                      if main_by_id[eid]["predictions"]["arrow"] ==
                      ref_by_id[eid]["predictions"]["arrow"])
    # truth transition for ordered reference arrow -> unordered arrow on structured
    truth_by_id = {e["example_id"]: e["truth"] for e in main_examples}
    trans = {}
    for eid in structured_ids:
        t = truth_by_id[eid]
        key = f"{t.get('arrow_ordered')}->{t.get('arrow')}"
        trans[key] = trans.get(key, 0) + 1
    comparison = {
        "n_structured": len(structured_ids),
        "object_prediction_agreement": round(obj_agree / len(structured_ids), 4),
        "arity_prediction_agreement": round(arity_agree / len(structured_ids), 4),
        "dimension_prediction_agreement": round(dim_agree / len(structured_ids), 4),
        "arrow_prediction_agreement": round(arrow_agree / len(structured_ids), 4),
        "ordered_arrow_truth_to_unordered_arrow_truth_all_structured": trans,
        "ordered_reference_targets": {
            t: ref_metrics["targets"][t]["accuracy"] for t in evaluator.TARGETS},
    }

    results = {
        "experiment": "R4_wave4_blinded_reconstruction_noports",
        "preregistration": {"path": "PREREGISTRATION.md", "sha256": prereg_sha,
                            "frozen_before_evaluation": True},
        "blinding_checks": {
            "public_format_counts": public_format_counts,
            "forbidden_metadata_violations": blinding_violations,
            "forbidden_text_leaks": text_leaks,
            "forbidden_text_tokens_scanned": forbidden_text_tokens,
            "id_permutation_invariance": {
                "n_checked": len(structured_spec) + len(control_spec) + len(structured_spec),
                "mismatches": id_mismatches,
                "invariance_rate": round(1 - len(id_mismatches) / (
                    len(structured_spec) + len(control_spec) + len(structured_spec)), 4),
            },
            "event_order_invariance": {
                "n_checked": len(structured_spec) + len(control_spec) + len(structured_spec),
                "mismatches": order_mismatches,
                "invariance_rate": round(1 - len(order_mismatches) / (
                    len(structured_spec) + len(control_spec) + len(structured_spec)), 4),
            },
            "preds_order_invariance_main_noports": {
                "n_checked": len(structured_spec) + len(control_spec),
                "mismatches": preds_order_mismatches,
                "invariance_rate": round(1 - len(preds_order_mismatches) / (
                    len(structured_spec) + len(control_spec)), 4),
            },
            "label_shuffle_diagnostic": label_shuffle,
            "observer_input_main": "serialized public v2 fabric only (format, event id, label, anonymous unordered preds)",
            "observer_input_reference": "serialized v2 fabric with ordered preds, frozen R2 ordered observer",
            "evaluator_input": "predictions and truth dicts only",
        },
        "dataset_spec": {
            "n_examples_main_noports": len(main_examples),
            "n_examples_structured_noports": len(structured_spec),
            "n_examples_controls_noports": len(control_spec),
            "n_examples_ordered_reference": len(ref_examples),
            "structured_master_seeds": STRUCTURED_MASTER_SEEDS,
            "ca_rules": CA_RULES,
            "async_rules": ASYNC_RULES,
            "constraint_rules": CONSTRAINT_RULES,
            "orbits": ORBITS,
            "ca_N_T": [CA_N, CA_T],
            "async_N_steps": [ASYNC_N, ASYNC_STEPS],
            "period2_configs": PERIOD2_CONFIGS,
            "period2_seeds": PERIOD2_SEEDS,
            "duplication_depths": DUP_DEPTHS,
            "duplication_seeds": DUP_SEEDS,
            "noise_configs": NOISE_CONFIGS,
            "noise_seeds": NOISE_SEEDS,
            "seed_derivation": "master*100000 + family_index*1000 + rule_index*10 + orbit_index",
            "held_out_relative_to_L5_R2": "all seeds >= 98001; disjoint from R2 (96xxx/97xxx) and L5 (91xxx-93xxx)",
        },
        "metrics_noports_main": main_metrics,
        "metrics_ordered_reference": ref_metrics,
        "comparison": comparison,
        "legacy_audit": legacy_summary(),
        "environment": {"python": sys.version.split()[0], "platform": os.name},
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")

    print(f"wrote {RESULTS_PATH}")
    print(f"main noports n={len(main_examples)} (structured {len(structured_spec)}, controls {len(control_spec)}); "
          f"ordered reference n={len(ref_examples)}; prereg_sha256={prereg_sha[:16]}...")
    for label, m in (("noports", main_metrics), ("ordered_ref", ref_metrics)):
        print(f"--- {label} ---")
        for t, v in m["targets"].items():
            print(f"  overall {t}: acc={v['accuracy']} wilson={v['wilson_95ci']}")
        loc = m["localized_core_analysis"]
        print("  localized core n=", loc["n"])
        for t, v in loc["targets"].items():
            print(f"    {t}: acc={v['accuracy']} wilson={v['wilson_95ci']}")
        print("    sym_identifiable:", loc["symmetric_identifiable"]["n"],
              loc["symmetric_identifiable"]["accuracy"])
        print("    positional_inconsistent:",
              loc["positional_inconsistent_boundary"]["n"],
              loc["positional_inconsistent_boundary"]["effective_arity"]["accuracy"],
              "unresolved=", loc["positional_inconsistent_boundary"]["unresolved_rate"])
    print("blinding: forbidden=", len(blinding_violations), "text_leaks=", len(text_leaks),
          "id_mismatch=", len(id_mismatches), "order_mismatch=", len(order_mismatches),
          "preds_order_mismatch=", len(preds_order_mismatches))
    print("label_shuffle:", json.dumps(label_shuffle, sort_keys=True))
    print("comparison:", json.dumps(comparison, sort_keys=True))
    print("arrow_encoding_diagnostics:",
          json.dumps(main_metrics["arrow_encoding_diagnostics"], sort_keys=True))
    print("encoding_nonidentifiability:",
          json.dumps(main_metrics["encoding_nonidentifiability"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
