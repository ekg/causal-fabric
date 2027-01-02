"""Generator subprocess for the Wave-4 R4 experiment (separate-process protocol).

Runs in a fresh Python interpreter.  It is the only stage that imports
`generator`, computes ground truth, and writes private truth.  It writes:

  PUBLIC/main/<token>.json                 original unordered public fabric
  PUBLIC/main/<token>__idperm.json         id-permutation invariance input
  PUBLIC/main/<token>__evorder.json        event-order invariance input
  PUBLIC/main/<token>__predorder.json      preds-order invariance input
  PUBLIC/main/<token>__labelshuffle.json   label-shuffle diagnostic input
  PUBLIC/ordered/<token>.json              ordered-reference public fabric
  PUBLIC/ordered/<token>__idperm.json      ordered-reference id-permutation input
  PUBLIC/ordered/<token>__evorder.json     ordered-reference event-order input
  PRIVATE/truth.json                       ground truth (main + ordered reference)
  PRIVATE/map.json                         opaque public token -> example_id map

Only the PUBLIC files are copied into the observer sandboxes.  The report
written outside PUBLIC/PRIVATE contains hashes, counts and blinding checks but
no truth values.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import zlib
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dataset_spec as ds  # noqa: E402
import generator  # noqa: E402

TOKEN_SALT = "R4_PUBLIC_TOKEN_V1"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def epoch_to_iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat(
        timespec="microseconds").replace("+00:00", "Z")


def public_token(block: str, example_id: str) -> str:
    return hashlib.sha256(
        f"{TOKEN_SALT}|{block}|{example_id}".encode("utf-8")).hexdigest()[:20]


def write_stable_json(path: Path, obj) -> str:
    payload = (json.dumps(obj, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=True) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


def write_pretty_json(path: Path, obj) -> str:
    payload = (json.dumps(obj, indent=2, sort_keys=False, ensure_ascii=True) + "\n").encode("utf-8")
    path.write_bytes(payload)
    return hashlib.sha256(payload).hexdigest()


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


def _digest(files: dict) -> str:
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(f"{name}:{files[name]}\n".encode("utf-8"))
    return h.hexdigest()


def main() -> int:
    process_started_epoch = time.time()
    process_started_utc = utc_now()

    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    run_dir = Path(args.run_dir).resolve()
    report_path = Path(args.report).resolve()
    public_main_dir = run_dir / "PUBLIC" / "main"
    public_ordered_dir = run_dir / "PUBLIC" / "ordered"
    private_dir = run_dir / "PRIVATE"
    for path in (public_main_dir, public_ordered_dir, private_dir, report_path.parent):
        path.mkdir(parents=True, exist_ok=True)

    structured_spec = ds.build_structured_spec()
    control_spec = ds.build_control_spec()

    rule_tokens = generator.known_rule_tokens()
    forbidden_text_tokens = sorted(set(list(generator.FORBIDDEN_PUBLIC_KEYS) + rule_tokens))

    main_files: dict = {}
    ordered_files: dict = {}
    main_truth_records = []
    ordered_truth_records = []
    main_map: dict = {}
    ordered_map: dict = {}
    used_tokens = set()

    blinding_violations = []
    text_leaks = []
    public_format_counts = {}

    for item in structured_spec + control_spec:
        public, truth = generate_item(item, unordered=True)
        truth = dict(truth)
        truth["replicate"] = item.get("replicate")

        # frozen blinding checks, computed on the original main public fabric
        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append(item["example_id"])
        public_format_counts[public["format"]] = public_format_counts.get(public["format"], 0) + 1
        txt = json.dumps(public, sort_keys=True)
        for tok in forbidden_text_tokens:
            if tok in txt:
                text_leaks.append({"example_id": item["example_id"], "token": tok})

        token = public_token("main", item["example_id"])
        if token in used_tokens:
            raise RuntimeError(f"public token collision for {item['example_id']}")
        used_tokens.add(token)
        main_map[token] = item["example_id"]

        seed_base = zlib.crc32(item["example_id"].encode("utf-8")) & 0xFFFFFFFF
        main_files[f"{token}.json"] = write_stable_json(public_main_dir / f"{token}.json", public)
        main_files[f"{token}__idperm.json"] = write_stable_json(
            public_main_dir / f"{token}__idperm.json",
            ds.permute_public_ids(public, seed_base ^ 0xABCDEF))
        main_files[f"{token}__evorder.json"] = write_stable_json(
            public_main_dir / f"{token}__evorder.json",
            ds.shuffle_event_order(public, seed_base ^ 0x123456))
        main_files[f"{token}__predorder.json"] = write_stable_json(
            public_main_dir / f"{token}__predorder.json",
            ds.shuffle_preds_order(public, seed_base ^ 0x654321))
        main_files[f"{token}__labelshuffle.json"] = write_stable_json(
            public_main_dir / f"{token}__labelshuffle.json",
            ds.shuffled_labels(public, ds.LABEL_SHUFFLE_SEED + seed_base % 100000))

        main_truth_records.append({
            "example_id": item["example_id"],
            "truth": truth,
        })

    for item in structured_spec:
        public, truth = generate_item(item, unordered=False)
        truth = dict(truth)
        truth["replicate"] = item.get("replicate")
        truth["arrow_ordered_port_target"] = truth["arrow_ordered"]
        truth_ref = dict(truth)
        truth_ref["arrow"] = truth["arrow_ordered"]

        if generator.contains_forbidden_public_metadata(public):
            blinding_violations.append("ref-" + item["example_id"])

        token = public_token("ordered", item["example_id"])
        if token in used_tokens:
            raise RuntimeError(f"public token collision for ref-{item['example_id']}")
        used_tokens.add(token)
        ordered_map[token] = item["example_id"]

        seed_base = zlib.crc32(("ref-" + item["example_id"]).encode("utf-8")) & 0xFFFFFFFF
        ordered_files[f"{token}.json"] = write_stable_json(
            public_ordered_dir / f"{token}.json", public)
        ordered_files[f"{token}__idperm.json"] = write_stable_json(
            public_ordered_dir / f"{token}__idperm.json",
            ds.permute_public_ids(public, seed_base ^ 0xABCDEF))
        ordered_files[f"{token}__evorder.json"] = write_stable_json(
            public_ordered_dir / f"{token}__evorder.json",
            ds.shuffle_event_order(public, seed_base ^ 0x123456))

        ordered_truth_records.append({
            "example_id": item["example_id"],
            "truth": truth_ref,
        })

    truth_obj = {
        "format": "R4_truth_v1",
        "main": main_truth_records,
        "ordered": ordered_truth_records,
        "structured_ids": [item["example_id"] for item in structured_spec],
        "n_main": len(main_truth_records),
        "n_ordered": len(ordered_truth_records),
    }
    truth_path = private_dir / "truth.json"
    truth_sha = write_pretty_json(truth_path, truth_obj)
    truth_size = truth_path.stat().st_size

    map_obj = {"main": main_map, "ordered": ordered_map}
    map_path = private_dir / "map.json"
    map_sha = write_stable_json(map_path, map_obj)
    map_size = map_path.stat().st_size

    process_finished_epoch = time.time()
    report = {
        "stage": "generate",
        "pid": os.getpid(),
        "argv": sys.argv,
        "process_started_at_utc": process_started_utc,
        "process_started_at_epoch": process_started_epoch,
        "process_finished_at_utc": epoch_to_iso(process_finished_epoch),
        "process_finished_at_epoch": process_finished_epoch,
        "run_dir": str(run_dir),
        "public_dir_main": str(public_main_dir),
        "public_dir_ordered": str(public_ordered_dir),
        "private_dir": str(private_dir),
        "n_main": len(main_truth_records),
        "n_ordered": len(ordered_truth_records),
        "public_format_counts": dict(sorted(public_format_counts.items())),
        "forbidden_metadata_violations": blinding_violations,
        "forbidden_text_leaks": text_leaks,
        "forbidden_text_tokens_scanned": forbidden_text_tokens,
        "public_file_counts": {
            "main": len(main_files),
            "ordered": len(ordered_files),
        },
        "public_digest_sha256": {
            "main": _digest(main_files),
            "ordered": _digest(ordered_files),
        },
        "private_files": {
            "truth": {
                "path": str(truth_path),
                "sha256": truth_sha,
                "size_bytes": truth_size,
                "n_records": len(main_truth_records) + len(ordered_truth_records),
            },
            "map": {
                "path": str(map_path),
                "sha256": map_sha,
                "size_bytes": map_size,
            },
        },
    }
    write_pretty_json(report_path, report)
    print(json.dumps({"stage": "generate", "pid": os.getpid(),
                      "n_main": report["n_main"], "n_ordered": report["n_ordered"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
