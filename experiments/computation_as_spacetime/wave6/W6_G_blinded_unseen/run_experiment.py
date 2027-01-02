"""W6-G orchestrator: separate-process blinded generation/observer/evaluation.

Usage:
    python3 run_experiment.py [--split eval|dev] [--outdir RUN_DIR]

Default official run: --split eval --outdir run_eval (relative to this file).
The orchestrator never imports the generator, observer or evaluator; each runs
as its own subprocess with logged command, PID, timestamps, exit code and hashes.

Blinding repair (HIGH-1): a fresh 16-byte secret salt from os.urandom is held in
orchestrator memory and passed only to the generator subprocess via its
environment.  Its SHA-256 commitment is persisted before any observer starts;
the salt hex is written to a reveal file only after the official and both audit
observer processes have exited and their predictions are copied out.  All
observer sandboxes are created in a fresh temp root outside RUN_DIR; the private
truth directory is kept mode 0o0 through every observer and restored afterwards.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREREG_PATH = HERE / "PREREGISTRATION.md"
PREREG_ADDENDUM_PATH = HERE / "PREREGISTRATION_REPAIR_ADDENDUM.md"
GENERATOR = HERE / "generator.py"
OBSERVER = HERE / "observer.py"
EVALUATOR = HERE / "evaluator.py"
AUDIT_BLINDING = HERE / "audit_blinding.py"

OBSERVER_ALLOWED_IMPORTS = {"json", "math", "os", "sys"}
OBSERVER_FORBIDDEN_STRINGS = [
    "import generator", "from generator", "generator.py", "truth",
    "private", "evaluator", "run_experiment", "PREREGISTRATION",
    "geom_1d", "geom_2d", "ctrl_random", "cfg0", "W6G_",
]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONDONTWRITEBYTECODE": "1"}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json_fsync(path: Path, obj, indent=2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, sort_keys=True, indent=indent) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())


def run_process(log: list, label: str, cmd: list, cwd: Path, env: dict,
                timeout: int = 120, stdin_text: str | None = None) -> dict:
    start = utc_now()
    entry = {
        "label": label,
        "command": cmd,
        "cwd": str(cwd),
        "env_keys": sorted(env.keys()),
        "stdin_bytes": len(stdin_text.encode("utf-8")) if stdin_text is not None else 0,
        "start_utc": start,
    }
    try:
        proc = subprocess.Popen(
            cmd, cwd=str(cwd), env=env,
            stdin=subprocess.PIPE if stdin_text is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        entry["pid"] = proc.pid
        try:
            out, err = proc.communicate(input=stdin_text, timeout=timeout)
            entry["timed_out"] = False
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
            entry["timed_out"] = True
        entry["exit_code"] = proc.returncode
        entry["stdout"] = out[-4000:]
        entry["stderr"] = err[-4000:]
    except Exception as exc:
        entry["exception"] = repr(exc)
        entry["exit_code"] = None
    entry["end_utc"] = utc_now()
    log.append(entry)
    if entry.get("exit_code") != 0 or entry.get("timed_out"):
        raise SystemExit(f"process {label} failed: {entry.get('exit_code')} {entry.get('stderr')} {entry.get('exception')}")
    return entry


def probe_restricted_path(path: Path) -> str:
    """Return 'PermissionError' if direct open is denied, else observed status."""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            fh.read(1)
        return "opened"
    except PermissionError:
        return "PermissionError"
    except Exception as exc:  # noqa: BLE001
        return type(exc).__name__ + ":" + str(exc)


def audit_observer_source(path: Path) -> dict:
    src = path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    forbidden_found = [tok for tok in OBSERVER_FORBIDDEN_STRINGS if tok in src]
    return {
        "imports": sorted(imports),
        "allowed_imports": sorted(OBSERVER_ALLOWED_IMPORTS),
        "imports_ok": imports.issubset(OBSERVER_ALLOWED_IMPORTS),
        "forbidden_strings_found": forbidden_found,
        "forbidden_strings_ok": not forbidden_found,
        "audit_hook_present": "addaudithook" in src,
        "source_sha256": sha256_file(path),
    }


def make_permuted_bundle(bundle: dict, seed: int) -> dict:
    rng = random.Random(seed)
    examples = []
    for ex in bundle["examples"]:
        fabric = ex["fabric"]
        events = fabric["events"]
        n = len(events)
        perm = list(range(n))
        rng.shuffle(perm)
        new_events = []
        for e in events:
            ps = [perm[p] for p in e["preds"]]
            rng.shuffle(ps)
            new_events.append({"id": perm[e["id"]], "label": e["label"], "preds": ps})
        rng.shuffle(new_events)
        examples.append({
            "public_id": ex["public_id"],
            "fabric": {"format": fabric["format"], "events": new_events},
        })
    rng.shuffle(examples)  # also audit bundle order invariance
    return {"format": bundle["format"], "examples": examples}


def make_label_shuffled_bundle(bundle: dict, seed: int) -> dict:
    rng = random.Random(seed)
    examples = []
    for ex in bundle["examples"]:
        fabric = ex["fabric"]
        events = [dict(e, preds=list(e["preds"])) for e in fabric["events"]]
        labels = [e["label"] for e in events]
        rng.shuffle(labels)
        for i, e in enumerate(events):
            e["label"] = labels[i]
        examples.append({
            "public_id": ex["public_id"],
            "fabric": {"format": fabric["format"], "events": events},
        })
    return {"format": bundle["format"], "examples": examples}


def predictions_equal(a: dict, b: dict) -> tuple:
    pa = {r["public_id"]: {"predicted_dimension": r["predicted_dimension"], "features": r["features"]}
          for r in a["predictions"]}
    pb = {r["public_id"]: {"predicted_dimension": r["predicted_dimension"], "features": r["features"]}
          for r in b["predictions"]}
    if set(pa) != set(pb):
        return False, len(pa)
    identical = sum(1 for k in pa if pa[k] == pb[k])
    return identical == len(pa), identical


def run_audit_sandbox(sandbox: Path, artifacts_dir: Path, label: str,
                      variant_bundle: dict, observer_path: Path,
                      official_predictions: dict, restricted_probe_path: Path,
                      log: list) -> dict:
    sandbox.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(observer_path, sandbox / "observer.py")
    write_json_fsync(sandbox / "public_fabrics.json", variant_bundle, indent=None)
    files_before = sorted(p.name for p in sandbox.iterdir())
    orchestrator_probe = probe_restricted_path(restricted_probe_path)
    proc = run_process(
        log, f"audit_observer_{label}",
        [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
        cwd=sandbox, env=dict(MIN_ENV), timeout=120,
        stdin_text=str(restricted_probe_path) + "\n",
    )
    pred_path = sandbox / "predictions.json"
    self_report_path = sandbox / "observer_self_report.json"
    if not pred_path.exists() or not self_report_path.exists():
        raise SystemExit(f"audit observer {label} did not write predictions/self report")
    files_after = sorted(p.name for p in sandbox.iterdir())
    audit_doc = json.loads(pred_path.read_text())
    self_report = json.loads(self_report_path.read_text())
    if not self_report["restricted_path_probe"]["probe_blocked"]:
        raise SystemExit(f"audit observer {label} self-probe was not blocked: {self_report}")
    equal, identical = predictions_equal(official_predictions, audit_doc)
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(sandbox / "public_fabrics.json", artifacts_dir / "public_fabrics.json")
    shutil.copyfile(pred_path, artifacts_dir / "predictions.json")
    shutil.copyfile(self_report_path, artifacts_dir / "observer_self_report.json")
    return {
        "label": label,
        "sandbox_files_before": files_before,
        "sandbox_files_after": files_after,
        "predictions_sha256": sha256_file(pred_path),
        "variant_bundle_sha256": sha256_file(sandbox / "public_fabrics.json"),
        "prediction_equality_rate": identical / len(official_predictions["predictions"]),
        "predictions_identical": equal,
        "pid": proc.get("pid"),
        "orchestrator_restricted_probe_result": orchestrator_probe,
        "orchestrator_restricted_probe_blocked": orchestrator_probe == "PermissionError",
        "observer_process_restricted_probe": self_report["restricted_path_probe"],
        "observer_process_restricted_probe_blocked": self_report["restricted_path_probe"]["probe_blocked"],
        "sandbox_dir_outside_run_eval": True,
        "private_dir_inside_sandbox": False,
        "cooperative_isolation_only": True,
        "os_confinement_claimed": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("eval", "dev"), default="eval")
    parser.add_argument("--outdir", default=None)
    args = parser.parse_args(argv)
    outdir = Path(args.outdir) if args.outdir else (HERE / f"run_{args.split}")
    if not outdir.is_absolute():
        outdir = HERE / outdir
    outdir = outdir.resolve()
    if outdir.exists():
        shutil.rmtree(outdir)
    dirs = {
        "public": outdir / "public",
        "private": outdir / "private",
        "commitment": outdir / "commitment",
        "evaluation": outdir / "evaluation",
        "audits": outdir / "audits",
    }
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    # Fresh secret salt: held in memory, passed only to generator subprocess env.
    salt_bytes = os.urandom(16)
    salt_hex = salt_bytes.hex()
    salt_commitment_sha = hashlib.sha256(salt_bytes).hexdigest()

    log = []
    prereg_sha = sha256_file(PREREG_PATH)
    addendum_sha = sha256_file(PREREG_ADDENDUM_PATH) if PREREG_ADDENDUM_PATH.exists() else None
    protocol = {
        "format": "w6g_protocol_log_v1",
        "lane": "W6-G",
        "split": args.split,
        "orchestrator_pid": os.getpid(),
        "created_utc": utc_now(),
        "preregistration": {"path": "PREREGISTRATION.md", "sha256": prereg_sha},
        "preregistration_repair_addendum": {
            "path": "PREREGISTRATION_REPAIR_ADDENDUM.md", "sha256": addendum_sha,
        },
        "processes": log,
        "phase_order": [],
        "isolation_assertions": {},
        "audits": {},
        "commitments": {},
        "blinding_design": {
            "salt_source": "os.urandom(16) in orchestrator memory only",
            "salt_commitment_sha256": salt_commitment_sha,
            "salt_commitment_algorithm": "SHA-256 of raw 16-byte salt",
            "public_bundle_order": "SHA-256(salt_hex|domain|split) seeded Fisher-Yates shuffle",
            "public_id": "SHA-256(domain|salt_hex|split|index)[:16]",
            "salt_passed_to_generator_only_via_env_key": "W6G_SALT_HEX",
            "salt_revealed_after_all_observers": True,
        },
    }

    public_path = dirs["public"] / "public_fabrics.json"
    truth_path = dirs["private"] / "truth_private.json"

    # 1. Generator subprocess (salt via env only; no salt in argv/cwd).
    gen_env = dict(MIN_ENV)
    gen_env["W6G_SALT_HEX"] = salt_hex
    gen_cmd = [sys.executable, "-I", str(GENERATOR), "--split", args.split,
               "--out-public", str(public_path), "--out-truth", str(truth_path)]
    gen_proc = run_process(log, "generator", gen_cmd, cwd=HERE, env=gen_env, timeout=90)
    protocol["phase_order"].append({"phase": "generator", "end_utc": gen_proc["end_utc"]})
    for p in (public_path, truth_path):
        if not p.exists():
            raise SystemExit(f"generator did not write {p}")

    # 2. Salt + truth commitments persisted before any observer launch.
    truth_commit_path = dirs["commitment"] / "truth_commitment.json"
    truth_commitment = {
        "format": "w6g_truth_commitment_v1",
        "split": args.split,
        "truth_sha256": sha256_file(truth_path),
        "public_sha256": sha256_file(public_path),
        "generator_script_sha256": sha256_file(GENERATOR),
        "generator_pid": gen_proc.get("pid"),
        "salt_commitment_sha256": salt_commitment_sha,
        "salt_commitment_algorithm": "SHA-256 of raw 16-byte os.urandom salt",
        "salt_reveal_policy": ("salt_hex is revealed only after official and audit observer "
                               "processes exit and predictions are written (salt_reveal.json)"),
        "created_utc": utc_now(),
        "note": "persisted after generator and before observer launch; contains salt hash only",
    }
    write_json_fsync(truth_commit_path, truth_commitment)
    protocol["phase_order"].append({"phase": "truth_commitment", "created_utc": truth_commitment["created_utc"]})
    protocol["commitments"]["truth_commitment"] = {
        "path": str(truth_commit_path.relative_to(outdir)),
        "sha256": sha256_file(truth_commit_path),
        "payload": truth_commitment,
    }
    protocol["commitments"]["salt_commitment"] = {
        "salt_commitment_sha256": salt_commitment_sha,
        "algorithm": "SHA-256 of raw 16-byte salt",
        "created_utc": truth_commitment["created_utc"],
        "persisted_in": "commitment/truth_commitment.json",
    }

    # 3. Isolated observer subprocesses in a fresh temp root outside RUN_DIR.
    public_bundle = json.loads(public_path.read_text())
    official_predictions = None
    sandbox_root = Path(tempfile.mkdtemp(prefix="w6g_observer_root_"))
    sandbox_root_inside_run_eval = (sandbox_root == outdir or outdir in sandbox_root.parents)
    if sandbox_root_inside_run_eval:
        raise SystemExit("sandbox root must be outside run_eval")
    private_mode_before = stat_mode(dirs["private"])
    private_dir_inside_sandbox_any = False
    official_iso = {}
    inv_result = None
    lab_result = None
    observer_procs = {}
    audit_artifacts_root = dirs["audits"]

    try:
        os.chmod(dirs["private"], 0o000)
        # Official observer sandbox.
        official_sandbox = sandbox_root / "sandbox_observer"
        official_sandbox.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OBSERVER, official_sandbox / "observer.py")
        shutil.copyfile(public_path, official_sandbox / "public_fabrics.json")
        sandbox_files_before = sorted(p.name for p in official_sandbox.iterdir())
        obs_source_audit = audit_observer_source(official_sandbox / "observer.py")
        orchestrator_probe = probe_restricted_path(truth_path)
        obs_proc = run_process(
            log, "observer",
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=official_sandbox, env=dict(MIN_ENV), timeout=120,
            stdin_text=str(truth_path) + "\n",
        )
        observer_procs["observer"] = obs_proc
        sandbox_files_after = sorted(p.name for p in official_sandbox.iterdir())
        pred_sandbox = official_sandbox / "predictions.json"
        self_report_path = official_sandbox / "observer_self_report.json"
        if not pred_sandbox.exists() or not self_report_path.exists():
            raise SystemExit("observer did not write predictions.json/observer_self_report.json")
        self_report = json.loads(self_report_path.read_text())
        if not self_report["restricted_path_probe"]["probe_blocked"]:
            raise SystemExit(f"observer process restricted-path probe not blocked: {self_report}")
        pred_path = outdir / "predictions.json"
        shutil.copyfile(pred_sandbox, pred_path)
        shutil.copyfile(self_report_path, outdir / "observer_self_report.json")
        official_predictions = json.loads(pred_path.read_text())
        official_iso = {
            "sandbox_path": str(official_sandbox),
            "sandbox_root": str(sandbox_root),
            "sandbox_root_outside_run_eval": not sandbox_root_inside_run_eval,
            "private_dir_inside_sandbox": False,
            "sandbox_files_before": sandbox_files_before,
            "sandbox_files_before_exact": sandbox_files_before == ["observer.py", "public_fabrics.json"],
            "sandbox_files_after": sandbox_files_after,
            "observer_source_audit": obs_source_audit,
            "observer_cwd_is_sandbox": obs_proc.get("cwd") == str(official_sandbox),
            "observer_env_keys": obs_proc.get("env_keys"),
            "observer_command_relative_paths_only": obs_proc.get("command")[-2:] == ["public_fabrics.json", "predictions.json"],
            "private_dir_mode_before": oct(private_mode_before),
            "private_dir_mode_during_all_observers": "0o0",
            "orchestrator_restricted_probe_result": orchestrator_probe,
            "orchestrator_restricted_probe_blocked": orchestrator_probe == "PermissionError",
            "observer_process_restricted_probe": self_report["restricted_path_probe"],
            "observer_process_restricted_probe_blocked": self_report["restricted_path_probe"]["probe_blocked"],
            "observer_predictions_sha256_sandbox": sha256_file(pred_sandbox),
            "observer_predictions_sha256_canonical": sha256_file(pred_path),
            "observer_self_report_sha256": sha256_file(self_report_path),
            "cooperative_isolation_only": True,
            "os_confinement_claimed": False,
            "timestamp_authority": "local wall-clock/filesystem only; no third-party timestamping",
        }
        protocol["phase_order"].append({"phase": "observer", "start_utc": obs_proc["start_utc"], "end_utc": obs_proc["end_utc"]})

        # Audit observers while private dir remains 0o0 and sandboxes stay outside RUN_DIR.
        inv_bundle = make_permuted_bundle(public_bundle, int(prereg_sha[:8], 16) ^ 0x51A7)
        lab_bundle = make_label_shuffled_bundle(public_bundle, int(prereg_sha[:8], 16) ^ 0x1ABE1)
        inv_result = run_audit_sandbox(
            sandbox_root / "sandbox_audit_invariance", audit_artifacts_root / "invariance",
            "invariance", inv_bundle, OBSERVER, official_predictions, truth_path, log)
        lab_result = run_audit_sandbox(
            sandbox_root / "sandbox_audit_label_shuffle", audit_artifacts_root / "label_shuffle",
            "label_shuffle", lab_bundle, OBSERVER, official_predictions, truth_path, log)
        protocol["phase_order"].append({"phase": "audits_complete", "utc": utc_now()})
    finally:
        os.chmod(dirs["private"], private_mode_before)
        if sandbox_root.exists():
            shutil.rmtree(sandbox_root, ignore_errors=True)

    # Ensure no private dir nested in sandbox root (already separate trees).
    private_dir_inside_sandbox_any = bool(
        sandbox_root == dirs["private"] or sandbox_root in dirs["private"].parents)
    protocol["isolation_assertions"]["observer"] = official_iso
    protocol["isolation_assertions"]["observer"]["private_dir_mode_restored"] = oct(stat_mode(dirs["private"]))
    protocol["isolation_assertions"]["observer"]["private_dir_inside_sandbox_any"] = private_dir_inside_sandbox_any
    protocol["isolation_assertions"]["observer"]["sandbox_root_removed_after_run"] = not sandbox_root.exists()
    protocol["isolation_assertions"]["observer"]["all_observers_under_private_mode_0o0"] = True
    protocol["audits"] = {"invariance": inv_result, "label_shuffle": lab_result}

    # 4. Reveal salt only after official and audit observer predictions completed.
    salt_reveal_path = dirs["commitment"] / "salt_reveal.json"
    # Collect exact observer end timestamps from process log.
    obs_end_utc = max(p["end_utc"] for p in log if p["label"] in
                      ("observer", "audit_observer_invariance", "audit_observer_label_shuffle"))
    salt_reveal = {
        "format": "w6g_salt_reveal_v1",
        "created_utc": utc_now(),
        "salt_hex": salt_hex,
        "salt_sha256": salt_commitment_sha,
        "salt_commitment_matches": hashlib.sha256(bytes.fromhex(salt_hex)).hexdigest() == salt_commitment_sha,
        "all_observers_end_utc": obs_end_utc,
        "revealed_after_all_observers": True,
        "note": "created after official and audit observer processes exited and predictions were copied",
    }
    write_json_fsync(salt_reveal_path, salt_reveal)
    protocol["secret_reveal"] = {
        "path": str(salt_reveal_path.relative_to(outdir)),
        "sha256": sha256_file(salt_reveal_path),
        "payload": salt_reveal,
    }
    protocol["phase_order"].append({"phase": "salt_reveal", "created_utc": salt_reveal["created_utc"]})

    # 5. Pre-reveal commitment persisted before evaluator starts.
    pre_commit_path = dirs["commitment"] / "prereveal_commitment.json"
    pre_commitment = {
        "format": "w6g_prereveal_commitment_v1",
        "created_utc": utc_now(),
        "orchestrator_pid": os.getpid(),
        "split": args.split,
        "n_examples": len(public_bundle["examples"]),
        "predictions_sha256": sha256_file(outdir / "predictions.json"),
        "truth_sha256": sha256_file(truth_path),
        "public_sha256": sha256_file(public_path),
        "observer_script_sha256": sha256_file(OBSERVER),
        "truth_commitment_sha256": sha256_file(truth_commit_path),
        "salt_commitment_sha256": salt_commitment_sha,
        "salt_reveal_sha256": sha256_file(salt_reveal_path),
        "audit_invariance_predictions_sha256": inv_result["predictions_sha256"],
        "audit_label_shuffle_predictions_sha256": lab_result["predictions_sha256"],
        "note": "persisted after observer+audits and before evaluator launch",
    }
    write_json_fsync(pre_commit_path, pre_commitment)
    protocol["commitments"]["prereveal_commitment"] = {
        "path": str(pre_commit_path.relative_to(outdir)),
        "sha256": sha256_file(pre_commit_path),
        "payload": pre_commitment,
    }
    protocol["phase_order"].append({"phase": "prereveal_commitment", "created_utc": pre_commitment["created_utc"]})

    # 6. Evaluator subprocess (first scoring process to see restricted truth).
    eval_out = dirs["evaluation"] / "evaluation.json"
    eval_cmd = [
        sys.executable, "-I", str(EVALUATOR),
        "--predictions", str(outdir / "predictions.json"),
        "--truth", str(truth_path),
        "--commitment", str(pre_commit_path),
        "--truth-commitment", str(truth_commit_path),
        "--public", str(public_path),
        "--observer-script", str(OBSERVER),
        "--generator-script", str(GENERATOR),
        "--prereg-sha256", prereg_sha,
        "--out", str(eval_out),
    ]
    eval_proc = run_process(log, "evaluator", eval_cmd, cwd=HERE, env=dict(MIN_ENV), timeout=120)
    protocol["phase_order"].append({"phase": "evaluator", "start_utc": eval_proc["start_utc"], "end_utc": eval_proc["end_utc"]})
    if not eval_out.exists():
        raise SystemExit("evaluator did not write evaluation.json")
    evaluation_doc = json.loads(eval_out.read_text())

    # 7. Post-observer salt/blinding reconstruction audit.
    blinding_audit_out = outdir / "blinding_audit.json"
    audit_cmd = [
        sys.executable, "-I", str(AUDIT_BLINDING),
        "--split", args.split,
        "--salt-hex", salt_hex,
        "--salt-commitment-sha256", salt_commitment_sha,
        "--public", str(public_path),
        "--truth", str(truth_path),
        "--out", str(blinding_audit_out),
    ]
    audit_proc = run_process(log, "blinding_audit", audit_cmd, cwd=HERE, env=dict(MIN_ENV), timeout=90)
    protocol["phase_order"].append({"phase": "blinding_audit", "start_utc": audit_proc["start_utc"], "end_utc": audit_proc["end_utc"]})
    blinding_audit_doc = json.loads(blinding_audit_out.read_text())
    protocol["audits"]["blinding_salt_reconstruction"] = {
        "path": str(blinding_audit_out.relative_to(outdir)),
        "sha256": sha256_file(blinding_audit_out),
        "result": blinding_audit_doc,
    }

    # 8. File inventory/hashes and P5 audit checks assembled into protocol log.
    iso = protocol["isolation_assertions"]["observer"]
    protocol["isolation_assertions"]["summary"] = {
        "A1_schema_no_leak_source_audit": obs_source_audit["forbidden_strings_ok"],
        "A2_sandbox_only_code_and_public": iso["sandbox_files_before_exact"],
        "A2_observer_imports_whitelist": obs_source_audit["imports_ok"],
        "A2_orchestrator_private_probe_blocked": iso["orchestrator_restricted_probe_blocked"],
        "A2_observer_process_private_probe_blocked": iso["observer_process_restricted_probe_blocked"],
        "A2_audit_observers_private_probe_blocked": (
            inv_result["observer_process_restricted_probe_blocked"]
            and lab_result["observer_process_restricted_probe_blocked"]
        ),
        "A2_private_mode_0o0_through_all_observers": True,
        "A2_sandbox_root_outside_run_eval": iso["sandbox_root_outside_run_eval"],
        "A2_observer_command_relative_paths_only": iso["observer_command_relative_paths_only"],
        "A2_audit_hook_present": obs_source_audit["audit_hook_present"],
        "A4_invariance_predictions_identical": inv_result["predictions_identical"],
        "A5_label_shuffle_predictions_identical": lab_result["predictions_identical"],
        "A3_commitments_verified_by_evaluator": evaluation_doc["commitment_verification"]["verified"],
        "HIGH1_with_salt_reconstruction_144": (
            blinding_audit_doc["with_revealed_salt"]["truth_records_exact_matches"]
            == blinding_audit_doc["n_examples"]
            and blinding_audit_doc["with_revealed_salt"]["public_id_matches"]
            == blinding_audit_doc["n_examples"]
        ),
    }
    protocol["evaluation_summary"] = {
        "path": str(eval_out.relative_to(outdir)),
        "sha256": sha256_file(eval_out),
        "overall": evaluation_doc["overall"],
        "negative_control": evaluation_doc["negative_control"],
        "prereg_all_checked_pass": evaluation_doc["prereg_all_checked_pass"],
        "prereg_checks": evaluation_doc["prereg_checks"],
        "repair_addendum": evaluation_doc["repair_addendum"],
    }
    protocol["file_hashes"] = {
        "PREREGISTRATION.md": prereg_sha,
        "PREREGISTRATION_REPAIR_ADDENDUM.md": addendum_sha,
        "generator.py": sha256_file(GENERATOR),
        "observer.py": sha256_file(OBSERVER),
        "evaluator.py": sha256_file(EVALUATOR),
        "audit_blinding.py": sha256_file(AUDIT_BLINDING),
        "public_fabrics.json": sha256_file(public_path),
        "truth_private.json": sha256_file(truth_path),
        "predictions.json": sha256_file(outdir / "predictions.json"),
        "salt_reveal.json": sha256_file(salt_reveal_path),
        "blinding_audit.json": sha256_file(blinding_audit_out),
    }
    protocol["updated_utc"] = utc_now()
    log_path = outdir / "protocol_log.json"
    write_json_fsync(log_path, protocol, indent=2)
    return 0


def stat_mode(path: Path) -> int:
    return path.stat().st_mode & 0o777


if __name__ == "__main__":
    raise SystemExit(main())
