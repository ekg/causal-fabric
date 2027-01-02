"""Run the frozen Wave-4 R4 blinded reconstruction experiment (no port order).

Usage:
    python3 experiments/computation_as_spacetime/wave4/R4_noports/run_experiment.py

Dataset, seeds, observer decision rules and bands are frozen in
PREREGISTRATION.md before this script is run.  Since the Wave-6 protocol
correction, the driver is a **separate-process** orchestrator:

  1. `stage_generate.py` (fresh Python subprocess) generates the main
     `noports` public fabrics and the ordered-port reference block, writing
     public JSON only under `PUBLIC/` and ground truth/mapping only under
     `PRIVATE/`;
  2. two isolated observer subprocesses run in temporary sandboxes containing
     only a copy of the observer module, a stdlib-only runner, and public JSON
     files named by opaque tokens — no truth, no private path, no generator;
     each writes `predictions.json`;
  3. the orchestrator maps opaque tokens back to example_ids, writes the
     canonical predictions bundle, and persists its SHA-256 commitment to
     `protocol_artifacts/commitment.json` **before** launching the evaluator;
  4. the truth-reveal evaluator (`stage_evaluate.py`, fresh subprocess) reads
     the prediction bundle and commitment, verifies hash/size and that the
     commitment predates its own process start, and only then reads truth,
     computes metrics and writes an attestation;
  5. the orchestrator writes the unchanged-schema `results.json` and
     `protocol_log.json` (commands, argv, PIDs, return codes, timestamps, file
     hashes, isolation checks and order checks).

PREREGISTRATION.md, generator.py, observer.py, observer_ordered.py and
evaluator.py are byte-identical to the Wave-4 frozen versions.
"""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dataset_spec as ds  # noqa: E402

PREREG_PATH = HERE / "PREREGISTRATION.md"
RESULTS_PATH = HERE / "results.json"
PROTOCOL_LOG_PATH = HERE / "protocol_log.json"
PROTOCOL_ARTIFACTS_DIR = HERE / "protocol_artifacts"
BUNDLE_PATH = PROTOCOL_ARTIFACTS_DIR / "predictions.json"
COMMITMENT_PATH = PROTOCOL_ARTIFACTS_DIR / "commitment.json"
ATTESTATION_PATH = PROTOCOL_ARTIFACTS_DIR / "evaluation_attestation.json"

L5_RESULTS_PATH = HERE.parents[1] / "wave2" / "L5_blinded" / "results.json"
R2_RESULTS_PATH = HERE.parents[1] / "wave3" / "R2_blinded" / "results.json"

# --- frozen dataset specification (re-exported for tests/back-compat) ------
STRUCTURED_MASTER_SEEDS = ds.STRUCTURED_MASTER_SEEDS
CA_RULES = ds.CA_RULES
ASYNC_RULES = ds.ASYNC_RULES
CONSTRAINT_RULES = ds.CONSTRAINT_RULES
ORBITS = ds.ORBITS
FAMILY_INDEX = ds.FAMILY_INDEX
CA_N, CA_T = ds.CA_N, ds.CA_T
ASYNC_N, ASYNC_STEPS = ds.ASYNC_N, ds.ASYNC_STEPS
PERIOD2_CONFIGS = ds.PERIOD2_CONFIGS
PERIOD2_SEEDS = ds.PERIOD2_SEEDS
DUP_DEPTHS = ds.DUP_DEPTHS
DUP_SEEDS = ds.DUP_SEEDS
NOISE_CONFIGS = ds.NOISE_CONFIGS
NOISE_SEEDS = ds.NOISE_SEEDS
LABEL_SHUFFLE_SEED = ds.LABEL_SHUFFLE_SEED

structured_seed = ds.structured_seed
build_structured_spec = ds.build_structured_spec
build_control_spec = ds.build_control_spec
permute_public_ids = ds.permute_public_ids
shuffle_event_order = ds.shuffle_event_order
shuffle_preds_order = ds.shuffle_preds_order
shuffled_labels = ds.shuffled_labels


