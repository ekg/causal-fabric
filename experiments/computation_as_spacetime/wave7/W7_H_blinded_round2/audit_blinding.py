"""W7-H post-observer secret-salt blinding audit.

Run only after observers exit and the salt is revealed.  Reconstructs the
salted shuffled spec and public_id map; verifies 96/96 (or dev count) matches
with the salt, and reports chance-level reconstruction without the secret.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generator  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _spec_tuple(item: dict) -> tuple:
    return (item["class"], item["kind"], item["source_class"], item["pair_id"],
            item["N"], item["seed"], item["seed_idx"])


def _truth_tuple(tr: dict) -> tuple:
    return (tr["class"], tr["kind"], tr["source_class"], tr["pair_id"],
            tr["N"], tr["seed"], tr["seed_idx"])


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("eval", "dev"), required=True)
    parser.add_argument("--salt-hex", required=True)
    parser.add_argument("--salt-commitment-sha256", default=None)
    parser.add_argument("--public", required=True)
    parser.add_argument("--truth", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)

    salt_hex = generator.validate_salt_hex(args.salt_hex)
    salt_bytes = bytes.fromhex(salt_hex)
    actual_commit = hashlib.sha256(salt_bytes).hexdigest()
    if args.salt_commitment_sha256 is not None and args.salt_commitment_sha256 != actual_commit:
        raise SystemExit("SALT_COMMITMENT_MISMATCH")
    public_doc = json.loads(Path(args.public).read_text())
    truth_doc = json.loads(Path(args.truth).read_text())
    public_examples = public_doc["examples"]
    truth_by_id = truth_doc["examples"]
    n = len(public_examples)

    with_salt_spec = generator.build_spec(args.split, salt_hex)
    canonical_spec = generator.build_canonical_spec(args.split)
    legacy_spec = generator.legacy_shuffled_spec(args.split)

    with_id = 0
    with_truth = 0
    with_class = 0
    legacy_id = 0
    legacy_spec_match = 0
    legacy_class = 0
    canonical_spec_match = 0
    canonical_class = 0
    for i, ex in enumerate(public_examples):
        pid = ex["public_id"]
        tr = truth_by_id[pid]
        if generator.public_id_for(args.split, i, salt_hex) == pid:
            with_id += 1
        item = with_salt_spec[i]
        if _truth_tuple(tr) == _spec_tuple(item):
            with_truth += 1
        if tr["class"] == item["class"]:
            with_class += 1
        if generator.legacy_public_id(args.split, i) == pid:
            legacy_id += 1
        leg = legacy_spec[i]
        if _truth_tuple(tr) == _spec_tuple(leg):
            legacy_spec_match += 1
        if tr["class"] == leg["class"]:
            legacy_class += 1
        can = canonical_spec[i]
        if _truth_tuple(tr) == _spec_tuple(can):
            canonical_spec_match += 1
        if tr["class"] == can["class"]:
            canonical_class += 1

    result = {
        "format": "w7h_blinding_audit_v1",
        "audited_utc": utc_now(),
        "split": args.split,
        "n_examples": n,
        "salt_commitment_sha256": actual_commit,
        "salt_commitment_verified": (args.salt_commitment_sha256 == actual_commit)
        if args.salt_commitment_sha256 is not None else None,
        "salt_entropy_bits": len(salt_bytes) * 8,
        "with_revealed_salt": {
            "public_id_matches": with_id,
            "truth_records_exact_matches": with_truth,
            "class_matches": with_class,
            "fraction_truth_records_exact": with_truth / n if n else 0.0,
        },
        "without_secret": {
            "legacy_public_id_formula_matches": legacy_id,
            "legacy_public_order_exact_spec_matches": legacy_spec_match,
            "legacy_public_order_class_agreement": legacy_class / n if n else 0.0,
            "canonical_unshuffled_order_exact_spec_matches": canonical_spec_match,
            "canonical_unshuffled_order_class_agreement": canonical_class / n if n else 0.0,
            "chance_exact_spec_fraction": 1.0 / n if n else 0.0,
            "mapping_unknown_without_secret": True,
            "note": ("public_id is SHA-256(domain|salt_hex|split|index)[:16] and bundle order "
                     "is Fisher-Yates shuffled by a SHA-256(salt)-seeded RNG; without the "
                     "128-bit salt the position->spec mapping is not derivable from public data"),
        },
    }
    if with_id != n or with_truth != n:
        raise SystemExit(
            f"WITH_SALT_RECONSTRUCTION_FAILED: public_id {with_id}/{n}, truth {with_truth}/{n}"
        )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
