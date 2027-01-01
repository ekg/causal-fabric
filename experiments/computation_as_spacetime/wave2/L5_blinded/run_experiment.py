"""Run the frozen L5 blinded generation-reconstruction-evaluation experiment.

Usage (from anywhere):
    python3 experiments/computation_as_spacetime/wave2/L5_blinded/run_experiment.py

The dataset, seeds and decision rules are frozen in PREREGISTRATION.md.  The
script generates public fabrics, calls the public observer on each serialized
fabric only, then hands predictions and ground truth separately to the
evaluator.  Results are written to results.json next to this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import evaluator  # noqa: E402
import generator  # noqa: E402
import observer  # noqa: E402

PREREG_PATH = HERE / "PREREGISTRATION.md"
RESULTS_PATH = HERE / "results.json"

# --- frozen dataset specification (see PREREGISTRATION.md) -----------------
STRUCTURED_MASTER_SEEDS = [91001, 91002]
CA_RULES = [0, 204, 170, 90, 60, 150, 110]
ASYNC_RULES = ["set1", "toggle", "xor_pair", "and_pair", "maj3", "xor3"]
CONSTRAINT_RULES = ["const_set1", "copy_left", "xor_sides", "and_sides", "majority", "xor_all"]
PERIOD2_CONFIGS = [(3, 10), (4, 9), (5, 8), (4, 12)]
PERIOD2_SEEDS = [93001, 93002, 93003, 93004]
DUP_DEPTHS = [4, 5, 5, 6]
DUP_SEEDS = [93011, 93012, 93013, 93014]
NOISE_CONFIGS = [
    (32, 0.06), (48, 0.08), (48, 0.10), (64, 0.06),
    (32, 0.10), (64, 0.08), (48, 0.06), (64, 0.10),
]
NOISE_SEEDS = [92001, 92002, 92003, 92004, 92005, 92006, 92007, 92008]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_spec() -> list:
    """Return the frozen list of example constructors: dicts with metadata."""
    spec = []
    for rep, master in enumerate(STRUCTURED_MASTER_SEEDS):
        for ridx, rule in enumerate(CA_RULES):
            for localized in (False, True):
                seed = master * 100000 + 1 * 1000 + ridx * 10 + int(localized)
                spec.append({
                    "example_id": f"ca-r{rule}-{'loc' if localized else 'uni'}-rep{rep}",
                    "generator": "ca",
                    "params": {"rule": rule, "seed": seed, "localized": localized, "N": 8, "T": 5},
                })
        for ridx, rule in enumerate(ASYNC_RULES):
            for localized in (False, True):
                seed = master * 100000 + 2 * 1000 + ridx * 10 + int(localized)
                spec.append({
                    "example_id": f"async-{rule}-{'loc' if localized else 'uni'}-rep{rep}",
                    "generator": "async",
                    "params": {"rule": rule, "seed": seed, "localized": localized, "N": 8, "steps": 32},
                })
        for ridx, rule in enumerate(CONSTRAINT_RULES):
            for localized in (False, True):
                seed = master * 100000 + 3 * 1000 + ridx * 10 + int(localized)
                spec.append({
                    "example_id": f"constraint-{rule}-{'loc' if localized else 'uni'}-rep{rep}",
                    "generator": "constraint",
                    "params": {"rule": rule, "seed": seed, "localized": localized, "N": 8, "steps": 32},
                })

    for i, ((N, layers), seed) in enumerate(zip(PERIOD2_CONFIGS, PERIOD2_SEEDS)):
        spec.append({
            "example_id": f"control-period2-{i}",
            "generator": "period2",
            "params": {"seed": seed, "N": N, "layers": layers},
        })
    for i, (depth, seed) in enumerate(zip(DUP_DEPTHS, DUP_SEEDS)):
        spec.append({
            "example_id": f"control-duplication-{i}",
            "generator": "duplication",
            "params": {"seed": seed, "depth": depth},
        })
    for i, ((n, p), seed) in enumerate(zip(NOISE_CONFIGS, NOISE_SEEDS)):
        spec.append({
            "example_id": f"control-noise-{i}",
            "generator": "noise",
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
    if g == "period2":
        return generator.generate_period2(**params)
    if g == "duplication":
        return generator.generate_duplication(**params)
    if g == "noise":
        return generator.generate_noise(**params)
    raise ValueError(g)


def main():
    if not PREREG_PATH.exists():
        raise SystemExit("PREREGISTRATION.md missing")
    prereg_sha = sha256_file(PREREG_PATH)
    spec = build_spec()

    examples = []
    predictions = []
    blinding_violations = []
    public_format_counts = {}

    for item in spec:
        public, truth = generate_item(item)
        # --- blinding integrity check: public must contain only allowed fields
        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append(item["example_id"])
        public_format_counts[public["format"]] = public_format_counts.get(public["format"], 0) + 1

        # Observer sees ONLY the serialized public fabric.
        obs = observer.observe(public)
        predictions.append({
            "example_id": item["example_id"],
            "features": obs["features"],
            "predictions": obs["predictions"],
        })
        examples.append({
            "example_id": item["example_id"],
            "truth": truth,
        })

    metrics = evaluator.evaluate(examples, predictions)

    # Exploratory post-hoc diagnostic (clearly separated from primary metrics):
    # the preregistered arity target was missed; this splits structured-family
    # accuracy by initial-condition regime to locate the miss.
    pred_by_id = {p["example_id"]: p["predictions"] for p in predictions}
    cond_counts = {}
    for ex in examples:
        truth = ex["truth"]
        if truth["family"].startswith("control_"):
            continue
        eid = ex["example_id"]
        cond = "localized" if "-loc-" in eid else ("uniform" if "-uni-" in eid else "other")
        key = f"{truth['family']}:{cond}"
        if key not in cond_counts:
            cond_counts[key] = {"n": 0, "arity_correct": 0}
        cond_counts[key]["n"] += 1
        pred_arity = pred_by_id[eid]["effective_arity"]
        cond_counts[key]["arity_correct"] += int(
            str(truth["effective_arity"]) == ("unresolved" if pred_arity is None else str(pred_arity)))
    for v in cond_counts.values():
        v["arity_accuracy"] = round(v["arity_correct"] / v["n"], 4)

    results = {
        "experiment": "L5_blinded_generation_reconstruction_evaluation",
        "preregistration": {
            "path": "PREREGISTRATION.md",
            "sha256": prereg_sha,
            "frozen_before_evaluation": True,
        },
        "blinding_checks": {
            "public_format_counts": public_format_counts,
            "forbidden_metadata_violations": blinding_violations,
            "observer_input": "serialized public fabric only (format, event id, label, ordered preds)",
            "evaluator_input": "predictions and ground-truth dicts only",
        },
        "dataset_spec": {
            "n_examples": len(spec),
            "structured_master_seeds": STRUCTURED_MASTER_SEEDS,
            "ca_rules": CA_RULES,
            "async_rules": ASYNC_RULES,
            "constraint_rules": CONSTRAINT_RULES,
            "period2_configs": PERIOD2_CONFIGS,
            "period2_seeds": PERIOD2_SEEDS,
            "duplication_depths": DUP_DEPTHS,
            "duplication_seeds": DUP_SEEDS,
            "noise_configs": NOISE_CONFIGS,
            "noise_seeds": NOISE_SEEDS,
            "seed_derivation": "structured seed = master*100000 + family_index*1000 + rule_index*10 + int(localized)",
        },
        "metrics": metrics,
        "post_hoc_diagnostics": {
            "note": "Exploratory, added after the preregistered evaluation to diagnose the effective-arity miss; primary metrics above are unchanged.",
            "structured_arity_accuracy_by_initial_condition": cond_counts,
        },
        "environment": {
            "python": sys.version.split()[0],
            "platform": os.name,
        },
    }
    RESULTS_PATH.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")
    print(f"wrote {RESULTS_PATH}")
    print(f"n={metrics['n_examples']} prereg_sha256={prereg_sha[:16]}...")
    for target, vals in metrics["targets"].items():
        print(f"{target}: accuracy={vals['accuracy']}")
    print("negative_controls:", json.dumps(metrics["negative_controls"], sort_keys=True))
    print("structured:", json.dumps(metrics["structured_families"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
