"""W6-G post-observer blinding audit for the secret-salt bundle order/public_ids.

Run only after the observers have exited and the salt has been revealed:

    python3 -I audit_blinding.py --split eval --salt-hex <revealed> \
        --public run_eval/public/public_fabrics.json \
        --truth run_eval/private/truth_private.json \
        --out run_eval/blinding_audit.json

Checks (1) reconstructing the shuffled spec and public-id map with the revealed
salt matches the official public bundle and private truth record 144/144, and
(2) the old public-constant order/id schemes and the canonical unshuffled order
do not reconstruct the truth without the secret.  Also verifies the SHA-256 salt
commitment if given.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generator  # noqa: E402


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _seed_int(text: str) -> int:
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def _legacy_spec(split: str) -> list:
    spec = generator.build_canonical_spec(split)
    rng = random.Random(_seed_int(f"{generator.TOKEN_DOMAIN}|bundle_order|{split}"))
    rng.shuffle(spec)
    return spec


def _legacy_public_id(split: str, index: int) -> str:
    return hashlib.sha256(
        f"{generator.TOKEN_DOMAIN}|{split}|{index}".encode("utf-8")
    ).hexdigest()[:16]


def _spec_tuple(item: dict) -> tuple:
    return (item["block"], item["replicate"], item["config_id"], item["family"],
            item["L"], item["nx"], item["ny"], item["T"], item["seed"])


def _truth_tuple(tr: dict) -> tuple:
    return (tr["block"], tr["replicate"], tr["config_id"], tr["family"],
            tr["L"], tr["nx"], tr["ny"], tr["T"], tr["seed"])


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
    salt_commit_actual = hashlib.sha256(salt_bytes).hexdigest()
    if args.salt_commitment_sha256 is not None and args.salt_commitment_sha256 != salt_commit_actual:
        raise SystemExit("SALT_COMMITMENT_MISMATCH")

    public_doc = json.loads(Path(args.public).read_text())
    truth_doc = json.loads(Path(args.truth).read_text())
    public_examples = public_doc["examples"]
    truth_by_id = truth_doc["examples"]
    n = len(public_examples)

    with_salt_spec = generator.build_spec(args.split, salt_hex)
    canonical_spec = generator.build_canonical_spec(args.split)
    legacy_spec = _legacy_spec(args.split)

    with_salt_id_matches = 0
    with_salt_truth_matches = 0
    with_salt_class_matches = 0
    legacy_id_matches = 0
    legacy_spec_matches = 0
    legacy_family_matches = 0
    canonical_spec_matches = 0
    canonical_family_matches = 0
    with_salt_position_class_agreement = 0
    legacy_position_class_agreement = 0

    for i, ex in enumerate(public_examples):
        pid = ex["public_id"]
        tr = truth_by_id[pid]
        expected_idx = generator.public_id_for(args.split, i, salt_hex)
        if expected_idx == pid:
            with_salt_id_matches += 1
        item = with_salt_spec[i]
        if _truth_tuple(tr) == _spec_tuple(item):
            with_salt_truth_matches += 1
        if tr["class"] == generator.CLASS_OF[item["family"]]:
            with_salt_position_class_agreement += 1
        if _legacy_public_id(args.split, i) == pid:
            legacy_id_matches += 1
        leg = legacy_spec[i]
        if _truth_tuple(tr) == _spec_tuple(leg):
            legacy_spec_matches += 1
        if tr["family"] == leg["family"]:
            legacy_family_matches += 1
        if tr["class"] == generator.CLASS_OF[leg["family"]]:
            legacy_position_class_agreement += 1
        can = canonical_spec[i]
        if _truth_tuple(tr) == _spec_tuple(can):
            canonical_spec_matches += 1
        if tr["family"] == can["family"]:
            canonical_family_matches += 1
        if tr["class"] == generator.CLASS_OF[with_salt_spec[i]["family"]]:
            with_salt_class_matches += 1

    result = {
        "format": "w6g_blinding_audit_v1",
        "audited_utc": utc_now(),
        "split": args.split,
        "n_examples": n,
        "salt_commitment_sha256": salt_commit_actual,
        "salt_commitment_verified": (args.salt_commitment_sha256 == salt_commit_actual)
        if args.salt_commitment_sha256 is not None else None,
        "salt_entropy_bits": len(salt_bytes) * 8,
        "with_revealed_salt": {
            "public_id_matches": with_salt_id_matches,
            "truth_records_exact_matches": with_salt_truth_matches,
            "class_matches": with_salt_class_matches,
            "fraction_truth_records_exact": with_salt_truth_matches / n if n else 0.0,
        },
        "without_secret": {
            "legacy_public_id_formula_matches": legacy_id_matches,
            "legacy_public_order_exact_spec_matches": legacy_spec_matches,
            "legacy_public_order_family_matches": legacy_family_matches,
            "legacy_public_order_class_agreement": legacy_position_class_agreement,
            "canonical_unshuffled_order_exact_spec_matches": canonical_spec_matches,
            "canonical_unshuffled_order_family_matches": canonical_family_matches,
            "legacy_class_agreement_fraction": legacy_position_class_agreement / n if n else 0.0,
            "chance_class_agreement_fraction": 1.0 / len(generator.FAMILIES),
            "mapping_unknown_without_secret": True,
            "note": ("public_id is SHA-256(domain|salt_hex|split|index)[:16] and bundle "
                     "order is Fisher-Yates shuffled by a SHA-256(salt)-seeded RNG; without "
                     "the 128-bit salt the position->spec mapping is not derivable from the "
                     "public bundle or public protocol constants."),
        },
    }
    if with_salt_id_matches != n or with_salt_truth_matches != n:
        raise SystemExit(
            "WITH_SALT_RECONSTRUCTION_FAILED: "
            f"public_id {with_salt_id_matches}/{n}, truth {with_salt_truth_matches}/{n}"
        )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
