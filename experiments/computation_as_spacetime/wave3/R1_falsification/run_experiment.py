"""Orchestrator for Wave-3 R1 generativity falsification suite.

Generator -> blind public record -> observer (no truth access) -> predictions.
Evaluator receives predictions + truth only.  Pre-registration is hashed before
observer/evaluator output.  Writes results.json.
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

PREREG = HERE / "PREREGISTRATION.md"
RESULTS = HERE / "results.json"
N_SEEDS = 40
K_VALUES = [1, 2, 4, 8, 16]
GADGETS = ["NEG-NOISE", "NEG-CYC"]


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def build_examples():
    examples, predictions, violations = [], [], []
    for fam in generator.FAMILIES:
        for i in range(1, N_SEEDS + 1):
            seed = generator.seed_int(fam, i)
            public, truth = generator.generate(fam, seed)
            truth["seed_index"] = i
            if generator.contains_forbidden_public_metadata(public):
                violations.append(f"{fam}:{i}")
            obs = observer.observe(public)  # blind: public only
            eid = f"{fam}:{i}"
            predictions.append({"example_id": eid, "obs": obs})
            examples.append({"example_id": eid, "truth": truth})
    return examples, predictions, violations


def union_records(records):
    mods = []
    for rec in records:
        mods.extend(rec["modules"])
    return {"format": generator.FORMAT, "probe_words": generator.PROBE_WORDS,
            "modules": mods}


def gadget_inflation():
    f_pub, _ = generator.generate("POS-C8", generator.seed_int("POS-C8", 1))
    f_obs = observer.observe(f_pub, with_g2=False)
    out = {"F": "POS-C8 seed_index=1", "h_F": f_obs["h12"], "per_gadget": {}}
    for gadget in GADGETS:
        k_data = {}
        per_k = {}
        for k in K_VALUES:
            copies = []
            for j in range(k):
                seed = generator.seed_int(gadget, 1000 + 100 * k + j)
                pub, _ = generator.generate(gadget, seed)
                copies.append(pub)
            g_pub = union_records(copies)
            g_obs = observer.observe(g_pub, with_g2=False)
            u_pub = union_records([f_pub] + copies)
            u_obs = observer.observe(u_pub, with_g2=False)
            deltas = {}
            for S in evaluator.SCALARS:
                den = g_obs["scalars"][S]
                deltas[S] = ((u_obs["scalars"][S] - f_obs["scalars"][S]) / den) if den else 0.0
            k_data[k] = {
                "deltas": deltas,
                "h_Gk": g_obs["h12"],
                "h_union": u_obs["h12"],
                "disjoint_union_h_ok": bool(u_obs["h12"] <= max(f_obs["h12"], g_obs["h12"]) + 1e-9),
                "S_Gk": g_obs["scalars"],
            }
            per_k[k] = k_data[k]
        delta_by_S = {S: {str(k): round(per_k[k]["deltas"][S], 4) for k in K_VALUES}
                      for S in evaluator.SCALARS}
        max_abs = {S: round(max(abs(per_k[k]["deltas"][S]) for k in K_VALUES), 4)
                   for S in evaluator.SCALARS}
        out["per_gadget"][gadget] = {
            "delta": delta_by_S,
            "max_abs_delta": max_abs,
            "h_union": {str(k): per_k[k]["h_union"] for k in K_VALUES},
            "h_Gk": {str(k): per_k[k]["h_Gk"] for k in K_VALUES},
            "disjoint_union_violations": [k for k in K_VALUES
                                          if not per_k[k]["disjoint_union_h_ok"]],
        }
    return out


def metadata_blinding(examples, predictions):
    pred_by_id = {p["example_id"]: p["obs"] for p in predictions}
    feats = []
    for ex in examples:
        t = ex["truth"]
        if t["role"] not in ("positive", "sterile"):
            continue
        o = pred_by_id[ex["example_id"]]
        feats.append({
            "seed_index": t["seed_index"], "label": t["role"] == "positive",
            "x": [o["n_modules"], o["n_edges"], o["max_depth"], o["raw_type_count"],
                  o["scalars"]["S5"], o["scalars"]["S6"], o["slope"]],
        })
    dev = [f for f in feats if f["seed_index"] % 2 == 0]
    test = [f for f in feats if f["seed_index"] % 2 == 1]
    dim = len(dev[0]["x"])

    def mean(vs):
        return [sum(v[j] for v in vs) / len(vs) for j in range(dim)]

    pos = mean([f["x"] for f in dev if f["label"]])
    neg = mean([f["x"] for f in dev if not f["label"]])
    y, p = [], []
    for f in test:
        dp = sum((a - b) ** 2 for a, b in zip(f["x"], pos))
        dn = sum((a - b) ** 2 for a, b in zip(f["x"], neg))
        y.append(f["label"])
        p.append(dp < dn)
    ba = evaluator._ba(y, p)
    return {"features": ["n_modules", "n_edges", "max_depth", "raw_type_count",
                         "S5", "S6", "slope"],
            "train_dev_n": len(dev), "test_confirm_n": len(test),
            "balanced_accuracy": round(ba, 4),
            "accepted": bool(ba <= 0.60),
            "note": "binary positive-vs-sterile metadata-only nearest-centroid; not used in primary metrics"}


def main():
    prereg_sha = sha256_file(PREREG)
    examples, predictions, violations = build_examples()
    gadget = gadget_inflation()
    blind = metadata_blinding(examples, predictions)
    aux = {"gadget": gadget, "blinding": blind}
    metrics = evaluator.evaluate(examples, predictions, aux)
    results = {
        "experiment": "wave3_R1_generativity_falsification",
        "preregistration": {
            "path": "PREREGISTRATION.md", "sha256": prereg_sha,
            "frozen_before_evaluation": True,
        },
        "dataset": {
            "families": generator.FAMILIES,
            "n_seeds_per_family": N_SEEDS,
            "seed_derivation": "SHA256('WAVE3_R1_GEN_V1|family|i')[:16]",
            "horizons": observer.HORIZONS,
            "prereg_hash_noted_before_observer": True,
        },
        "blinding_checks": {
            "forbidden_metadata_violations": violations,
            "observer_input": "public modules only (opaque id, parents, gate, 8-bit output)",
            "evaluator_input": "observer outputs + truth dicts + aux gadget/blinding",
            "metadata_classifier": blind,
        },
        "metrics": metrics,
        "environment": {"python": sys.version.split()[0], "platform": os.name},
    }
    RESULTS.write_text(json.dumps(results, indent=2, sort_keys=False) + "\n")
    print(f"wrote {RESULTS}")
    print(f"n={metrics['n_examples']} prereg={prereg_sha[:16]}")
    print("verdicts:", json.dumps(metrics["verdicts"], sort_keys=True))
    print("composite:", json.dumps(metrics["composite_certificate"], sort_keys=True))
    print("honest_misses:", json.dumps(metrics["honest_misses"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
