"""Run the frozen Wave-3 R2 blinded reconstruction experiment.

Usage (from anywhere):
    python3 experiments/computation_as_spacetime/wave3/R2_blinded/run_experiment.py

The dataset, seeds, observer and decision rules are frozen in
PREREGISTRATION.md.  The script generates public fabrics, checks metadata
blinding, calls the public observer on serialized public fabrics only, then
hands predictions and ground truth separately to the evaluator.  Results are
written to results.json next to this file.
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

PREREG_PATH = HERE / "PREREGISTRATION.md"
RESULTS_PATH = HERE / "results.json"
L5_RESULTS_PATH = HERE.parents[1] / "wave2" / "L5_blinded" / "results.json"

# --- frozen dataset specification (see PREREGISTRATION.md) -----------------
STRUCTURED_MASTER_SEEDS = [97001, 97002, 97003, 97004]
CA_RULES = [0, 204, 170, 90, 60, 150, 110]
ASYNC_RULES = ["set1", "toggle", "xor_pair", "and_pair", "maj3", "xor3"]
CONSTRAINT_RULES = ["const_set1", "copy_left", "xor_sides", "and_sides", "majority", "xor_all"]
ORBITS = ["uniform", "single", "two", "sparse"]
FAMILY_INDEX = {"ca": 1, "async": 2, "constraint": 3,
                "ca_reversible": 4, "async_swap": 5, "reversed": 6}
CA_N, CA_T = 12, 7
ASYNC_N, ASYNC_STEPS = 12, 64
REVERSED_ORBITS = ["single", "sparse"]
REVERSED_REPS = 2

PERIOD2_CONFIGS = [(4, 14), (5, 12), (6, 11), (4, 16)]
PERIOD2_SEEDS = [97011, 97012, 97013, 97014]
DUP_DEPTHS = [5, 5, 6, 7]
DUP_SEEDS = [97021, 97022, 97023, 97024]
NOISE_CONFIGS = [
    (48, 0.06), (64, 0.08), (64, 0.10), (96, 0.06),
    (48, 0.10), (96, 0.08), (64, 0.06), (96, 0.10),
    (64, 0.08), (96, 0.06), (48, 0.10), (96, 0.08),
]
NOISE_SEEDS = list(range(96001, 96013))

LABEL_SHUFFLE_SEED = 441001


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def structured_seed(master: int, family: str, rule_idx: int, orbit: str) -> int:
    return (master * 100000 + FAMILY_INDEX[family] * 1000 + rule_idx * 10 +
            ORBITS.index(orbit))


def build_spec() -> list:
    spec = []
    for rep, master in enumerate(STRUCTURED_MASTER_SEEDS):
        for ridx, rule in enumerate(CA_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"ca-r{rule}-{orbit}-rep{rep}",
                    "generator": "ca", "block": "core", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "ca", ridx, orbit),
                               "orbit": orbit, "N": CA_N, "T": CA_T},
                })
        for ridx, rule in enumerate(ASYNC_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"async-{rule}-{orbit}-rep{rep}",
                    "generator": "async", "block": "core", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "async", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for ridx, rule in enumerate(CONSTRAINT_RULES):
            for orbit in ORBITS:
                spec.append({
                    "example_id": f"constraint-{rule}-{orbit}-rep{rep}",
                    "generator": "constraint", "block": "core", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "constraint", ridx, orbit),
                               "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
                })
        for orbit in ORBITS:
            spec.append({
                "example_id": f"revpairs-{orbit}-rep{rep}",
                "generator": "ca_reversible", "block": "async_reversing", "replicate": rep,
                "params": {"seed": structured_seed(master, "ca_reversible", 0, orbit),
                           "orbit": orbit, "N": CA_N, "T": CA_T},
            })
            spec.append({
                "example_id": f"asyncswap-{orbit}-rep{rep}",
                "generator": "async_swap", "block": "async_reversing", "replicate": rep,
                "params": {"seed": structured_seed(master, "async_swap", 0, orbit),
                           "orbit": orbit, "N": ASYNC_N, "steps": ASYNC_STEPS},
            })
    for rep, master in enumerate(STRUCTURED_MASTER_SEEDS[:REVERSED_REPS]):
        for ridx, rule in enumerate(CA_RULES):
            for orbit in REVERSED_ORBITS:
                spec.append({
                    "example_id": f"reversed-r{rule}-{orbit}-rep{rep}",
                    "generator": "reversed", "block": "reversed", "replicate": rep,
                    "params": {"rule": rule, "seed": structured_seed(master, "reversed", ridx, orbit),
                               "orbit": orbit, "N": CA_N, "T": CA_T},
                })

    for i, ((N, layers), seed) in enumerate(zip(PERIOD2_CONFIGS, PERIOD2_SEEDS)):
        spec.append({
            "example_id": f"control-period2-{i}", "generator": "period2",
            "block": "control", "replicate": 0,
            "params": {"seed": seed, "N": N, "layers": layers},
        })
    for i, (depth, seed) in enumerate(zip(DUP_DEPTHS, DUP_SEEDS)):
        spec.append({
            "example_id": f"control-duplication-{i}", "generator": "duplication",
            "block": "control", "replicate": 0,
            "params": {"seed": seed, "depth": depth},
        })
    for i, ((n, p), seed) in enumerate(zip(NOISE_CONFIGS, NOISE_SEEDS)):
        spec.append({
            "example_id": f"control-noise-{i}", "generator": "noise",
            "block": "control", "replicate": 0,
            "params": {"seed": seed, "n": n, "edge_prob": p},
        })
    return spec


def generate_item(item: dict):
    g = item["generator"]
    params = dict(item["params"])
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
    if g == "reversed":
        return generator.generate_reversed_presentation(**params)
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
    rng.shuffle(perm)  # new_id = perm[old_id]
    events = []
    for e in public["events"]:
        events.append({"id": perm[e["id"]], "label": e["label"],
                       "preds": [perm[p] for p in e["preds"]]})
    events.sort(key=lambda e: e["id"])
    return {"format": public["format"], "events": events}


def shuffle_event_order(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    events = [dict(e, preds=list(e["preds"])) for e in public["events"]]
    rng.shuffle(events)
    return {"format": public["format"], "events": events}


def shuffled_labels(public: dict, seed: int) -> dict:
    rng = random.Random(seed)
    labels = [e["label"] for e in public["events"]]
    rng.shuffle(labels)
    events = [{"id": e["id"], "label": labels[e["id"]], "preds": list(e["preds"])}
              for e in public["events"]]
    return {"format": public["format"], "events": events}


def legacy_l5_summary() -> dict:
    if not L5_RESULTS_PATH.exists():
        return {"available": False}
    data = json.loads(L5_RESULTS_PATH.read_text())
    m = data.get("metrics", {})
    post = data.get("post_hoc_diagnostics", {})
    return {
        "available": True,
        "source_path": str(L5_RESULTS_PATH.relative_to(HERE.parents[3])),
        "source_sha256": sha256_file(L5_RESULTS_PATH),
        "preregistration_sha256": data.get("preregistration", {}).get("sha256"),
        "preregistered_effective_arity_accuracy_overall": m.get("targets", {}).get("effective_arity", {}).get("accuracy"),
        "preregistered_effective_arity_accuracy_structured": m.get("structured_families", {}).get("effective_arity_accuracy"),
        "preregistered_effective_arity_structured_band": ">= 0.65 (MISSED in L5)",
        "post_hoc_localized_diagnostic": post.get("structured_arity_accuracy_by_initial_condition", {}),
        "post_hoc_status": "exploratory, added after L5 evaluation; NOT promoted to a Wave-3 primary result",
        "other_preregistered_metrics": {
            "object_present_accuracy": m.get("targets", {}).get("object_present", {}).get("accuracy"),
            "object_present_balanced_accuracy": m.get("targets", {}).get("object_present", {}).get("balanced_accuracy"),
            "dimension_accuracy": m.get("targets", {}).get("dimension", {}).get("accuracy"),
            "arrow_accuracy": m.get("targets", {}).get("arrow", {}).get("accuracy"),
        },
        "note": "Retained for historical honesty; R2 does not re-score L5 data or treat the exploratory localized number as a preregistered estimate.",
    }


def main():
    if not PREREG_PATH.exists():
        raise SystemExit("PREREGISTRATION.md missing")
    prereg_sha = sha256_file(PREREG_PATH)
    spec = build_spec()

    examples = []
    predictions = []
    blinding_violations = []
    text_leaks = []
    id_invariance_mismatches = []
    event_order_mismatches = []
    public_format_counts = {}
    rule_tokens = generator.known_rule_tokens()
    forbidden_text_tokens = sorted(set(list(generator.FORBIDDEN_PUBLIC_KEYS) + rule_tokens))
    shuffle_pairs = []  # (example_id, truth, shuffled obs)

    for item in spec:
        public, truth = generate_item(item)
        truth = dict(truth)
        truth["replicate"] = item.get("replicate")
        truth["block"] = item.get("block")
        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append(item["example_id"])
        public_format_counts[public["format"]] = public_format_counts.get(public["format"], 0) + 1

        txt = json.dumps(public, sort_keys=True)
        for tok in forbidden_text_tokens:
            if tok in txt:
                text_leaks.append({"example_id": item["example_id"], "token": tok})

        obs = observer.observe(public)
        pred = {
            "example_id": item["example_id"],
            "features": obs["features"],
            "predictions": obs["predictions"],
        }

        # reversing-presentation diagnostic: observer prediction on the original
        # (unreversed) CA fabric generated from the same seed/params
        if item["generator"] == "reversed":
            p = item["params"]
            orig_public, _orig_truth = generator.generate_ca(
                p["rule"], p["seed"], p["orbit"], p["N"], p["T"])
            pred["original_arrow_prediction"] = observer.observe(orig_public)["predictions"]["arrow"]

        # metadata-leak checks: id permutation and event-list order
        seed_base = zlib.crc32(item["example_id"].encode("utf-8")) & 0xFFFFFFFF
        perm_public = permute_public_ids(public, seed_base ^ 0xABCDEF)
        perm_obs = observer.observe(perm_public)
        if perm_obs["predictions"] != obs["predictions"]:
            id_invariance_mismatches.append({
                "example_id": item["example_id"],
                "base": obs["predictions"], "permuted": perm_obs["predictions"],
            })
        order_public = shuffle_event_order(public, seed_base ^ 0x123456)
        order_obs = observer.observe(order_public)
        if order_obs["predictions"] != obs["predictions"]:
            event_order_mismatches.append({
                "example_id": item["example_id"],
                "base": obs["predictions"], "reordered": order_obs["predictions"],
            })

        # label-shuffle sanity for core localized examples
        if truth["family"] in ("ca", "async_rewrite", "constraint_network") and truth.get("localized"):
            sh_public = shuffled_labels(public, LABEL_SHUFFLE_SEED + seed_base % 100000)
            sh_obs = observer.observe(sh_public)
            shuffle_pairs.append({
                "example_id": item["example_id"],
                "truth": truth,
                "shuffled_predictions": sh_obs["predictions"],
            })

        predictions.append(pred)
        examples.append({"example_id": item["example_id"], "truth": truth})

    metrics = evaluator.evaluate(examples, predictions)

    # label-shuffle diagnostic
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
            "definition": "core structured localized examples with event labels randomly permuted across events (fixed seed); same graph and ids",
            "effective_arity_accuracy": round(evaluator._accuracy(sh_truth_arity, sh_pred_arity), 4),
            "object_present_accuracy": round(evaluator._accuracy(
                [str(int(x)) for x in sh_truth_obj], [str(int(x)) for x in sh_pred_obj]), 4),
            "dimension_accuracy": round(evaluator._accuracy(sh_truth_dim, sh_pred_dim), 4),
            "arrow_accuracy": round(evaluator._accuracy(sh_truth_arrow, sh_pred_arrow), 4),
            "object_balanced_accuracy": round(evaluator._balanced_accuracy_binary(sh_truth_obj, sh_pred_obj), 4),
        }
    else:
        label_shuffle = {"n": 0}

    # Exploratory post-hoc diagnostics, added AFTER the preregistered
    # evaluation to locate the misses.  Primary metrics above are unchanged;
    # nothing in this block is promoted to a preregistered result.
    core_local_recs = [
        r for r in metrics["per_example"]
        if r["family"] in ("ca", "async_rewrite", "constraint_network")
        and r["orbit"] != "uniform"
    ]
    direction_classes = {}
    for r in core_local_recs:
        cons = r["orbit_consistency"]["consistent_rule_arities"]
        ar = int(r["truth"]["effective_arity"])
        if cons == [ar]:
            cls = "exact"
        elif min(cons) < ar:
            cls = "downward_collapse"
        elif min(cons) == ar:
            cls = "upward_extension_only"
        else:
            cls = "other"
        d = direction_classes.setdefault(cls, {"n": 0, "correct": 0})
        d["n"] += 1
        d["correct"] += int(evaluator._norm_arity(r["pred"]["effective_arity"]) == str(ar))
    for v in direction_classes.values():
        v["accuracy"] = round(v["correct"] / v["n"], 4) if v["n"] else None

    revpairs_arrow_by_orbit = {}
    for r in metrics["per_example"]:
        if r["family"] in ("ca_reversible", "async_swap"):
            key = f"{r['family']}:{r['orbit']}"
            d = revpairs_arrow_by_orbit.setdefault(key, {
                "n": 0, "truth_arrow": {}, "pred_arrow": {}})
            d["n"] += 1
            ta = str(r["truth"]["arrow"])
            pa = str(r["pred"]["arrow"])
            d["truth_arrow"][ta] = d["truth_arrow"].get(ta, 0) + 1
            d["pred_arrow"][pa] = d["pred_arrow"].get(pa, 0) + 1

    rev_transition = {}
    for ex in examples:
        t = ex["truth"]
        if t["family"] == "reversed_presentation":
            key = f"{t.get('original_arrow')}->{t.get('arrow')}"
            rev_transition[key] = rev_transition.get(key, 0) + 1

    sh_obj_counts = {}
    for r in shuffle_pairs:
        key = str(bool(r["truth"]["object_present"]))
        sh_obj_counts[key] = sh_obj_counts.get(key, 0) + 1
    sh_obj_majority_acc = (max(sh_obj_counts.values()) / sum(sh_obj_counts.values())
                           if sh_obj_counts else None)

    post_hoc_diagnostics = {
        "note": "Exploratory, added after the preregistered R2 evaluation to diagnose misses; primary metrics and preregistered bands are unchanged and this block is not promoted.",
        "localized_arity_underdetermination_direction": {
            "definition": "classify localized core examples by consistent_rule_arities vs rule-level arity; exact = {rule_arity}; downward_collapse = some consistent arity < rule_arity; upward_extension_only = min consistent == rule_arity but extra higher arities also consistent",
            "classes": direction_classes,
            "interpretation": "The preregistered <=0.50 band on the pooled underdetermined set missed because that set mixed downward collapses (observer cannot recover rule arity) with upward-only extensions (minimal-arity estimator still returns rule arity)."
        },
        "reversible_pairs_arrow_by_orbit": revpairs_arrow_by_orbit,
        "reversed_presentation_truth_transition": rev_transition,
        "label_shuffle_object_prevalence_confound": {
            "label_shuffle_object_accuracy": label_shuffle.get("object_present_accuracy"),
            "localized_object_truth_counts": sh_obj_counts,
            "majority_class_object_accuracy_on_same_examples": round(sh_obj_majority_acc, 4) if sh_obj_majority_acc is not None else None,
            "interpretation": "Label shuffling preserves each example's binary label count, and the generator's object ground truth is partly determined by non-background fraction; thus the label-shuffle object score is prevalence-confounded (and inflated relative to the arity shuffle score). It is reported as a preregistered miss, not evidence that objects survive label destruction."
        }
    }

    results = {
        "experiment": "R2_wave3_blinded_reconstruction",
        "preregistration": {
            "path": "PREREGISTRATION.md",
            "sha256": prereg_sha,
            "frozen_before_evaluation": True,
        },
        "blinding_checks": {
            "public_format_counts": public_format_counts,
            "forbidden_metadata_violations": blinding_violations,
            "forbidden_text_leaks": text_leaks,
            "forbidden_text_tokens_scanned": forbidden_text_tokens,
            "id_permutation_invariance": {
                "n_checked": len(spec),
                "mismatches": id_invariance_mismatches,
                "invariance_rate": round(1 - len(id_invariance_mismatches) / len(spec), 4),
            },
            "event_order_invariance": {
                "n_checked": len(spec),
                "mismatches": event_order_mismatches,
                "invariance_rate": round(1 - len(event_order_mismatches) / len(spec), 4),
            },
            "label_shuffle_diagnostic": label_shuffle,
            "observer_input": "serialized public fabric only (format, event id, label, ordered preds)",
            "evaluator_input": "predictions and truth dicts only",
        },
        "dataset_spec": {
            "n_examples_total": len(spec),
            "n_examples_main": sum(1 for i in spec if i["block"] != "reversed"),
            "n_examples_reversed": sum(1 for i in spec if i["block"] == "reversed"),
            "structured_master_seeds": STRUCTURED_MASTER_SEEDS,
            "ca_rules": CA_RULES,
            "async_rules": ASYNC_RULES,
            "constraint_rules": CONSTRAINT_RULES,
            "orbits": ORBITS,
            "reversed_orbits": REVERSED_ORBITS,
            "reversed_reps": REVERSED_REPS,
            "ca_N_T": [CA_N, CA_T],
            "async_N_steps": [ASYNC_N, ASYNC_STEPS],
            "period2_configs": PERIOD2_CONFIGS,
            "period2_seeds": PERIOD2_SEEDS,
            "duplication_depths": DUP_DEPTHS,
            "duplication_seeds": DUP_SEEDS,
            "noise_configs": NOISE_CONFIGS,
            "noise_seeds": NOISE_SEEDS,
            "seed_derivation": "master*100000 + family_index*1000 + rule_index*10 + orbit_index",
            "held_out_relative_to_L5": "all seeds >= 96001 and structured seeds 97001-97004, disjoint from L5 seeds 91xxx/92xxx/93xxx",
            "counts_by_block": {
                b: sum(1 for i in spec if i["block"] == b)
                for b in sorted({i["block"] for i in spec})
            },
        },
        "metrics": metrics,
        "post_hoc_diagnostics": post_hoc_diagnostics,
        "legacy_l5_audit": legacy_l5_summary(),
        "environment": {
            "python": sys.version.split()[0],
            "platform": os.name,
        },
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")
    print(f"wrote {RESULTS_PATH}")
    print(f"n={len(spec)} main={results['dataset_spec']['n_examples_main']} "
          f"reversed={results['dataset_spec']['n_examples_reversed']} prereg_sha256={prereg_sha[:16]}...")
    for target, vals in metrics["targets"].items():
        print(f"overall {target}: accuracy={vals['accuracy']} wilson={vals['wilson_95ci']}")
    loc = metrics["localized_orbit_analysis"]
    print("localized core n=", loc["n"])
    for target, vals in loc["targets"].items():
        print(f"localized {target}: accuracy={vals['accuracy']} wilson={vals['wilson_95ci']}")
    for fam, entry in loc["by_family"].items():
        print(f"localized {fam}: arity={entry['effective_arity']['accuracy']} "
              f"object={entry['object_present']['accuracy']} "
              f"dim={entry['dimension']['accuracy']} arrow={entry['arrow']['accuracy']}")
    split = loc["identifiability_split"]
    print("identifiable:", {k: (split[k]["n"], split[k]["effective_arity"]["accuracy"]) for k in split})
    print("uniform arity:", metrics["uniform_orbit_diagnostic"]["effective_arity"]["accuracy"])
    print("controls:", json.dumps({k: metrics["negative_controls"][k] for k in
                                   ("n", "effective_arity_accuracy", "object_present_accuracy",
                                    "dimension_accuracy", "arrow_accuracy", "false_directional_calls",
                                    "false_object_positives", "false_arity_claims")}, sort_keys=True))
    print("new async/reversing:", json.dumps(metrics["new_async_reversing"]["by_family"], sort_keys=True))
    print("reversed:", json.dumps({k: v for k, v in metrics["reversed_presentation"].items() if k != "arrow"},
                                  sort_keys=True), "arrow_acc=", metrics["reversed_presentation"].get("arrow", {}).get("accuracy"))
    print("blinding: forbidden=", len(blinding_violations), "text_leaks=", len(text_leaks),
          "id_mismatch=", len(id_invariance_mismatches), "order_mismatch=", len(event_order_mismatches),
          "label_shuffle=", json.dumps(label_shuffle, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
