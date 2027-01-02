"""W9-H orchestrator: separate-process blinded generation/observer/evaluation.

Usage:
    python3 run_experiment.py [--split eval|dev] [--outdir RUN_DIR]

The orchestrator never imports generator, observer or evaluator; each runs as
its own subprocess with logged command, PID, timestamps, exit code and hashes.
Before any process starts it parses the machine-readable frozen-hash block in
PREREGISTRATION.md and refuses to run unless every frozen implementation file
(including independent_verify.py) matches the preregistered SHA-256.

A fresh 16-byte os.urandom salt is held in orchestrator memory only; its
SHA-256 commitment is persisted before any observer launch and the salt hex is
revealed only after the official and both audit observer processes exit.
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
GENERATOR = HERE / "generator.py"
OBSERVER = HERE / "observer.py"
EVALUATOR = HERE / "evaluator.py"
AUDIT_BLINDING = HERE / "audit_blinding.py"
VERIFIER = HERE / "independent_verify.py"
CALIBRATION = HERE / "frozen_calibration.json"

OBSERVERS = ("untyped", "census1", "motif2", "flow", "anchor2", "anchor4", "prov")
OBSERVER_ALLOWED_IMPORTS = {"json", "math", "os", "sys"}
OBSERVER_FORBIDDEN_STRINGS = [
    "import generator", "from generator", "generator.py", "truth", "private",
    "evaluator", "run_experiment", "PREREGISTRATION", "pair_index",
    "source_index", "W9H_", "shuffle", "reattach", "tstar", "salt",
]
MIN_ENV = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
           "PYTHONDONTWRITEBYTECODE": "1"}
SANDBOX_FILES = ["frozen_calibration.json", "observer.py", "public_fabrics.json"]

FROZEN_BEGIN = "<!-- W9H_FROZEN_HASHES_BEGIN -->"
FROZEN_END = "<!-- W9H_FROZEN_HASHES_END -->"
FROZEN_FILES = ["generator.py", "observer.py", "calibrate.py", "evaluator.py",
                "run_experiment.py", "audit_blinding.py", "independent_verify.py",
                "frozen_calibration.json"]


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json_fsync(path, obj, indent=2) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(obj, sort_keys=True, indent=indent) + "\n"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
        fh.flush()
        os.fsync(fh.fileno())


def load_frozen_hashes(prereg_path) -> dict:
    text = Path(prereg_path).read_text(encoding="utf-8")
    i = text.index(FROZEN_BEGIN) + len(FROZEN_BEGIN)
    j = text.index(FROZEN_END)
    blob = text[i:j].strip()
    if blob.startswith("```"):
        lines = blob.splitlines()
        blob = "\n".join(lines[1:-1])
    return json.loads(blob)


def check_frozen_hashes(prereg_path) -> dict:
    expected = load_frozen_hashes(prereg_path)
    if expected.get("format") != "w9h_frozen_hashes_v1":
        raise SystemExit("bad frozen hash block format")
    actual = {}
    mismatches = []
    for name in FROZEN_FILES:
        p = HERE / name
        actual[name] = sha256_file(p) if p.exists() else None
        exp = expected.get("files", {}).get(name)
        if actual[name] != exp:
            mismatches.append(f"{name}: expected {exp} actual {actual[name]}")
    return {"ok": not mismatches, "mismatches": mismatches,
            "expected": expected.get("files", {}), "actual": actual}


def stat_mode(path) -> int:
    return Path(path).stat().st_mode & 0o777


def run_process(log: list, label: str, cmd: list, cwd: Path, env: dict,
                timeout: int = 900, stdin_text=None) -> dict:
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
    except Exception as exc:  # pragma: no cover
        entry["exception"] = repr(exc)
        entry["exit_code"] = None
    entry["end_utc"] = utc_now()
    log.append(entry)
    if entry.get("exit_code") != 0 or entry.get("timed_out"):
        raise SystemExit(
            f"process {label} failed: exit={entry.get('exit_code')} "
            f"stderr={entry.get('stderr')} exception={entry.get('exception')}")
    return entry


def probe_restricted_path(path) -> str:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            fh.read(1)
        return "opened"
    except PermissionError:
        return "PermissionError"
    except Exception as exc:
        return type(exc).__name__ + ":" + str(exc)


def audit_observer_source(path) -> dict:
    src = Path(path).read_text(encoding="utf-8")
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
            new_events.append({"id": perm[e["id"]], "preds": ps, "sym": e["sym"]})
        rng.shuffle(new_events)
        examples.append({
            "public_id": ex["public_id"],
            "fabric": {
                "format": fabric["format"],
                "focus_id": perm[fabric["focus_id"]],
                "events": new_events,
            },
        })
    rng.shuffle(examples)
    return {"format": bundle["format"], "examples": examples}


def make_relabeled_bundle(bundle: dict, seed: int):
    rng = random.Random(seed)
    examples = []
    new_to_old = {}
    n = len(bundle["examples"])
    seen = set()
    while len(seen) < n:
        seen.add(hashlib.sha256(
            f"W9H_AUDIT_RELABEL|{seed}|{len(seen)}|{rng.random()}"
            .encode()).hexdigest()[:16])
    new_ids = sorted(seen)
    rng.shuffle(new_ids)
    for ex, new_id in zip(bundle["examples"], new_ids):
        new_to_old[new_id] = ex["public_id"]
        examples.append({"public_id": new_id, "fabric": ex["fabric"]})
    rng.shuffle(examples)
    return {"format": bundle["format"], "examples": examples}, new_to_old


def _pred_key(rec: dict) -> tuple:
    return tuple(rec["pred_" + o] for o in OBSERVERS)


def predictions_equal_by_id(a: dict, b: dict):
    pa = {r["public_id"]: r for r in a["predictions"]}
    pb = {r["public_id"]: r for r in b["predictions"]}
    if set(pa) != set(pb):
        return False, 0, len(pa)
    identical = 0
    for k in pa:
        if _pred_key(pa[k]) == _pred_key(pb[k]) and \
                pa[k]["features"] == pb[k]["features"]:
            identical += 1
    return identical == len(pa), identical, len(pa)


def predictions_equal_relabeled(official: dict, audit: dict, new_to_old: dict):
    pa = {r["public_id"]: r for r in official["predictions"]}
    pb = {r["public_id"]: r for r in audit["predictions"]}
    identical = 0
    for new_id, old_id in new_to_old.items():
        if old_id in pa and new_id in pb:
            if _pred_key(pa[old_id]) == _pred_key(pb[new_id]):
                identical += 1
    return identical == len(new_to_old), identical, len(new_to_old)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", choices=["dev", "eval"], default="eval")
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--salt-hex", default=None)
    args = ap.parse_args()
    outdir = Path(args.outdir).resolve()
    if not PREREG_PATH.exists() or not CALIBRATION.exists():
        raise SystemExit("PREREGISTRATION.md and frozen_calibration.json must exist first")
    frozen = check_frozen_hashes(PREREG_PATH)
    if not frozen["ok"]:
        raise SystemExit("frozen implementation hashes do not match PREREGISTRATION.md: "
                         + "; ".join(frozen["mismatches"]))
    prereg_sha = sha256_file(PREREG_PATH)
    calibration_sha = sha256_file(CALIBRATION)
    for sub in ("public", "private", "commitment", "evaluation", "audits/permutation",
                "audits/public_id_relabel"):
        (outdir / sub).mkdir(parents=True, exist_ok=True)
    if args.salt_hex:
        salt_hex = args.salt_hex.lower()
        if len(salt_hex) != 32:
            raise SystemExit("salt-hex must be 32 hex chars")
        salt_source = "explicit --salt-hex (dev/testing only)"
    else:
        salt_hex = os.urandom(16).hex()
        salt_source = "os.urandom(16) in orchestrator memory only"
    salt_commitment_sha = hashlib.sha256(bytes.fromhex(salt_hex)).hexdigest()

    log = []
    protocol = {
        "format": "w9h_protocol_log_v1",
        "lane": "W9-H",
        "split": args.split,
        "orchestrator_pid": os.getpid(),
        "created_utc": utc_now(),
        "preregistration": {"path": "PREREGISTRATION.md", "sha256": prereg_sha},
        "calibration": {"path": "frozen_calibration.json", "sha256": calibration_sha},
        "frozen_hash_check": frozen,
        "verifier_sha256_at_eval_time": sha256_file(VERIFIER),
        "processes": log,
        "phase_order": [],
        "isolation_assertions": {},
        "commitments": {},
        "observer_source_audit": {},
        "audits": {},
        "blinding_design": {
            "salt_source": salt_source,
            "salt_commitment_sha256": salt_commitment_sha,
            "salt_commitment_algorithm": "SHA-256 of raw 16-byte salt",
            "public_bundle_order": ("SHA-256(domain|salt_hex|split|bundle_order) "
                                    "seeded Fisher-Yates shuffle"),
            "public_id": "SHA-256(domain|salt_hex|split|canonical_index)[:16]",
            "salt_passed_to_generator_only_via_env_key": "W9H_SALT_HEX",
            "salt_revealed_after_all_observers": True,
        },
    }

    public_path = outdir / "public" / "public_fabrics.json"
    truth_path = outdir / "private" / "truth_private.json"
    gen_env = dict(MIN_ENV)
    gen_env["W9H_SALT_HEX"] = salt_hex
    gen_cmd = [sys.executable, "-I", str(GENERATOR), "--split", args.split,
               "--out-public", str(public_path), "--out-truth", str(truth_path)]
    gen_proc = run_process(log, "generator", gen_cmd, cwd=HERE, env=gen_env)
    protocol["phase_order"].append({"phase": "generator", "end_utc": gen_proc["end_utc"]})
    for p in (public_path, truth_path):
        if not p.exists():
            raise SystemExit(f"generator did not write {p}")

    truth_commit_path = outdir / "commitment" / "truth_commitment.json"
    truth_commitment = {
        "format": "w9h_truth_commitment_v1",
        "split": args.split,
        "truth_sha256": sha256_file(truth_path),
        "public_sha256": sha256_file(public_path),
        "generator_sha256": sha256_file(GENERATOR),
        "verifier_sha256": sha256_file(VERIFIER),
        "calibration_sha256": calibration_sha,
        "prereg_sha256": prereg_sha,
        "generator_pid": gen_proc.get("pid"),
        "salt_commitment_sha256": salt_commitment_sha,
        "salt_commitment_algorithm": "SHA-256 of raw 16-byte os.urandom salt",
        "salt_reveal_policy": ("salt_hex is revealed only after official and audit "
                               "observer processes exit and predictions are written "
                               "(salt_reveal.json)"),
        "created_utc": utc_now(),
        "note": ("persisted after generator and before observer launch; contains "
                 "salt hash only and the preregistered verifier hash"),
    }
    write_json_fsync(truth_commit_path, truth_commitment)
    protocol["phase_order"].append({"phase": "truth_commitment",
                                    "created_utc": truth_commitment["created_utc"]})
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

    public_bundle = json.loads(public_path.read_text())
    perm_bundle = make_permuted_bundle(public_bundle, 20270901)
    relabel_bundle, relabel_map = make_relabeled_bundle(public_bundle, 20270902)

    sandbox_root = Path(tempfile.mkdtemp(prefix="w9h_observer_root_"))
    if sandbox_root == outdir or outdir in sandbox_root.parents:
        raise SystemExit("sandbox root must be outside run_eval")
    private_mode_before = stat_mode(outdir / "private")
    isolation = {
        "sandbox_root": str(sandbox_root),
        "sandbox_root_outside_run_eval": True,
        "private_dir_mode_before": oct(private_mode_before),
        "private_dir_mode_during_all_observers": "0o0",
        "private_dir_inside_sandbox": False,
    }
    official_iso = {}
    try:
        os.chmod(outdir / "private", 0o000)
        official_sandbox = sandbox_root / "sandbox_observer"
        official_sandbox.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OBSERVER, official_sandbox / "observer.py")
        shutil.copyfile(CALIBRATION, official_sandbox / "frozen_calibration.json")
        shutil.copyfile(public_path, official_sandbox / "public_fabrics.json")
        sandbox_files_before = sorted(p.name for p in official_sandbox.iterdir())
        obs_source_audit = audit_observer_source(official_sandbox / "observer.py")
        orchestrator_probe = probe_restricted_path(truth_path)
        obs_proc = run_process(
            log, "observer",
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=official_sandbox, env=dict(MIN_ENV),
            stdin_text=str(truth_path) + "\n")
        sandbox_files_after = sorted(p.name for p in official_sandbox.iterdir())
        pred_sandbox = official_sandbox / "predictions.json"
        self_report_path = official_sandbox / "observer_self_report.json"
        if not pred_sandbox.exists() or not self_report_path.exists():
            raise SystemExit("observer did not write predictions.json/self_report")
        self_report = json.loads(self_report_path.read_text())
        if self_report.get("restricted_path_probe") != "PermissionError":
            raise SystemExit(f"observer probe not blocked: {self_report}")
        pred_path = outdir / "predictions.json"
        shutil.copyfile(pred_sandbox, pred_path)
        shutil.copyfile(self_report_path, outdir / "observer_self_report.json")
        official_predictions = json.loads(pred_path.read_text())
        official_iso = {
            "sandbox_files_before": sandbox_files_before,
            "sandbox_files_before_exact": sandbox_files_before == SANDBOX_FILES,
            "sandbox_files_after": sandbox_files_after,
            "observer_source_audit": obs_source_audit,
            "observer_cwd_is_sandbox": obs_proc.get("cwd") == str(official_sandbox),
            "observer_env_keys": obs_proc.get("env_keys"),
            "observer_command_relative_paths_only":
                obs_proc.get("command")[-2:] == ["public_fabrics.json", "predictions.json"],
            "orchestrator_restricted_probe_result": orchestrator_probe,
            "orchestrator_restricted_probe_blocked": orchestrator_probe == "PermissionError",
            "observer_process_restricted_probe": self_report.get("restricted_path_probe"),
            "observer_process_restricted_probe_blocked":
                self_report.get("restricted_path_probe") == "PermissionError",
            "sandbox_contains_private_dir": (official_sandbox / "private").exists(),
        }
        protocol["observer_source_audit"] = obs_source_audit

        perm_sandbox = sandbox_root / "sandbox_permutation"
        perm_sandbox.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OBSERVER, perm_sandbox / "observer.py")
        shutil.copyfile(CALIBRATION, perm_sandbox / "frozen_calibration.json")
        write_json_fsync(perm_sandbox / "public_fabrics.json", perm_bundle)
        write_json_fsync(outdir / "audits/permutation/public_fabrics.json", perm_bundle)
        perm_proc = run_process(
            log, "audit_permutation",
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=perm_sandbox, env=dict(MIN_ENV), stdin_text=str(truth_path) + "\n")
        perm_pred = json.loads((perm_sandbox / "predictions.json").read_text())
        perm_self = json.loads((perm_sandbox / "observer_self_report.json").read_text())
        if perm_self.get("restricted_path_probe") != "PermissionError":
            raise SystemExit("permutation audit probe not blocked")
        write_json_fsync(outdir / "audits/permutation/predictions.json", perm_pred)
        write_json_fsync(outdir / "audits/permutation/observer_self_report.json", perm_self)
        perm_eq, perm_same, perm_n = predictions_equal_by_id(official_predictions, perm_pred)
        if not perm_eq:
            raise SystemExit(f"permutation audit predictions differ ({perm_same}/{perm_n})")

        rel_sandbox = sandbox_root / "sandbox_relabel"
        rel_sandbox.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(OBSERVER, rel_sandbox / "observer.py")
        shutil.copyfile(CALIBRATION, rel_sandbox / "frozen_calibration.json")
        write_json_fsync(rel_sandbox / "public_fabrics.json", relabel_bundle)
        write_json_fsync(outdir / "audits/public_id_relabel/public_fabrics.json", relabel_bundle)
        write_json_fsync(outdir / "audits/public_id_relabel/public_id_map.json", relabel_map)
        rel_proc = run_process(
            log, "audit_public_id_relabel",
            [sys.executable, "-I", "observer.py", "public_fabrics.json", "predictions.json"],
            cwd=rel_sandbox, env=dict(MIN_ENV), stdin_text=str(truth_path) + "\n")
        rel_pred = json.loads((rel_sandbox / "predictions.json").read_text())
        rel_self = json.loads((rel_sandbox / "observer_self_report.json").read_text())
        if rel_self.get("restricted_path_probe") != "PermissionError":
            raise SystemExit("relabel audit probe not blocked")
        write_json_fsync(outdir / "audits/public_id_relabel/predictions.json", rel_pred)
        write_json_fsync(outdir / "audits/public_id_relabel/observer_self_report.json", rel_self)
        rel_eq, rel_same, rel_n = predictions_equal_relabeled(
            official_predictions, rel_pred, relabel_map)
        if not rel_eq:
            raise SystemExit(f"relabel audit predictions differ ({rel_same}/{rel_n})")
        isolation.update(official_iso)
        isolation.update({
            "audit_permutation_probe": perm_self.get("restricted_path_probe"),
            "audit_public_id_relabel_probe": rel_self.get("restricted_path_probe"),
            "permutation_identical": f"{perm_same}/{perm_n}",
            "relabel_identical": f"{rel_same}/{rel_n}",
        })
        protocol["isolation_assertions"] = isolation
        protocol["audits"]["permutation"] = {"same": perm_same, "n": perm_n}
        protocol["audits"]["public_id_relabel"] = {"same": rel_same, "n": rel_n}
    finally:
        try:
            os.chmod(outdir / "private", private_mode_before or 0o775)
        except Exception:
            pass
        if sandbox_root.exists():
            shutil.rmtree(sandbox_root, ignore_errors=True)

    # ---- salt reveal (after all observers exited) ----
    obs_entries = [p for p in log if p.get("label") in
                   ("observer", "audit_permutation", "audit_public_id_relabel")]
    observer_end_max = max(p["end_utc"] for p in obs_entries)
    salt_reveal_path = outdir / "commitment" / "salt_reveal.json"
    salt_reveal = {
        "format": "w9h_salt_reveal_v1",
        "split": args.split,
        "salt_hex": salt_hex,
        "salt_sha256": salt_commitment_sha,
        "public_sha256": sha256_file(public_path),
        "revealed_utc": utc_now(),
        "observer_end_max_utc": observer_end_max,
        "note": "salt revealed only after official and both audit observers exited",
    }
    write_json_fsync(salt_reveal_path, salt_reveal)
    protocol["phase_order"].append({"phase": "salt_reveal",
                                    "revealed_utc": salt_reveal["revealed_utc"]})
    protocol["commitments"]["salt_reveal"] = {
        "path": str(salt_reveal_path.relative_to(outdir)),
        "sha256": sha256_file(salt_reveal_path),
    }

    # ---- pre-reveal prediction commitment (before evaluator) ----
    prerev_path = outdir / "commitment" / "prereveal_commitment.json"
    prerev = {
        "format": "w9h_prereveal_commitment_v1",
        "split": args.split,
        "predictions_sha256": sha256_file(outdir / "predictions.json"),
        "public_sha256": sha256_file(public_path),
        "truth_sha256": sha256_file(truth_path),
        "salt_sha256": salt_commitment_sha,
        "salt_reveal_sha256": sha256_file(salt_reveal_path),
        "verifier_sha256": sha256_file(VERIFIER),
        "prereg_sha256": prereg_sha,
        "calibration_sha256": calibration_sha,
        "n_predictions": len(official_predictions["predictions"]),
        "persisted_utc": utc_now(),
        "note": ("persisted after salt reveal and before evaluator start; binds "
                 "predictions, public, truth, salt commitment, verifier hash and "
                 "prereg/calibration"),
    }
    write_json_fsync(prerev_path, prerev)
    protocol["phase_order"].append({"phase": "prereveal_commitment",
                                    "persisted_utc": prerev["persisted_utc"]})
    protocol["commitments"]["prereveal_commitment"] = {
        "path": str(prerev_path.relative_to(outdir)),
        "sha256": sha256_file(prerev_path),
        "payload": prerev,
    }
    write_json_fsync(outdir / "protocol_log.json", protocol)

    eval_proc = run_process(
        log, "evaluator",
        [sys.executable, "-I", str(EVALUATOR), "--run-dir", str(outdir)],
        cwd=HERE, env=dict(MIN_ENV))
    protocol["phase_order"].append({"phase": "evaluator", "end_utc": eval_proc["end_utc"]})

    audit_proc = run_process(
        log, "audit_blinding",
        [sys.executable, "-I", str(AUDIT_BLINDING), "--run-dir", str(outdir)],
        cwd=HERE, env=dict(MIN_ENV))
    protocol["phase_order"].append({"phase": "audit_blinding", "end_utc": audit_proc["end_utc"]})
    protocol["phase_order"].append({"phase": "complete", "completed_utc": utc_now()})

    art = {}
    for rel in ("public/public_fabrics.json", "private/truth_private.json",
                "predictions.json", "observer_self_report.json",
                "commitment/truth_commitment.json", "commitment/salt_reveal.json",
                "commitment/prereveal_commitment.json",
                "evaluation/evaluation.json", "blinding_audit.json",
                "audits/permutation/predictions.json",
                "audits/public_id_relabel/predictions.json"):
        p = outdir / rel
        if p.exists():
            art[rel] = sha256_file(p)
    protocol["artifact_hashes_final"] = art
    protocol["processes"] = log
    write_json_fsync(outdir / "protocol_log.json", protocol)
    print(json.dumps({
        "outdir": str(outdir),
        "split": args.split,
        "n_examples": len(public_bundle["examples"]),
        "processes": len(log),
        "frozen_hashes_ok": frozen["ok"],
        "isolation_ok": True,
        "evaluation_sha256": art.get("evaluation/evaluation.json"),
        "protocol_log_sha256": sha256_file(outdir / "protocol_log.json"),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