# ---------------------------------------------------------------------------
# small utilities
# ---------------------------------------------------------------------------

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def epoch_to_iso(epoch: float) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).isoformat(
        timespec="microseconds").replace("+00:00", "Z")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_stable_json(path: Path, obj, sort_keys: bool = True) -> tuple[str, int]:
    payload = (json.dumps(obj, sort_keys=sort_keys, separators=(",", ":"),
                          ensure_ascii=True) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return sha256_bytes(payload), len(payload)


def write_pretty_json(path: Path, obj) -> tuple[str, int]:
    payload = (json.dumps(obj, indent=2, sort_keys=False, ensure_ascii=True) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return sha256_bytes(payload), len(payload)


def stage_env() -> dict:
    return {
        "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
        "PYTHONHASHSEED": "0",
        "LC_ALL": "C.UTF-8",
        "LANG": "C.UTF-8",
    }


def _file_digest(hashes: dict) -> str:
    h = hashlib.sha256()
    for name in sorted(hashes):
        h.update(f"{name}:{hashes[name]}\n".encode("utf-8"))
    return h.hexdigest()


def _scan_public_dir(inputs_dir: Path):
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


def build_observer_sandbox(sandbox_dir: Path, observer_source: Path,
                           public_files: list) -> dict:
    """Create an isolated observer sandbox with only the observer copy + public JSON."""
    sandbox_dir = Path(sandbox_dir)
    sandbox_dir.mkdir(parents=True, exist_ok=False)
    observer_copy = sandbox_dir / Path(observer_source).name
    shutil.copy2(observer_source, observer_copy)
    inputs_dir = sandbox_dir / "public_inputs"
    inputs_dir.mkdir()
    copied = []
    for src in public_files:
        dst = inputs_dir / Path(src).name
        shutil.copy2(src, dst)
        copied.append(dst)
    return {
        "sandbox_dir": str(sandbox_dir),
        "observer_copy": observer_copy,
        "inputs_dir": inputs_dir,
        "n_public_files": len(copied),
    }


def inventory_observer_sandbox(sandbox_dir: Path, inputs_dir: Path) -> dict:
    all_files = sorted(
        p.relative_to(sandbox_dir).as_posix()
        for p in sandbox_dir.rglob("*") if p.is_file()
    )
    forbidden_names = [rel for rel in all_files
                       if "truth" in rel.lower() or "private" in rel.lower()]
    public_files, public_hashes, schema_violations = _scan_public_dir(inputs_dir)
    non_input_files = []
    for rel in all_files:
        if rel.startswith("public_inputs/"):
            continue
        full = sandbox_dir / rel
        non_input_files.append({"relative_path": rel, "size_bytes": full.stat().st_size,
                                 "sha256": sha256_file(full)})
    return {
        "file_count": len(all_files),
        "top_level_entries": sorted(p.name for p in sandbox_dir.iterdir()),
        "top_level_files": sorted(p.name for p in sandbox_dir.iterdir() if p.is_file()),
        "non_input_files": non_input_files,
        "public_input_count": len(public_files),
        "public_input_digest_sha256": _file_digest(public_hashes),
        "public_input_schema_violations": schema_violations,
        "forbidden_name_matches": forbidden_names,
    }


def run_subprocess(argv: list, cwd: Path, env: dict, timeout: int = 600) -> dict:
    argv = [str(a) for a in argv]
    started_epoch = time.time()
    proc = subprocess.Popen(argv, cwd=str(cwd), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    pid = proc.pid
    try:
        stdout, stderr = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        stdout, stderr = proc.communicate()
        raise RuntimeError(f"subprocess timed out: {shlex.join(argv)}")
    ended_epoch = time.time()
    return {
        "argv": argv,
        "command": shlex.join(argv),
        "cwd": str(cwd),
        "env": dict(env),
        "pid": pid,
        "returncode": proc.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "started_epoch": started_epoch,
        "ended_epoch": ended_epoch,
        "started_at_utc": epoch_to_iso(started_epoch),
        "ended_at_utc": epoch_to_iso(ended_epoch),
        "duration_seconds": round(ended_epoch - started_epoch, 6),
    }


# ---------------------------------------------------------------------------
# observer stage helper
# ---------------------------------------------------------------------------

def run_observer_stage(run_dir: Path, sandbox_name: str, sub_stage: str,
                       mode: str, module: str, observer_source: Path,
                       runner_source: Path, runner_path: Path, public_dir: Path,
                       private_dir: Path) -> tuple[dict, dict]:
    sandbox_dir = run_dir / sandbox_name
    public_files = sorted(p for p in public_dir.iterdir() if p.is_file())
    built = build_observer_sandbox(sandbox_dir, observer_source, public_files)
    inventory_before = inventory_observer_sandbox(sandbox_dir, built["inputs_dir"])

    observer_copy = built["observer_copy"]
    source_sha = sha256_file(observer_source)
    copy_sha = sha256_file(observer_copy)
    runner_source_sha = sha256_file(runner_source)
    runner_copy_sha = sha256_file(runner_path)
    runner_inside_sandbox = bool(
        runner_path.resolve().parent == sandbox_dir.resolve()
        or sandbox_dir.resolve() in runner_path.resolve().parents)
    private_path_str = str(private_dir.resolve())
    sandbox_resolved = sandbox_dir.resolve()
    private_resolved = private_dir.resolve()
    private_inside_sandbox = (sandbox_resolved == private_resolved or
                              sandbox_resolved in private_resolved.parents)

    env = stage_env()
    argv = [
        sys.executable, "-I", str(runner_path),
        "--sandbox-dir", str(sandbox_dir),
        "--module", module,
        "--mode", mode,
        "--public-dir", "public_inputs",
        "--out", "predictions.json",
    ]
    proc = run_subprocess(argv, cwd=sandbox_dir, env=env)
    out_path = sandbox_dir / "predictions.json"
    if proc["returncode"] != 0 or not out_path.exists():
        raise RuntimeError(
            f"observer stage {sub_stage} failed rc={proc['returncode']}: {proc['stderr']}")
    obs_out = json.loads(out_path.read_text())
    out_sha = sha256_file(out_path)
    out_size = out_path.stat().st_size

    runtime_audit = obs_out["sandbox_audit"]
    observed_matches_pre_run = bool(
        runtime_audit["public_input_count"] == inventory_before["public_input_count"]
        and runtime_audit["public_input_digest_sha256"] ==
        inventory_before["public_input_digest_sha256"]
        and runtime_audit["public_input_schema_violations"] == []
        and not runtime_audit["inventory_at_start"]["contains_truth_or_private"]
        and runtime_audit["harness_file_inside_sandbox"] is False
        and runtime_audit["harness_file_sha256"] == runner_copy_sha
    )
    private_path_in_argv = any(private_path_str in a for a in argv)
    private_path_in_env = any(private_path_str in str(v) for v in env.values())
    private_path_in_cwd = private_path_str in str(sandbox_dir)

    isolation = {
        "sandbox_dir": str(sandbox_dir),
        "observer_source": {"path": str(observer_source), "sha256": source_sha},
        "observer_copy": {"path": str(observer_copy), "sha256": copy_sha,
                          "matches_source": source_sha == copy_sha},
        "runner_source": {"path": str(runner_source), "sha256": runner_source_sha},
        "runner_copy": {"path": str(runner_path), "sha256": runner_copy_sha,
                        "matches_source": runner_source_sha == runner_copy_sha,
                        "inside_sandbox": runner_inside_sandbox},
        "files_before_run": inventory_before,
        "private_dir": str(private_dir),
        "private_dir_inside_sandbox": bool(private_inside_sandbox),
        "private_path_in_argv": bool(private_path_in_argv),
        "private_path_in_env": bool(private_path_in_env),
        "private_path_in_cwd": bool(private_path_in_cwd),
        "observer_runtime_audit": {
            "cwd": obs_out["cwd"],
            "cwd_is_sandbox": obs_out["cwd_is_sandbox"],
            "python_isolated_flag": obs_out["python_isolated_flag"],
            "sys_path": obs_out["sys_path"],
            "sys_path_suspicious_tokens": obs_out["sys_path_suspicious_tokens"],
            "argv_suspicious_tokens": obs_out["argv_suspicious_tokens"],
            "env_suspicious_tokens": obs_out["env_suspicious_tokens"],
            "sandbox_audit": runtime_audit,
            "observed_inputs_match_pre_run_orchestrator": observed_matches_pre_run,
        },
        "isolation_checks_passed": bool(
            source_sha == copy_sha
            and runner_source_sha == runner_copy_sha
            and not runner_inside_sandbox
            and not private_inside_sandbox
            and not private_path_in_argv
            and not private_path_in_env
            and not inventory_before["forbidden_name_matches"]
            and not inventory_before["public_input_schema_violations"]
            and obs_out["cwd_is_sandbox"]
            and obs_out["python_isolated_flag"]
            and not obs_out["argv_suspicious_tokens"]
            and not obs_out["env_suspicious_tokens"]
            and observed_matches_pre_run
        ),
    }

    stage_record = {
        "stage": "predict",
        "sub_stage": sub_stage,
        "subprocess": True,
        "argv": proc["argv"],
        "command": proc["command"],
        "cwd": proc["cwd"],
        "env": proc["env"],
        "pid": proc["pid"],
        "reported_pid": obs_out["pid"],
        "returncode": proc["returncode"],
        "started_at_utc": proc["started_at_utc"],
        "ended_at_utc": proc["ended_at_utc"],
        "started_epoch": proc["started_epoch"],
        "ended_epoch": proc["ended_epoch"],
        "duration_seconds": proc["duration_seconds"],
        "stdout": proc["stdout"],
        "stderr": proc["stderr"],
        "artifacts": [{"path": str(out_path), "sha256": out_sha, "size_bytes": out_size}],
        "observer_output_summary": {
            "mode": obs_out["mode"],
            "module": obs_out["module"],
            "n_predictions": len(obs_out["predictions"]),
            "n_label_shuffle_predictions": len(obs_out["label_shuffle_predictions"]),
            "invariance": obs_out["invariance"],
        },
        "isolation": isolation,
    }
    return stage_record, obs_out


# ---------------------------------------------------------------------------
# bundle / commitment helpers
# ---------------------------------------------------------------------------

def build_predictions_bundle(main_obs: dict, ordered_obs: dict, map_path: Path) -> dict:
    mapping = json.loads(map_path.read_text())
    main_map = mapping["main"]
    ordered_map = mapping["ordered"]

    main_tokens = {p["token"] for p in main_obs["predictions"]}
    ordered_tokens = {p["token"] for p in ordered_obs["predictions"]}
    if main_tokens != set(main_map):
        raise RuntimeError("main observer tokens do not match private token map")
    if ordered_tokens != set(ordered_map):
        raise RuntimeError("ordered observer tokens do not match private token map")

    main_predictions = []
    for rec in main_obs["predictions"]:
        eid = main_map[rec["token"]]
        main_predictions.append({
            "example_id": eid,
            "features": rec["features"],
            "predictions": rec["predictions"],
        })
    main_predictions.sort(key=lambda r: r["example_id"])

    sh_pred_by_token = {p["token"]: p["predictions"]
                        for p in main_obs["label_shuffle_predictions"]}
    if set(sh_pred_by_token) != set(main_map):
        raise RuntimeError("label-shuffle predictions do not cover all main examples")
    label_shuffle_predictions = [
        {"example_id": main_map[token], "predictions": sh_pred_by_token[token]}
        for token in sorted(sh_pred_by_token)
    ]
    label_shuffle_predictions.sort(key=lambda r: r["example_id"])

    ordered_predictions = []
    for rec in ordered_obs["predictions"]:
        eid = ordered_map[rec["token"]]
        ordered_predictions.append({
            "example_id": eid,
            "features": rec["features"],
            "predictions": rec["predictions"],
        })
    ordered_predictions.sort(key=lambda r: r["example_id"])

    def _mismatches(tokens, mapping, prefix=""):
        return [{"example_id": (prefix + mapping[t])} for t in tokens]

    main_inv = main_obs["invariance"]
    ord_inv = ordered_obs["invariance"]
    bundle = {
        "bundle_format": "R4_committed_predictions_v1",
        "main_noports": {
            "predictions": main_predictions,
            "label_shuffle_predictions": label_shuffle_predictions,
            "invariance": {
                "n_checked": main_inv["n_examples_checked"],
                "id_permutation_mismatches": _mismatches(
                    main_inv["id_permutation_mismatch_tokens"], main_map),
                "event_order_mismatches": _mismatches(
                    main_inv["event_order_mismatch_tokens"], main_map),
                "preds_order_mismatches": _mismatches(
                    main_inv["preds_order_mismatch_tokens"], main_map),
                "preds_order_checked": True,
            },
        },
        "ordered_reference": {
            "predictions": ordered_predictions,
            "invariance": {
                "n_checked": ord_inv["n_examples_checked"],
                "id_permutation_mismatches": _mismatches(
                    ord_inv["id_permutation_mismatch_tokens"], ordered_map, prefix="ref-"),
                "event_order_mismatches": _mismatches(
                    ord_inv["event_order_mismatch_tokens"], ordered_map, prefix="ref-"),
                "preds_order_mismatches": [],
                "preds_order_checked": False,
            },
        },
    }
    return bundle


# ---------------------------------------------------------------------------
# legacy audit (unchanged)
# ---------------------------------------------------------------------------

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


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    run_started_epoch = time.time()
    if not PREREG_PATH.exists():
        raise SystemExit("PREREGISTRATION.md missing")
    prereg_sha = sha256_file(PREREG_PATH)

    PROTOCOL_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="r4_protocol_run_")).resolve()
    reports_dir = run_dir / "reports"
    eval_dir = run_dir / "evaluation"
    reports_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)

    timeline = []

    def add_event(event: str, stage: str, pid: int, epoch: float):
        timeline.append({
            "event": event,
            "stage": stage,
            "pid": pid,
            "epoch": epoch,
            "utc": epoch_to_iso(epoch),
        })

    env = stage_env()

    # ---------------- stage 1: generate (fresh subprocess) ----------------
    report_path = reports_dir / "generation_report.json"
    gen_argv = [
        sys.executable, "-I", str(HERE / "stage_generate.py"),
        "--run-dir", str(run_dir),
        "--report", str(report_path),
    ]
    gen_proc = run_subprocess(gen_argv, cwd=HERE, env=env)
    add_event("generate_start", "generate", gen_proc["pid"], gen_proc["started_epoch"])
    add_event("generate_end", "generate", gen_proc["pid"], gen_proc["ended_epoch"])
    if gen_proc["returncode"] != 0:
        raise RuntimeError(f"generator stage failed rc={gen_proc['returncode']}: {gen_proc['stderr']}")
    generation_report = json.loads(report_path.read_text())
    if generation_report["pid"] != gen_proc["pid"]:
        raise RuntimeError("generator reported pid mismatch")
    report_sha = sha256_file(report_path)
    generation_stage = {
        "stage": "generate",
        "subprocess": True,
        "argv": gen_proc["argv"],
        "command": gen_proc["command"],
        "cwd": gen_proc["cwd"],
        "env": gen_proc["env"],
        "pid": gen_proc["pid"],
        "reported_pid": generation_report["pid"],
        "returncode": gen_proc["returncode"],
        "started_at_utc": gen_proc["started_at_utc"],
        "ended_at_utc": gen_proc["ended_at_utc"],
        "started_epoch": gen_proc["started_epoch"],
        "ended_epoch": gen_proc["ended_epoch"],
        "duration_seconds": gen_proc["duration_seconds"],
        "stdout": gen_proc["stdout"],
        "stderr": gen_proc["stderr"],
        "artifacts": [
            {"path": str(report_path), "sha256": report_sha,
             "size_bytes": report_path.stat().st_size},
        ],
        "generation": {
            "n_main": generation_report["n_main"],
            "n_ordered": generation_report["n_ordered"],
            "public_format_counts": generation_report["public_format_counts"],
            "forbidden_metadata_violations": generation_report["forbidden_metadata_violations"],
            "forbidden_text_leaks": generation_report["forbidden_text_leaks"],
            "forbidden_text_tokens_scanned": generation_report["forbidden_text_tokens_scanned"],
            "public_file_counts": generation_report["public_file_counts"],
            "public_digest_sha256": generation_report["public_digest_sha256"],
            "private_files": generation_report["private_files"],
            "public_dir_main": generation_report["public_dir_main"],
            "public_dir_ordered": generation_report["public_dir_ordered"],
            "private_dir": generation_report["private_dir"],
        },
    }

    public_main_dir = Path(generation_report["public_dir_main"])
    public_ordered_dir = Path(generation_report["public_dir_ordered"])
    private_dir = Path(generation_report["private_dir"])
    truth_path = Path(generation_report["private_files"]["truth"]["path"])
    map_path = Path(generation_report["private_files"]["map"]["path"])

    # ---------------- stage 2: predict in isolated sandboxes ---------------
    # The stdlib-only runner lives in an ephemeral harness directory outside the
    # sandboxes; each sandbox contains only the observer module copy + public JSON.
    runner_source = HERE / "observer_sandbox_runner.py"
    harness_dir = run_dir / "observer_harness"
    harness_dir.mkdir(parents=True, exist_ok=True)
    runner_path = harness_dir / "observer_sandbox_runner.py"
    shutil.copy2(runner_source, runner_path)
    main_predict_stage, main_obs = run_observer_stage(
        run_dir, "observer_sandbox_main_noports", "main_noports",
        mode="main", module="observer", observer_source=HERE / "observer.py",
        runner_source=runner_source, runner_path=runner_path,
        public_dir=public_main_dir, private_dir=private_dir)
    add_event("predict_main_start", "predict", main_predict_stage["pid"],
              main_predict_stage["started_epoch"])
    add_event("predict_main_end", "predict", main_predict_stage["pid"],
              main_predict_stage["ended_epoch"])

    ordered_predict_stage, ordered_obs = run_observer_stage(
        run_dir, "observer_sandbox_ordered_reference", "ordered_reference",
        mode="ordered", module="observer_ordered",
        observer_source=HERE / "observer_ordered.py",
        runner_source=runner_source, runner_path=runner_path,
        public_dir=public_ordered_dir, private_dir=private_dir)
    add_event("predict_ordered_start", "predict", ordered_predict_stage["pid"],
              ordered_predict_stage["started_epoch"])
    add_event("predict_ordered_end", "predict", ordered_predict_stage["pid"],
              ordered_predict_stage["ended_epoch"])

    # ---------------- stage 3: commit predictions before reveal ------------
    commit_started_epoch = time.time()
    add_event("commit_start", "commit", os.getpid(), commit_started_epoch)
    bundle = build_predictions_bundle(main_obs, ordered_obs, map_path)
    # Deterministic serialization: prediction lists are sorted by example_id and
    # the remaining dict insertion order comes from the unchanged observer code.
    # sort_keys=False preserves the observer's original feature/prediction key
    # order in evaluator output (results.json byte-identical to Wave-4 run).
    bundle_sha, bundle_size = write_stable_json(BUNDLE_PATH, bundle, sort_keys=False)
    predictions_written_epoch = time.time()

    committed_epoch = time.time()
    commitment = {
        "commitment_format": "R4_pre_reveal_commitment_v1",
        "predictions_filename": "predictions.json",
        "predictions_path_relative_to_commitment": "predictions.json",
        "predictions_sha256": bundle_sha,
        "predictions_size_bytes": bundle_size,
        "hash_algorithm": "sha256",
        "committed_at_utc": epoch_to_iso(committed_epoch),
        "committed_at_epoch": committed_epoch,
        "committed_by_pid": os.getpid(),
        "scope": (
            "full canonical predictions bundle: main_noports predictions + "
            "label-shuffle predictions + invariance diagnostics + "
            "ordered_reference predictions + invariance diagnostics"
        ),
        "protocol_order_prefix": ["generate", "predict", "commit"],
        "evaluator_requires_hash_match_before_truth_read": True,
    }
    commitment_file_sha, commitment_size = write_stable_json(COMMITMENT_PATH, commitment)
    commitment_mtime_ns = COMMITMENT_PATH.stat().st_mtime_ns
    commitment_mtime_epoch = commitment_mtime_ns / 1e9
    readback = json.loads(COMMITMENT_PATH.read_text())
    if readback["predictions_sha256"] != bundle_sha:
        raise RuntimeError("persisted commitment read-back mismatch")
    commit_ended_epoch = time.time()
    add_event("commit_end", "commit", os.getpid(), commit_ended_epoch)

    commit_stage = {
        "stage": "commit",
        "subprocess": False,
        "actor": "orchestrator",
        "pid": os.getpid(),
        "returncode": 0,
        "started_at_utc": epoch_to_iso(commit_started_epoch),
        "ended_at_utc": epoch_to_iso(commit_ended_epoch),
        "started_epoch": commit_started_epoch,
        "ended_epoch": commit_ended_epoch,
        "duration_seconds": round(commit_ended_epoch - commit_started_epoch, 6),
        "inputs": [
            {"path": main_predict_stage["artifacts"][0]["path"],
             "sha256": main_predict_stage["artifacts"][0]["sha256"]},
            {"path": ordered_predict_stage["artifacts"][0]["path"],
             "sha256": ordered_predict_stage["artifacts"][0]["sha256"]},
            {"path": str(map_path), "sha256": generation_report["private_files"]["map"]["sha256"]},
        ],
        "outputs": [
            {"path": str(BUNDLE_PATH), "sha256": bundle_sha, "size_bytes": bundle_size},
            {"path": str(COMMITMENT_PATH), "sha256": commitment_file_sha,
             "size_bytes": commitment_size},
        ],
        "commitment": {
            "path": str(COMMITMENT_PATH),
            "sha256": commitment_file_sha,
            "predictions_sha256": bundle_sha,
            "predictions_size_bytes": bundle_size,
            "committed_at_utc": commitment["committed_at_utc"],
            "committed_at_epoch": committed_epoch,
            "predictions_written_at_epoch": predictions_written_epoch,
            "commitment_file_mtime_ns": commitment_mtime_ns,
            "commitment_file_mtime_epoch": commitment_mtime_epoch,
            "commitment_file_mtime_utc": epoch_to_iso(commitment_mtime_epoch),
            "readback_matches": True,
        },
    }

    # ---------------- stage 4: reveal truth (handoff to evaluator) ---------
    reveal_started_epoch = time.time()
    add_event("reveal_start", "reveal", os.getpid(), reveal_started_epoch)
    if not truth_path.exists():
        raise RuntimeError("private truth file missing before reveal")
    truth_sha_check = sha256_file(truth_path)
    if truth_sha_check != generation_report["private_files"]["truth"]["sha256"]:
        raise RuntimeError("truth file hash changed before reveal")
    commitment_exists_before_reveal = COMMITMENT_PATH.exists()
    commitment_sha_before_reveal = sha256_file(COMMITMENT_PATH)
    reveal_ended_epoch = time.time()
    add_event("reveal_end", "reveal", os.getpid(), reveal_ended_epoch)

    reveal_stage = {
        "stage": "reveal",
        "subprocess": False,
        "actor": "orchestrator",
        "pid": os.getpid(),
        "returncode": 0,
        "started_at_utc": epoch_to_iso(reveal_started_epoch),
        "ended_at_utc": epoch_to_iso(reveal_ended_epoch),
        "started_epoch": reveal_started_epoch,
        "ended_epoch": reveal_ended_epoch,
        "duration_seconds": round(reveal_ended_epoch - reveal_started_epoch, 6),
        "truth_path_handed_to_evaluator": str(truth_path),
        "truth_sha256": truth_sha_check,
        "truth_size_bytes": generation_report["private_files"]["truth"]["size_bytes"],
        "commitment_exists_before_reveal": bool(commitment_exists_before_reveal),
        "commitment_sha256_before_reveal": commitment_sha_before_reveal,
        "commitment_predictions_sha256": bundle_sha,
        "note": (
            "The private truth path is passed only to the evaluator subprocess "
            "launched after the commitment was persisted and read back."
        ),
    }

    # ---------------- stage 5: evaluate (fresh subprocess) -----------------
    eval_out_path = eval_dir / "evaluation.json"
    eval_argv = [
        sys.executable, "-I", str(HERE / "stage_evaluate.py"),
        "--truth", str(truth_path),
        "--predictions", str(BUNDLE_PATH),
        "--commitment", str(COMMITMENT_PATH),
        "--out", str(eval_out_path),
    ]
    eval_proc = run_subprocess(eval_argv, cwd=HERE, env=env)
    add_event("evaluate_start", "evaluate", eval_proc["pid"], eval_proc["started_epoch"])
    add_event("evaluate_end", "evaluate", eval_proc["pid"], eval_proc["ended_epoch"])
    if eval_proc["returncode"] != 0 or not eval_out_path.exists():
        raise RuntimeError(
            f"evaluator stage failed rc={eval_proc['returncode']}: {eval_proc['stderr']}")
    eval_out = json.loads(eval_out_path.read_text())
    if eval_out["pid"] != eval_proc["pid"]:
        raise RuntimeError("evaluator reported pid mismatch")
    eval_out_sha = sha256_file(eval_out_path)
    eval_out_size = eval_out_path.stat().st_size
    verification = eval_out["commitment_verification"]
    evaluator_reported_start_epoch = eval_out["process_started_at_epoch"]
    evaluator_reported_finished_epoch = eval_out["process_finished_at_epoch"]

    if not verification["verified"]:
        raise RuntimeError("evaluator did not verify commitment")
    if not verification["commitment_mtime_before_process_start"]:
        raise RuntimeError("evaluator reports commitment mtime after process start")
    if not verification["verification_completed_before_truth_read"]:
        raise RuntimeError("evaluator did not verify before reading truth")

    timing_checks = {
        "generate_completed_before_predict_started": bool(
            generation_stage["ended_epoch"] <= main_predict_stage["started_epoch"]),
        "predict_main_completed_before_ordered_started": bool(
            main_predict_stage["ended_epoch"] <= ordered_predict_stage["started_epoch"]),
        "predict_completed_before_commit_started": bool(
            ordered_predict_stage["ended_epoch"] <= commit_started_epoch),
        "commitment_written_before_commit_ended": bool(
            predictions_written_epoch <= commit_ended_epoch
            and commitment_mtime_epoch <= commit_ended_epoch),
        "commitment_persisted_before_reveal_started": bool(
            commitment_mtime_epoch <= reveal_started_epoch),
        "commit_completed_before_reveal_started": bool(
            commit_ended_epoch <= reveal_started_epoch),
        "reveal_completed_before_evaluator_started": bool(
            reveal_ended_epoch <= eval_proc["started_epoch"]),
        "commitment_mtime_before_evaluator_launch": bool(
            commitment_mtime_epoch <= eval_proc["started_epoch"]),
        "commitment_mtime_before_evaluator_reported_start": bool(
            commitment_mtime_epoch <= evaluator_reported_start_epoch),
        "evaluator_launch_before_reported_start": bool(
            eval_proc["started_epoch"] <= evaluator_reported_start_epoch),
        "evaluator_reported_start_before_finish": bool(
            evaluator_reported_start_epoch <= evaluator_reported_finished_epoch),
        "verification_completed_before_truth_read": bool(
            verification["verification_completed_before_truth_read"]),
    }
    timing_checks["all_order_checks_passed"] = all(timing_checks.values())

    attestation = {
        "stage": "evaluate",
        "pid": eval_out["pid"],
        "argv": eval_out["argv"],
        "process_started_at_utc": eval_out["process_started_at_utc"],
        "process_started_at_epoch": eval_out["process_started_at_epoch"],
        "process_finished_at_utc": eval_out["process_finished_at_utc"],
        "process_finished_at_epoch": eval_out["process_finished_at_epoch"],
        "commitment_verification": verification,
        "truth_read": eval_out["truth_read"],
        "truth": eval_out["truth"],
        "predictions": eval_out["predictions"],
        "label_shuffle": eval_out["label_shuffle"],
        "comparison": eval_out["comparison"],
    }
    att_sha, att_size = write_pretty_json(ATTESTATION_PATH, attestation)

    evaluate_stage = {
        "stage": "evaluate",
        "subprocess": True,
        "argv": eval_proc["argv"],
        "command": eval_proc["command"],
        "cwd": eval_proc["cwd"],
        "env": eval_proc["env"],
        "pid": eval_proc["pid"],
        "reported_pid": eval_out["pid"],
        "returncode": eval_proc["returncode"],
        "started_at_utc": eval_proc["started_at_utc"],
        "ended_at_utc": eval_proc["ended_at_utc"],
        "started_epoch": eval_proc["started_epoch"],
        "ended_epoch": eval_proc["ended_epoch"],
        "duration_seconds": eval_proc["duration_seconds"],
        "stdout": eval_proc["stdout"],
        "stderr": eval_proc["stderr"],
        "reported_process_started_at_utc": eval_out["process_started_at_utc"],
        "reported_process_started_epoch": evaluator_reported_start_epoch,
        "reported_process_finished_at_utc": eval_out["process_finished_at_utc"],
        "reported_process_finished_epoch": evaluator_reported_finished_epoch,
        "artifacts": [
            {"path": str(eval_out_path), "sha256": eval_out_sha, "size_bytes": eval_out_size},
            {"path": str(ATTESTATION_PATH), "sha256": att_sha, "size_bytes": att_size},
        ],
        "commitment_verification": verification,
        "timing": timing_checks,
    }

    # ---------------- assemble unchanged-schema results.json ---------------
    main_metrics = eval_out["metrics_noports_main"]
    ref_metrics = eval_out["metrics_ordered_reference"]
    label_shuffle = eval_out["label_shuffle"]
    comparison = eval_out["comparison"]

    id_mismatches = (
        bundle["main_noports"]["invariance"]["id_permutation_mismatches"] +
        bundle["ordered_reference"]["invariance"]["id_permutation_mismatches"]
    )
    order_mismatches = (
        bundle["main_noports"]["invariance"]["event_order_mismatches"] +
        bundle["ordered_reference"]["invariance"]["event_order_mismatches"]
    )
    preds_order_mismatches = bundle["main_noports"]["invariance"]["preds_order_mismatches"]
    n_id_checked = (
        bundle["main_noports"]["invariance"]["n_checked"] +
        bundle["ordered_reference"]["invariance"]["n_checked"]
    )
    n_preds_order_checked = bundle["main_noports"]["invariance"]["n_checked"]

    structured_spec = build_structured_spec()
    control_spec = build_control_spec()
    main_truth_count = generation_report["n_main"]
    ordered_truth_count = generation_report["n_ordered"]

    results = {
        "experiment": "R4_wave4_blinded_reconstruction_noports",
        "preregistration": {"path": "PREREGISTRATION.md", "sha256": prereg_sha,
                            "frozen_before_evaluation": True},
        "blinding_checks": {
            "public_format_counts": generation_report["public_format_counts"],
            "forbidden_metadata_violations": generation_report["forbidden_metadata_violations"],
            "forbidden_text_leaks": generation_report["forbidden_text_leaks"],
            "forbidden_text_tokens_scanned": generation_report["forbidden_text_tokens_scanned"],
            "id_permutation_invariance": {
                "n_checked": n_id_checked,
                "mismatches": id_mismatches,
                "invariance_rate": round(1 - len(id_mismatches) / n_id_checked, 4),
            },
            "event_order_invariance": {
                "n_checked": n_id_checked,
                "mismatches": order_mismatches,
                "invariance_rate": round(1 - len(order_mismatches) / n_id_checked, 4),
            },
            "preds_order_invariance_main_noports": {
                "n_checked": n_preds_order_checked,
                "mismatches": preds_order_mismatches,
                "invariance_rate": round(
                    1 - len(preds_order_mismatches) / n_preds_order_checked, 4),
            },
            "label_shuffle_diagnostic": label_shuffle,
            "observer_input_main": "serialized public v2 fabric only (format, event id, label, anonymous unordered preds)",
            "observer_input_reference": "serialized v2 fabric with ordered preds, frozen R2 ordered observer",
            "evaluator_input": "predictions and truth dicts only",
        },
        "dataset_spec": {
            "n_examples_main_noports": main_truth_count,
            "n_examples_structured_noports": len(structured_spec),
            "n_examples_controls_noports": len(control_spec),
            "n_examples_ordered_reference": ordered_truth_count,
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
    results_sha = sha256_file(RESULTS_PATH)
    results_size = RESULTS_PATH.stat().st_size

    # ---------------- protocol log -----------------------------------------
    run_finished_epoch = time.time()
    add_event("results_written", "results", os.getpid(), run_finished_epoch)
    subprocess_stages = [generation_stage, main_predict_stage, ordered_predict_stage,
                         evaluate_stage]
    pids = {
        "generate": generation_stage["pid"],
        "predict_main_noports": main_predict_stage["pid"],
        "predict_ordered_reference": ordered_predict_stage["pid"],
        "evaluate": evaluate_stage["pid"],
    }
    distinct_pids = len(set(pids.values())) == len(pids)

    def _rel_or_abs(path: Path) -> str:
        try:
            return str(Path(path).resolve().relative_to(HERE))
        except ValueError:
            return str(path)

    file_hashes = {
        "preregistration": {"path": str(PREREG_PATH.resolve()), "sha256": prereg_sha},
        "results": {"path": _rel_or_abs(RESULTS_PATH), "sha256": results_sha,
                    "size_bytes": results_size},
        "protocol_artifacts/predictions.json": {
            "path": str(BUNDLE_PATH), "sha256": bundle_sha, "size_bytes": bundle_size},
        "protocol_artifacts/commitment.json": {
            "path": str(COMMITMENT_PATH), "sha256": commitment_file_sha,
            "size_bytes": commitment_size},
        "protocol_artifacts/evaluation_attestation.json": {
            "path": str(ATTESTATION_PATH), "sha256": att_sha, "size_bytes": att_size},
        "generator_report": {"path": str(report_path), "sha256": report_sha},
        "private_truth": {
            "path": _rel_or_abs(truth_path),
            "sha256": generation_report["private_files"]["truth"]["sha256"]},
        "private_map": {
            "path": _rel_or_abs(map_path),
            "sha256": generation_report["private_files"]["map"]["sha256"]},
        "observer_main_output": {
            "path": main_predict_stage["artifacts"][0]["path"],
            "sha256": main_predict_stage["artifacts"][0]["sha256"]},
        "observer_ordered_output": {
            "path": ordered_predict_stage["artifacts"][0]["path"],
            "sha256": ordered_predict_stage["artifacts"][0]["sha256"]},
        "evaluator_output": {
            "path": str(eval_out_path), "sha256": eval_out_sha, "size_bytes": eval_out_size},
        "source_files": {},
    }
    for name in (
        "run_experiment.py", "dataset_spec.py", "stage_generate.py",
        "observer_sandbox_runner.py", "stage_evaluate.py", "generator.py",
        "observer.py", "observer_ordered.py", "evaluator.py", "PREREGISTRATION.md",
    ):
        p = HERE / name
        file_hashes["source_files"][name] = {"path": str(p), "sha256": sha256_file(p)}

    order_checks = {
        "sequence": ["generate", "predict", "commit", "reveal", "evaluate"],
        **timing_checks,
        "all_distinct_subprocess_pids": distinct_pids,
        "commitment_persisted_before_evaluator_started": bool(
            timing_checks["commitment_mtime_before_evaluator_launch"]),
    }
    order_checks["all_order_checks_passed"] = all(
        v for k, v in order_checks.items()
        if isinstance(v, bool)
    )

    protocol_log = {
        "log_format": "R4_protocol_log_v1",
        "experiment": "R4_wave4_blinded_reconstruction_noports",
        "protocol_summary": (
            "Separate fresh Python subprocesses: generator -> isolated observers -> "
            "orchestrator pre-reveal SHA-256 commitment -> truth-reveal evaluator "
            "with hash verification."
        ),
        "order": ["generate", "predict", "commit", "reveal", "evaluate"],
        "orchestrator": {
            "pid": os.getpid(),
            "argv": sys.argv,
            "script": str(Path(__file__).resolve()),
            "started_at_utc": epoch_to_iso(run_started_epoch),
            "started_epoch": run_started_epoch,
            "finished_at_utc": epoch_to_iso(run_finished_epoch),
            "finished_epoch": run_finished_epoch,
        },
        "ephemeral_run_dir": str(run_dir),
        "stages": [
            generation_stage,
            main_predict_stage,
            ordered_predict_stage,
            commit_stage,
            reveal_stage,
            evaluate_stage,
        ],
        "timeline": timeline,
        "subprocess_pids": {
            **pids,
            "distinct_count": len(set(pids.values())),
            "all_distinct": distinct_pids,
        },
        "order_checks": order_checks,
        "commitment": commit_stage["commitment"],
        "isolation_checks": {
            "observer_main_noports": main_predict_stage["isolation"],
            "observer_ordered_reference": ordered_predict_stage["isolation"],
            "observer_received_no_truth_or_private_path": bool(
                main_predict_stage["isolation"]["isolation_checks_passed"]
                and ordered_predict_stage["isolation"]["isolation_checks_passed"]
            ),
            "evaluator_verified_commitment_before_reading_truth": bool(
                verification["verification_completed_before_truth_read"]),
            "evaluator_received_truth_after_commit": bool(
                timing_checks["commitment_mtime_before_evaluator_launch"]
                and timing_checks["reveal_completed_before_evaluator_started"]),
            "evaluator_inputs": {
                "truth_path": str(truth_path),
                "predictions_path": str(BUNDLE_PATH),
                "commitment_path": str(COMMITMENT_PATH),
            },
        },
        "file_hashes": file_hashes,
        "environment": {
            "python": sys.version.split()[0],
            "platform": os.name,
            "stage_env": env,
        },
    }
    write_pretty_json(PROTOCOL_LOG_PATH, protocol_log)

    # Clean up ephemeral PUBLIC/PRIVATE/sandbox directories after hashes are recorded.
    shutil.rmtree(run_dir, ignore_errors=True)

    print(f"wrote {RESULTS_PATH}")
    print(f"wrote {PROTOCOL_LOG_PATH}")
    print(f"main noports n={main_truth_count} (structured {len(structured_spec)}, "
          f"controls {len(control_spec)}); ordered reference n={ordered_truth_count}; "
          f"prereg_sha256={prereg_sha[:16]}...")
    print(f"commitment predictions_sha256={bundle_sha} verified={verification['verified']}")
    print(f"distinct subprocess PIDs={pids} distinct={distinct_pids}")
    print(f"order_checks_passed={order_checks['all_order_checks_passed']} "
          f"isolation_passed={protocol_log['isolation_checks']['observer_received_no_truth_or_private_path']}")
    print(f"results_sha256={results_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
