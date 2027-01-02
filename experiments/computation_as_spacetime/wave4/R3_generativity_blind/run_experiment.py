"""R3 orchestration (Wave 4): prereg hash, blind generation, frozen observer, evaluation."""

import hashlib
import json
import os
import random
import time

import generator
import observer
import evaluator

HERE = os.path.dirname(os.path.abspath(__file__))
PREREG = os.path.join(HERE, "PREREGISTRATION.md")
RESULTS = os.path.join(HERE, "results.json")

ALLOWED_KEYS = {"format", "tokens"}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def blinding_checks(records, truth):
    forbidden = []
    schemas = set()
    lengths = []
    for i, r in enumerate(records):
        if set(r.keys()) != ALLOWED_KEYS:
            forbidden.append({"index": i, "issue": "keys", "keys": sorted(r.keys())})
        if r.get("format") != generator.FORMAT:
            forbidden.append({"index": i, "issue": "format", "value": r.get("format")})
        toks = r.get("tokens", [])
        if len(toks) != generator.TOKEN_LEN:
            forbidden.append({"index": i, "issue": "length", "value": len(toks)})
        if any((b is not True) and (b is not False) and (b not in (0, 1)) for b in toks):
            forbidden.append({"index": i, "issue": "token_domain"})
        schemas.add((tuple(sorted(r.keys())), len(toks), r.get("format")))
        lengths.append(len(json.dumps(r, sort_keys=True, separators=(",", ":"))))
    schema_variation = max(0, len(schemas) - 1)

    # metadata-only classifier on record-wrapper features (no token values)
    # features: n_keys, len(tokens), format id, serialized length
    fm = []
    for r in records:
        fm.append([
            len(r.keys()),
            len(r["tokens"]),
            0 if r.get("format") == generator.FORMAT else 1,
            len(json.dumps(r, sort_keys=True, separators=(",", ":"))),
        ])
    labels = [1 if t["positive"] else 0 for t in truth]
    variance = max(
        (max(col) - min(col)) for col in zip(*fm)
    ) if fm else 0
    if variance == 0:
        meta_ba = 0.50
        meta_note = "all wrapper features constant across records; classifier has no signal (BA 0.50)"
    else:
        # nearest centroid (diagnostic if any variance were present)
        pos = [row for row, y in zip(fm, labels) if y == 1]
        neg = [row for row, y in zip(fm, labels) if y == 0]
        cp = [sum(c) / len(pos) for c in zip(*pos)] if pos else [0] * len(fm[0])
        cn = [sum(c) / len(neg) for c in zip(*neg)] if neg else [0] * len(fm[0])
        tp = tn = 0
        for row, y in zip(fm, labels):
            dp = sum((a - b) ** 2 for a, b in zip(row, cp))
            dn = sum((a - b) ** 2 for a, b in zip(row, cn))
            pred = 1 if dp <= dn else 0
            if pred == y:
                if y == 1:
                    tp += 1
                else:
                    tn += 1
        meta_ba = 0.5 * (tp / max(1, len(pos)) + tn / max(1, len(neg)))
        meta_note = "nearest-centroid wrapper classifier"

    return {
        "forbidden_violations": len(forbidden),
        "forbidden_examples": forbidden[:10],
        "schema_variation": schema_variation,
        "serialized_length_min": min(lengths) if lengths else 0,
        "serialized_length_max": max(lengths) if lengths else 0,
        "metadata_feature_variance": variance,
        "metadata_classifier_ba": meta_ba,
        "metadata_classifier_note": meta_note,
    }


def main(n_seeds=20, master_seed_start=510001):
    t0 = time.time()
    prereg_hash = sha256_file(PREREG)
    records, truth = generator.generate_all(master_seed_start=master_seed_start, n_seeds=n_seeds, gadgets=True)

    # shuffle paired (record, truth) so list order carries no class signal
    rng = random.Random(424242)
    idx = list(range(len(records)))
    rng.shuffle(idx)
    records = [records[i] for i in idx]
    truth = [truth[i] for i in idx]

    blind = blinding_checks(records, truth)

    # observer sees ONLY public records
    features = observer.observe(records)

    # full-token-shuffle control on main positives
    shuffle_rng = random.Random(31337)
    pos_shuffle_acc = 0
    pos_shuffle_n = 0
    for r, t in zip(records, truth):
        if t["kind"] == "main" and t["positive"]:
            toks = list(r["tokens"])
            shuffle_rng.shuffle(toks)
            feat = observer.observe_record({"format": r["format"], "tokens": toks})
            pos_shuffle_n += 1
            if observer.certificate(feat):
                pos_shuffle_acc += 1
    blind["shuffle_positive_n"] = pos_shuffle_n
    blind["shuffle_positive_accept_count"] = pos_shuffle_acc
    blind["shuffle_positive_accept_rate"] = pos_shuffle_acc / pos_shuffle_n if pos_shuffle_n else 0.0

    result = evaluator.evaluate(features, truth, blind, n_random=200, B_perm=1000)
    out = {
        "experiment": "R3_generativity_blind_wave4",
        "preregistration_sha256": prereg_hash,
        "preregistration_file": "PREREGISTRATION.md",
        "master_seed_start": master_seed_start,
        "n_seeds_per_family": n_seeds,
        "record_schema": generator.FORMAT,
        "token_length": generator.TOKEN_LEN,
        "runtime_seconds": round(time.time() - t0, 3),
        "blinding": blind,
        "evaluation": result,
    }
    with open(RESULTS, "w") as fh:
        json.dump(out, fh, indent=2, sort_keys=False)
    return out


if __name__ == "__main__":
    res = main()
    print("prereg sha256:", res["preregistration_sha256"])
    print("records:", res["evaluation"]["n_records"], "runtime:", res["runtime_seconds"], "s")
    print("all_bands_passed:", res["evaluation"]["all_bands_passed"])
    print("certificate:", res["evaluation"]["certificate"])
    print("bands:", {k: v["passed"] for k, v in res["evaluation"]["bands"].items()})
    print("misses:")
    for m in res["evaluation"]["misses"]:
        print("  -", m)
