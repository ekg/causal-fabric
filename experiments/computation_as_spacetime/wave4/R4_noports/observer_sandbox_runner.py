"""Isolated observer sandbox runner (stdlib only).

Executed from an ephemeral harness directory outside the observer sandbox.  The
sandbox itself contains only a copy of one observer module (`observer.py` or
`observer_ordered.py`) and a flat `public_inputs/` directory of public fabric
JSON files.  It receives no truth file, no private directory path, no generator
module and no example_id/family/rule metadata: public files are named by opaque
tokens and variant suffixes only.

The runner records its own process id, timestamps, argv/env checks, sys.path,
observer module location/hash, harness location/hash, a self-audit of every
file in the sandbox, and the public-input schema/hash digest before writing
`predictions.json`.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROCESS_STARTED_EPOCH = time.time()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


PROCESS_STARTED_UTC = utc_now()

SUSPICIOUS_TOKENS = ("truth", "private", "generator", "stage_generate", "run_experiment", "evaluator")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def _digest(files: dict) -> str:
    h = hashlib.sha256()
    for name in sorted(files):
        h.update(f"{name}:{files[name]}\n".encode("utf-8"))
    return h.hexdigest()


def scan_public_inputs(inputs_dir: Path):
    files = sorted(p for p in inputs_dir.iterdir() if p.is_file())
    hashes = {}
    schema_violations = []
    for p in files:
        data = p.read_bytes()
        hashes[p.name] = sha256_bytes(data)
        try:
            obj = json.loads(data.decode("utf-8"))
        except Exception as exc:  # noqa: BLE001
            schema_violations.append({"file": p.name, "reason": f"invalid_json:{type(exc).__name__}"})
            continue
        if not isinstance(obj, dict) or set(obj.keys()) != {"format", "events"}:
            schema_violations.append({"file": p.name, "reason": "unexpected_top_level_keys"})
            continue
        events = obj.get("events")
        if not isinstance(events, list):
            schema_violations.append({"file": p.name, "reason": "events_not_list"})
            continue
        for idx, e in enumerate(events):
            if not isinstance(e, dict) or set(e.keys()) != {"id", "label", "preds"}:
                schema_violations.append({"file": p.name, "reason": f"event_{idx}_keys"})
                break
            if e.get("label") not in (0, 1):
                schema_violations.append({"file": p.name, "reason": f"event_{idx}_label"})
                break
            preds = e.get("preds")
            if not isinstance(preds, list) or any(
                    not isinstance(p, int) or isinstance(p, bool) for p in preds):
                schema_violations.append({"file": p.name, "reason": f"event_{idx}_preds"})
                break
    return files, hashes, schema_violations


def scan_sandbox(sandbox_dir: Path):
    all_files = sorted(
        p.relative_to(sandbox_dir).as_posix()
        for p in sandbox_dir.rglob("*") if p.is_file()
    )
    forbidden_names = [
        rel for rel in all_files
        if "truth" in rel.lower() or "private" in rel.lower()
    ]
    top_level_entries = sorted(p.name for p in sandbox_dir.iterdir())
    top_level_files = sorted(p.name for p in sandbox_dir.iterdir() if p.is_file())
    return {
        "all_files_count": len(all_files),
        "top_level_entries": top_level_entries,
        "top_level_files": top_level_files,
        "forbidden_name_matches": forbidden_names,
        "contains_truth_or_private": bool(forbidden_names),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sandbox-dir", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--mode", choices=("main", "ordered"), required=True)
    parser.add_argument("--public-dir", default="public_inputs")
    parser.add_argument("--out", default="predictions.json")
    args = parser.parse_args()

    sandbox_dir = Path(args.sandbox_dir).resolve()
    harness_file = Path(__file__).resolve()
    harness_file_inside_sandbox = bool(
        harness_file.parent == sandbox_dir or sandbox_dir in harness_file.parents)

    # Make only this sandbox importable; no repository or harness path is on sys.path.
    sys.path.insert(0, str(sandbox_dir))
    sys_path_entries = list(sys.path)

    public_dir = Path(args.public_dir)
    if not public_dir.is_absolute():
        public_dir = (sandbox_dir / public_dir).resolve()
    if sandbox_dir not in public_dir.parents:
        raise RuntimeError("public input directory is outside the observer sandbox")

    inputs, input_hashes, schema_violations = scan_public_inputs(public_dir)
    sandbox_inventory_start = scan_sandbox(sandbox_dir)

    mod = importlib.import_module(args.module)
    module_file = Path(mod.__file__).resolve()
    module_file_inside_sandbox = (module_file.parent == sandbox_dir)

    argv_text = " ".join(sys.argv).lower()
    env_text = " ".join(f"{k}={v}" for k, v in sorted(os.environ.items())).lower()
    sys_path_text = " ".join(sys_path_entries).lower()

    def _matches(text: str):
        return sorted({tok for tok in SUSPICIOUS_TOKENS if tok in text})

    cwd = Path(os.getcwd()).resolve()

    # Group public JSON files by opaque token and variant suffix.
    groups: dict = {}
    for p in inputs:
        stem = p.stem
        if "__" in stem:
            token, variant = stem.split("__", 1)
        else:
            token, variant = stem, "original"
        groups.setdefault(token, {})[variant] = json.loads(p.read_text())

    expected_variants = (
        {"original", "idperm", "evorder", "predorder", "labelshuffle"}
        if args.mode == "main"
        else {"original", "idperm", "evorder"}
    )
    for token, variants in sorted(groups.items()):
        if set(variants) != expected_variants:
            raise RuntimeError(
                f"unexpected variant set for token {token}: {sorted(variants)}")

    predictions = []
    label_shuffle_predictions = []
    id_perm_mismatch = []
    event_order_mismatch = []
    preds_order_mismatch = []

    for token in sorted(groups):
        variants = groups[token]
        base = mod.observe(variants["original"])
        base_preds = base["predictions"]
        predictions.append({
            "token": token,
            "features": base["features"],
            "predictions": base_preds,
        })
        if mod.observe(variants["idperm"])["predictions"] != base_preds:
            id_perm_mismatch.append(token)
        if mod.observe(variants["evorder"])["predictions"] != base_preds:
            event_order_mismatch.append(token)
        if args.mode == "main":
            if mod.observe(variants["predorder"])["predictions"] != base_preds:
                preds_order_mismatch.append(token)
            sh_obs = mod.observe(variants["labelshuffle"])
            label_shuffle_predictions.append({
                "token": token,
                "predictions": sh_obs["predictions"],
            })

    process_finished_epoch = time.time()
    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = (sandbox_dir / out_path).resolve()
    if out_path.parent != sandbox_dir:
        raise RuntimeError("predictions output path must be inside the observer sandbox")

    result = {
        "stage": "predict",
        "mode": args.mode,
        "module": args.module,
        "pid": os.getpid(),
        "argv": sys.argv,
        "process_started_at_utc": PROCESS_STARTED_UTC,
        "process_started_at_epoch": PROCESS_STARTED_EPOCH,
        "process_finished_at_utc": utc_now(),
        "process_finished_at_epoch": process_finished_epoch,
        "cwd": str(cwd),
        "cwd_is_sandbox": (cwd == sandbox_dir),
        "sandbox_dir": str(sandbox_dir),
        "python": sys.version.split()[0],
        "python_isolated_flag": bool(sys.flags.isolated),
        "sys_path": sys_path_entries,
        "sys_path_suspicious_tokens": _matches(sys_path_text),
        "argv_suspicious_tokens": _matches(argv_text),
        "env_suspicious_tokens": _matches(env_text),
        "sandbox_audit": {
            "inventory_at_start": sandbox_inventory_start,
            "public_input_dir": str(public_dir),
            "public_input_count": len(inputs),
            "public_input_schema_violations": schema_violations,
            "public_input_digest_sha256": _digest(input_hashes),
            "module_file": str(module_file),
            "module_file_sha256": sha256_file(module_file),
            "module_file_inside_sandbox": module_file_inside_sandbox,
            "harness_file": str(harness_file),
            "harness_file_sha256": sha256_file(harness_file),
            "harness_file_inside_sandbox": harness_file_inside_sandbox,
            "output_path": str(out_path),
            "output_filename": out_path.name,
        },
        "invariance": {
            "n_examples_checked": len(groups),
            "id_permutation_mismatch_tokens": id_perm_mismatch,
            "event_order_mismatch_tokens": event_order_mismatch,
            "preds_order_mismatch_tokens": preds_order_mismatch,
            "preds_order_checked": (args.mode == "main"),
            "labelshuffle_checked": (args.mode == "main"),
        },
        "predictions": predictions,
        "label_shuffle_predictions": label_shuffle_predictions,
    }
    out_path.write_text(json.dumps(result, indent=2, sort_keys=False) + "\n")
    print(json.dumps({"stage": "predict", "mode": args.mode, "pid": os.getpid(),
                      "n_examples": len(groups), "output": str(out_path)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
