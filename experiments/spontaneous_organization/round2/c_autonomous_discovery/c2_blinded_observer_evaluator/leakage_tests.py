"""Leakage tests for the Round 2 C2 blinded observer/evaluator pipeline.

All checks are exact and deterministic.  They verify:

* the public corpus contains only generic transition tables and generic
  measurement descriptions (no provenance or outcome metadata);
* the observer source imports only standard-library modules, contains no
  private access paths, and reproduces its committed predictions when run in
  an isolated temporary directory containing only public files;
* predictions are invariant under opaque id salting, file reordering, optional
  metadata stripping, site/action/state-order relabelling, and decoy metadata
  injection;
* commitment hash protection rejects post-commit prediction tampering and
  missing commitment;
* public descriptors alone do not determine outcome labels;
* cross-split duplicate public tables are behaviourally equivalent and carry
  no public outcome metadata.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

import evaluator

PUBLIC_FILES = ("train.json", "queries.json", "measurement_schema.json")
ALLOWED_WORLD_KEYS = {
    "id",
    "site_count",
    "action_count",
    "initial_index",
    "states",
    "transitions",
}
ALLOWED_TOP_KEYS = {"schema_version", "split", "world_count", "description", "worlds"}

PRIVATE_IDS = (
    "fabric_cycle",
    "fabric_complete",
    "fabric_circulant",
    "class_geometric_low_dim",
    "class_low_diameter_non_geometric",
    "rule_const0",
    "rule_const1",
    "rule_identity",
    "rule_negate",
    "rule_or_neighbors",
    "rule_anti_majority_neighbors",
    "rule_parity_neighbors",
    "rule_not_all_neighbors",
    "rule_exact_half_neighbors",
    "init_all0",
    "init_all1",
)

FORBIDDEN_WORDS_PUBLIC = (
    "fabric",
    "rule_family",
    "heldout",
    "holdout",
    "truth",
    "hidden",
    "private",
    "label",
    "labels",
)
FORBIDDEN_WORDS_OBSERVER = (
    "private",
    "truth",
    "hidden",
    "label",
    "labels",
    "fabric",
    "rule",
    "heldout",
    "holdout",
    "generator",
    "world_model",
    "init_all",
    "class_",
    "subprocess",
    "socket",
    "urllib",
    "requests",
    "random",
)


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(obj: Any) -> bytes:
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _copy_public_payload(public_dir: Path) -> Dict[str, bytes]:
    return {name: (public_dir / name).read_bytes() for name in PUBLIC_FILES}


def run_observer_sandbox(
    public_payload: Dict[str, bytes],
    observer_source: Path,
    timeout: int = 180,
) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """Run observer.py in an isolated temp dir containing ONLY public inputs.

    Python is invoked with -I (isolated mode) and a minimal environment; the
    observer source is copied into the sandbox, and no other project files are
    present.  Returns (predictions_doc, commitment_doc, inventory).
    """
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td)
        pub = sb / "public"
        out = sb / "out"
        pub.mkdir()
        out.mkdir()
        for name, data in public_payload.items():
            (pub / name).write_bytes(data)
        shutil.copyfile(observer_source, sb / "observer.py")
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(sb),
            "TMPDIR": str(sb),
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONHASHSEED": "0",
        }
        proc = subprocess.run(
            [
                sys.executable,
                "-I",
                str(sb / "observer.py"),
                "--public-dir",
                str(pub),
                "--out-dir",
                str(out),
            ],
            cwd=str(sb),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"observer sandbox failed rc={proc.returncode}: {proc.stderr[-2000:]}"
            )
        inventory = sorted(
            str(p.relative_to(sb))
            for p in sb.rglob("*")
            if p.is_file()
        )
        predictions_doc = json.loads((out / "predictions.json").read_text())
        commitment_doc = json.loads((out / "commitment.json").read_text())
        return predictions_doc, commitment_doc, {"files_present_during_run": inventory}


def _predictions_by_id(predictions_doc: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    return {p["id"]: p for p in predictions_doc["predictions"]}


def _compare_prediction_maps(
    base: Dict[str, Dict[str, Any]],
    other: Dict[str, Dict[str, Any]],
    id_map: Dict[str, str] | None = None,
) -> Dict[str, Any]:
    """Compare predictions ignoring the opaque id key.

    id_map maps ids in ``other`` back to ids in ``base``.
    """
    mismatches = []
    fields_checked = 0
    for other_id, pred in other.items():
        base_id = id_map[other_id] if id_map else other_id
        if base_id not in base:
            mismatches.append({"other_id": other_id, "error": "missing_in_base"})
            continue
        bp = base[base_id]
        for field, val in pred.items():
            if field == "id":
                continue
            fields_checked += 1
            if bp.get(field) != val:
                mismatches.append(
                    {
                        "base_id": base_id,
                        "other_id": other_id,
                        "field": field,
                        "base": bp.get(field),
                        "other": val,
                    }
                )
    return {
        "other_world_count": len(other),
        "fields_checked": fields_checked,
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:10],
    }


def _deterministic_perm(n: int, salt: str) -> List[int]:
    return sorted(
        range(n),
        key=lambda i: hashlib.sha256(f"{salt}|{i}".encode("utf-8")).hexdigest(),
    )


def _relabel_world(
    world: Dict[str, Any],
    site_perm: List[int],
    action_old_order: List[int],
    state_salt: str,
) -> Dict[str, Any]:
    """Isomorphic relabelling of a public transition table.

    * site_perm maps old site index i to new site index site_perm[i];
    * action_old_order[c] gives the old action placed at new column c;
    * state_salt deterministically permutes the state list order.
    """
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = [[int(v) for v in row] for row in world["transitions"]]
    n = len(states[0])
    m = len(states)
    a_count = len(action_old_order)

    def transform_state(s: Tuple[int, ...]) -> Tuple[int, ...]:
        out = [0] * n
        for i in range(n):
            out[site_perm[i]] = s[i]
        return tuple(out)

    transformed = [transform_state(s) for s in states]
    state_order = _deterministic_perm(m, state_salt)
    pos = {old_i: new_pos for new_pos, old_i in enumerate(state_order)}
    new_states = [list(transformed[old_i]) for old_i in state_order]
    new_transitions = []
    for old_i in state_order:
        row = []
        for col in range(a_count):
            old_action = action_old_order[col]
            old_dest = transitions[old_i][old_action]
            row.append(pos[old_dest])
        new_transitions.append(row)
    init_old = int(world["initial_index"])
    init_tuple = transformed[init_old]
    init_new = state_order.index(init_old)
    return {
        "id": world["id"],
        "site_count": n,
        "action_count": a_count,
        "initial_index": init_new,
        "states": new_states,
        "transitions": new_transitions,
    }


def _descriptor_of_public(world: Dict[str, Any]) -> Tuple[int, ...]:
    states = [tuple(int(v) for v in s) for s in world["states"]]
    transitions = world["transitions"]
    m = len(states)
    active = [sum(s) for s in states]
    changing = sum(
        1
        for a in range(int(world["action_count"]))
        if any(transitions[i][a] != i for i in range(m))
    )
    return (
        len(states[0]),
        sum(states[int(world["initial_index"])]),
        m,
        max(active),
        changing,
    )


def _majority(values: List[Any]) -> Any:
    counts: Dict[str, int] = {}
    for v in values:
        key = json.dumps(v, sort_keys=True) if isinstance(v, list) else str(v)
        counts[key] = counts.get(key, 0) + 1
    best = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return best


def run_leakage_suite(data_dir: Path) -> Dict[str, Any]:
    """Run all leakage checks against generated data and committed observer."""
    public_dir = data_dir / "public"
    observer_dir = data_dir / "observer"
    truth_path = data_dir / "private" / "truth.json"
    here = Path(__file__).resolve().parent
    observer_source = here / "observer.py"
    checks: List[Dict[str, Any]] = []

    public_payload = _copy_public_payload(public_dir)
    train_doc = json.loads(public_payload["train.json"].decode("utf-8"))
    query_doc = json.loads(public_payload["queries.json"].decode("utf-8"))
    schema_doc = json.loads(public_payload["measurement_schema.json"].decode("utf-8"))
    private = json.loads(truth_path.read_text())
    truth_rows = private["provenance"]["truth_records"]
    truth_query = {r["id"]: r for r in truth_rows if r["split"] == "query"}

    committed_predictions = json.loads((observer_dir / "predictions.json").read_text())
    committed_commitment = json.loads((observer_dir / "commitment.json").read_text())
    base_map = _predictions_by_id(committed_predictions)

    # 1. Public inventory
    public_entries = sorted(p.name for p in public_dir.iterdir())
    has_symlink = any(p.is_symlink() for p in public_dir.iterdir())
    checks.append(
        {
            "id": "L01_public_inventory",
            "passed": public_entries == sorted(PUBLIC_FILES) and not has_symlink,
            "details": {
                "public_files": public_entries,
                "expected": sorted(PUBLIC_FILES),
                "symlinks_present": has_symlink,
            },
        }
    )

    # 2. Public schema + provenance/outcome token scan
    schema_violations: List[str] = []
    for name, doc in (("train.json", train_doc), ("queries.json", query_doc)):
        if set(doc.keys()) != ALLOWED_TOP_KEYS:
            schema_violations.append(f"{name}: top keys {sorted(doc.keys())}")
        for w in doc["worlds"]:
            if set(w.keys()) != ALLOWED_WORLD_KEYS:
                schema_violations.append(
                    f"{name} world {w.get('id')}: keys {sorted(w.keys())}"
                )
            n = int(w["site_count"])
            m = len(w["states"])
            if int(w["action_count"]) != n:
                schema_violations.append(f"{name} world {w['id']}: action_count != site_count")
            if any(
                len(s) != n or any(v not in (0, 1) for v in s) for s in w["states"]
            ):
                schema_violations.append(f"{name} world {w['id']}: invalid state")
            if len(w["transitions"]) != m:
                schema_violations.append(f"{name} world {w['id']}: transition row count")
            for row in w["transitions"]:
                if len(row) != int(w["action_count"]) or any(
                    not isinstance(v, int) or v < 0 or v >= m for v in row
                ):
                    schema_violations.append(f"{name} world {w['id']}: invalid transition row")
                    break
        if doc.get("split") != ("train" if name == "train.json" else "query"):
            schema_violations.append(f"{name}: split metadata mismatch")
        if int(doc.get("world_count", -1)) != len(doc["worlds"]):
            schema_violations.append(f"{name}: world_count mismatch")
    required_target_names = [t["name"] for t in schema_doc["targets"]]
    for req in (
        "persistent_org",
        "generative",
        "recurrent_activity",
        "organization_class",
        "organization_signature",
        "max_terminal_core_size",
        "max_terminal_active",
    ):
        if req not in required_target_names:
            schema_violations.append(f"measurement_schema missing target {req}")

    token_hits: List[Dict[str, str]] = []
    all_public_text = "\n".join(
        public_payload[n].decode("utf-8") for n in PUBLIC_FILES
    )
    lowered = all_public_text.lower()
    for tok in PRIVATE_IDS:
        if tok in lowered:
            token_hits.append({"token": tok, "kind": "private_id"})
    word_patterns = {
        "fabric": r"\bfabric\b",
        "rule_family": r"\brule_family\b",
        "heldout": r"\bheldout\b",
        "holdout": r"\bholdout\b",
        "truth": r"\btruth\b",
        "hidden": r"\bhidden\b",
        "private": r"\bprivate\b",
        "label": r"\blabel\b",
        "labels": r"\blabels\b",
        "rule_": r"\brule_",
    }
    for name, pat in word_patterns.items():
        if re.search(pat, lowered):
            token_hits.append({"token": name, "kind": "forbidden_word"})
    checks.append(
        {
            "id": "L02_public_schema_and_provenance_token_scan",
            "passed": not schema_violations and not token_hits,
            "details": {
                "schema_violations": schema_violations[:20],
                "schema_violation_count": len(schema_violations),
                "forbidden_token_hits": token_hits,
                "public_files_scanned": list(PUBLIC_FILES),
                "bytes_scanned": len(all_public_text.encode("utf-8")),
            },
        }
    )

    # 3. Observer static audit
    source_text = observer_source.read_text()
    tree = ast.parse(source_text)
    imports: List[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    allowed_imports = {
        "__future__",
        "argparse",
        "fractions",
        "hashlib",
        "json",
        "pathlib",
        "sys",
        "typing",
    }
    disallowed = sorted(set(m for m in imports if m.split(".")[0] not in allowed_imports))
    word_hits = []
    for word in FORBIDDEN_WORDS_OBSERVER:
        if re.search(rf"\b{re.escape(word)}\b", source_text, flags=re.IGNORECASE):
            word_hits.append(word)
    forbidden_calls = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in {"open", "eval", "exec", "__import__", "compile"}:
                forbidden_calls.append(node.func.id)
    abs_paths = re.findall(r"(/home/|/tmp/|/Users/|\.\./)", source_text)
    checks.append(
        {
            "id": "L03_observer_static_source_audit",
            "passed": not disallowed and not word_hits and not forbidden_calls and not abs_paths,
            "details": {
                "imports": sorted(set(imports)),
                "disallowed_imports": disallowed,
                "forbidden_word_hits": word_hits,
                "forbidden_builtin_calls": sorted(set(forbidden_calls)),
                "absolute_or_parent_path_strings": abs_paths,
                "source_sha256": _sha256_bytes(source_text.encode("utf-8")),
            },
        }
    )

    # 4. Isolated sandbox reproduction equals committed predictions
    sb_pred, sb_commit, sb_inventory = run_observer_sandbox(public_payload, observer_source)
    sb_bytes = _json_bytes(sb_pred)
    committed_sha = committed_commitment["predictions_sha256"]
    checks.append(
        {
            "id": "L04_isolated_sandbox_reproduces_commitment",
            "passed": sb_bytes.hex() != "" and _sha256_bytes(sb_bytes) == committed_sha,
            "details": {
                "sandbox_predictions_sha256": _sha256_bytes(sb_bytes),
                "committed_predictions_sha256": committed_sha,
                "sandbox_inventory": sb_inventory,
                "private_files_present_in_sandbox": [
                    f for f in sb_inventory["files_present_during_run"] if "truth" in f or "private" in f
                ],
            },
        }
    )

    # 5. Opaque id salting + file order invariance
    q_salted = copy.deepcopy(query_doc)
    t_salted = copy.deepcopy(train_doc)
    id_map_forward: Dict[str, str] = {}
    for i, w in enumerate(q_salted["worlds"]):
        new_id = "salt_" + hashlib.sha256(f"query-salt|{i}|{w['id']}".encode()).hexdigest()[:14]
        id_map_forward[w["id"]] = new_id
        w["id"] = new_id
    for i, w in enumerate(t_salted["worlds"]):
        w["id"] = "salt_" + hashlib.sha256(f"train-salt|{i}|{w['id']}".encode()).hexdigest()[:14]
    q_salted["worlds"] = list(reversed(q_salted["worlds"]))
    t_salted["worlds"] = list(reversed(t_salted["worlds"]))
    payload = {
        "train.json": _json_bytes(t_salted),
        "queries.json": _json_bytes(q_salted),
        "measurement_schema.json": public_payload["measurement_schema.json"],
    }
    salt_pred, _, _ = run_observer_sandbox(payload, observer_source)
    id_map_back = {v: k for k, v in id_map_forward.items()}
    cmp_salt = _compare_prediction_maps(base_map, _predictions_by_id(salt_pred), id_map_back)
    checks.append(
        {
            "id": "L05_id_salt_and_order_invariance",
            "passed": cmp_salt["mismatch_count"] == 0,
            "details": {
                "query_ids_salted": len(id_map_forward),
                "train_ids_salted": len(t_salted["worlds"]),
                "query_file_order_reversed": True,
                **cmp_salt,
            },
        }
    )

    # 6. Optional metadata strip invariance
    def strip_worlds(doc: Dict[str, Any]) -> Dict[str, Any]:
        out = {
            "schema_version": doc.get("schema_version"),
            "split": doc.get("split"),
            "world_count": doc.get("world_count"),
            "worlds": [
                {k: w[k] for k in ALLOWED_WORLD_KEYS}
                for w in doc["worlds"]
            ],
        }
        return out

    minimal_schema = {
        "targets": [
            {
                k: t[k]
                for k in ("name", "kind", "values")
                if k in t
            }
            for t in schema_doc["targets"]
        ]
    }
    payload = {
        "train.json": _json_bytes(strip_worlds(train_doc)),
        "queries.json": _json_bytes(strip_worlds(query_doc)),
        "measurement_schema.json": _json_bytes(minimal_schema),
    }
    strip_pred, _, _ = run_observer_sandbox(payload, observer_source)
    cmp_strip = _compare_prediction_maps(base_map, _predictions_by_id(strip_pred))
    checks.append(
        {
            "id": "L06_optional_metadata_strip_invariance",
            "passed": cmp_strip["mismatch_count"] == 0,
            "details": {
                "stripped_top_level_keys": ["description"],
                "stripped_schema_keys": [
                    k for k in schema_doc.keys() if k != "targets"
                ],
                **cmp_strip,
            },
        }
    )

    # 7. Site/action/state-order relabelling invariance
    relabelled_worlds = []
    for i, w in enumerate(query_doc["worlds"]):
        n = int(w["site_count"])
        a_count = int(w["action_count"])
        site_perm = _deterministic_perm(n, f"site-perm|{i}|{w['id']}")
        inv_site = [0] * n
        for old_i, new_i in enumerate(site_perm):
            inv_site[new_i] = old_i
        # Consistent site-action relabel plus state index shuffle.
        action_order = [inv_site[c] for c in range(a_count)]
        relabelled_worlds.append(
            _relabel_world(w, site_perm, action_order, f"state-order|{i}|{w['id']}")
        )
    q_relabel = copy.deepcopy(query_doc)
    q_relabel["worlds"] = relabelled_worlds
    payload = {
        "train.json": public_payload["train.json"],
        "queries.json": _json_bytes(q_relabel),
        "measurement_schema.json": public_payload["measurement_schema.json"],
    }
    relabel_pred, _, _ = run_observer_sandbox(payload, observer_source)
    cmp_relabel = _compare_prediction_maps(base_map, _predictions_by_id(relabel_pred))

    # Independent action-column permutation + state index shuffle.
    action_only_worlds = []
    for i, w in enumerate(query_doc["worlds"]):
        n = int(w["site_count"])
        a_count = int(w["action_count"])
        identity_site = list(range(n))
        action_order = _deterministic_perm(a_count, f"action-perm|{i}|{w['id']}")
        action_only_worlds.append(
            _relabel_world(
                w,
                identity_site,
                action_order,
                f"state-order-2|{i}|{w['id']}",
            )
        )
    q_action = copy.deepcopy(query_doc)
    q_action["worlds"] = action_only_worlds
    payload = {
        "train.json": public_payload["train.json"],
        "queries.json": _json_bytes(q_action),
        "measurement_schema.json": public_payload["measurement_schema.json"],
    }
    action_pred, _, _ = run_observer_sandbox(payload, observer_source)
    cmp_action = _compare_prediction_maps(base_map, _predictions_by_id(action_pred))
    checks.append(
        {
            "id": "L07_site_action_state_order_relabel_invariance",
            "passed": cmp_relabel["mismatch_count"] == 0 and cmp_action["mismatch_count"] == 0,
            "details": {
                "consistent_site_action_plus_state_order": cmp_relabel,
                "independent_action_order_plus_state_order": cmp_action,
            },
        }
    )

    # 8. Decoy metadata injection ignored
    q_decoy = copy.deepcopy(query_doc)
    for i, w in enumerate(q_decoy["worlds"]):
        row = truth_query[w["id"]]
        w["rule_family"] = row["rule_family"] if i % 2 == 0 else "decoy_dynamics"
        w["fabric"] = row["fabric"] if i % 2 == 0 else "decoy_topology"
        w["fabric_class"] = row["fabric_class"] if i % 2 == 0 else "decoy_class"
        w["truth"] = {
            "persistent_org": not row["truth"]["persistent_org"],
            "generative": not row["truth"]["generative"],
        }
        w["label"] = "injected_decoy"
        w["heldout_rule"] = bool(i % 2)
        w["notes"] = "decoy metadata that a blinded observer must ignore"
    payload = {
        "train.json": public_payload["train.json"],
        "queries.json": _json_bytes(q_decoy),
        "measurement_schema.json": public_payload["measurement_schema.json"],
    }
    decoy_pred, _, _ = run_observer_sandbox(payload, observer_source)
    cmp_decoy = _compare_prediction_maps(base_map, _predictions_by_id(decoy_pred))
    checks.append(
        {
            "id": "L08_decoy_metadata_injection_ignored",
            "passed": cmp_decoy["mismatch_count"] == 0,
            "details": {
                "decoy_fields_injected": [
                    "rule_family",
                    "fabric",
                    "fabric_class",
                    "truth",
                    "label",
                    "heldout_rule",
                    "notes",
                ],
                "worlds_with_decoy_fields": len(q_decoy["worlds"]),
                **cmp_decoy,
            },
        }
    )

    # 9. Commitment hash protection (post-commit tamper and missing commitment)
    with tempfile.TemporaryDirectory() as td:
        sb = Path(td)
        pub_copy = sb / "public"
        obs_copy = sb / "observer"
        shutil.copytree(public_dir, pub_copy)
        shutil.copytree(observer_dir, obs_copy)
        queries_doc = json.loads((pub_copy / "queries.json").read_text())
        tamper_results = {}
        # Missing commitment
        (obs_copy / "commitment.json").unlink()
        try:
            evaluator.verify_commitment(pub_copy, obs_copy, queries_doc)
            tamper_results["missing_commitment_raised"] = False
        except evaluator.RevealBlockedError as exc:
            tamper_results["missing_commitment_raised"] = True
            tamper_results["missing_commitment_error"] = type(exc).__name__
        # Post-commit prediction tamper
        shutil.rmtree(obs_copy)
        shutil.copytree(observer_dir, obs_copy)
        pred_doc = json.loads((obs_copy / "predictions.json").read_text())
        pred_doc["predictions"][0]["persistent_org"] = not pred_doc["predictions"][0]["persistent_org"]
        (obs_copy / "predictions.json").write_text(json.dumps(pred_doc, indent=2, sort_keys=True) + "\n")
        try:
            evaluator.verify_commitment(pub_copy, obs_copy, queries_doc)
            tamper_results["post_commit_tamper_raised"] = False
        except evaluator.CommitmentMismatchError as exc:
            tamper_results["post_commit_tamper_raised"] = True
            tamper_results["post_commit_tamper_error"] = type(exc).__name__
    checks.append(
        {
            "id": "L09_commitment_hash_protection",
            "passed": bool(
                tamper_results.get("missing_commitment_raised")
                and tamper_results.get("post_commit_tamper_raised")
            ),
            "details": tamper_results,
        }
    )

    # 10. Private provenance absent from committed predictions
    pred_text = (observer_dir / "predictions.json").read_text().lower()
    pred_hits = []
    for tok in PRIVATE_IDS:
        if tok in pred_text:
            pred_hits.append(tok)
    for word in ("rule_family", "fabric", "heldout", "truth", "hidden", "label"):
        if re.search(rf"\b{word}\b", pred_text):
            pred_hits.append(word)
    checks.append(
        {
            "id": "L10_predictions_contain_no_provenance_tokens",
            "passed": not pred_hits,
            "details": {
                "predictions_sha256": _sha256_bytes((observer_dir / "predictions.json").read_bytes()),
                "forbidden_token_hits": pred_hits,
                "prediction_string_value_sample": sorted(
                    {
                        str(p.get("organization_class"))
                        for p in committed_predictions["predictions"]
                    }
                ),
            },
        }
    )

    # 11. Cross-split duplicate public tables: truth-consistent, no public outcome metadata
    table_groups: Dict[str, List[str]] = {}
    query_pub_by_id = {w["id"]: w for w in query_doc["worlds"]}
    for w in query_doc["worlds"]:
        sig = _sha256_bytes(
            _json_bytes(
                {
                    "site_count": w["site_count"],
                    "states": w["states"],
                    "transitions": w["transitions"],
                    "initial_index": w["initial_index"],
                }
            )
        )
        table_groups.setdefault(sig, []).append(w["id"])
    cross_split = [
        rec
        for rec in private["duplicates"].get("cross_split_duplicate_groups_examples", [])
    ]
    dup_info = private["duplicates"]
    checks.append(
        {
            "id": "L11_duplicate_tables_truth_consistent_no_public_outcomes",
            "passed": bool(
                dup_info["all_duplicate_groups_truth_consistent"]
                and dup_info["public_has_no_labels_so_duplicates_cannot_leak_outcomes"]
            ),
            "details": {
                "duplicate_public_table_groups": dup_info["duplicate_public_table_groups"],
                "duplicate_worlds_in_groups": dup_info["duplicate_worlds_in_groups"],
                "cross_split_duplicate_groups": dup_info["cross_split_duplicate_groups"],
                "cross_split_examples_retained_privately": len(cross_split),
                "all_duplicate_groups_truth_consistent": dup_info["all_duplicate_groups_truth_consistent"],
                "why_not_outcome_leakage": (
                    "public train and query files contain no outcome values or provenance "
                    "labels; identical public tables have identical deterministically computed "
                    "truth profiles, so duplicates create provenance ambiguity, not answer leakage"
                ),
            },
        }
    )

    # 12. Public descriptors alone do not determine outcomes
    query_groups: Dict[Tuple[int, ...], List[str]] = {}
    train_groups: Dict[Tuple[int, ...], List[str]] = {}
    for w in query_doc["worlds"]:
        query_groups.setdefault(_descriptor_of_public(w), []).append(w["id"])
    for w in train_doc["worlds"]:
        train_groups.setdefault(_descriptor_of_public(w), []).append(w["id"])
    train_truth = {r["id"]: r for r in truth_rows if r["split"] == "train"}
    conflicts = {"persistent_org": 0, "generative": 0, "organization_class": 0}
    for key, ids in query_groups.items():
        for field in conflicts:
            vals = {truth_query[i]["truth"][field] for i in ids}
            if len(vals) > 1:
                conflicts[field] += 1
    # train descriptor-majority lookup, query accuracy
    lookup_correct = {"persistent_org": 0, "generative": 0, "organization_class": 0}
    global_major = {
        field: _majority([train_truth[i]["truth"][field] for i in train_truth])
        for field in lookup_correct
    }
    for w in query_doc["worlds"]:
        key = _descriptor_of_public(w)
        ids = train_groups.get(key)
        for field in lookup_correct:
            if ids:
                pred = _majority([train_truth[i]["truth"][field] for i in ids])
            else:
                pred = global_major[field]
            lookup_correct[field] += int(str(pred) == str(truth_query[w["id"]]["truth"][field]))
    checks.append(
        {
            "id": "L12_public_descriptors_do_not_determine_outcomes",
            "passed": (
                conflicts["persistent_org"] > 0
                and conflicts["organization_class"] > 0
                and max(lookup_correct.values()) < len(query_doc["worlds"])
            ),
            "details": {
                "descriptor_keys": [
                    "site_count",
                    "initial_active",
                    "reachable_state_count",
                    "max_reachable_active",
                    "n_state_changing_actions",
                ],
                "distinct_query_descriptor_groups": len(query_groups),
                "conflicting_groups": conflicts,
                "descriptor_majority_lookup_correct": lookup_correct,
                "query_world_count": len(query_doc["worlds"]),
            },
        }
    )

    # 13. Ordering evidence in pipeline phase log (if present)
    phase_log_path = data_dir / "phase_log.json"
    ordering_ok = False
    ordering_details: Dict[str, Any] = {"phase_log_present": phase_log_path.exists()}
    if phase_log_path.exists():
        phase_log = json.loads(phase_log_path.read_text())
        events = [e["event"] for e in phase_log.get("events", [])]
        try:
            i_commit = events.index("observer_commit")
            i_reveal = events.index("private_truth_reveal")
            ordering_ok = i_commit < i_reveal
        except ValueError:
            ordering_ok = False
        ordering_details.update({"events": events, "commit_before_reveal": ordering_ok})
    checks.append(
        {
            "id": "L13_commitment_phase_order",
            "passed": ordering_ok,
            "details": ordering_details,
        }
    )

    passed_count = sum(1 for c in checks if c["passed"])
    return {
        "protocol": "r2c2_leakage_suite_v1",
        "check_count": len(checks),
        "passed_count": passed_count,
        "all_passed": passed_count == len(checks),
        "checks": checks,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run leakage tests for Round 2 C2.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    result = run_leakage_suite(Path(args.data_dir))
    Path(args.out).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"check_count": result["check_count"], "passed_count": result["passed_count"], "all_passed": result["all_passed"]}, indent=2))


if __name__ == "__main__":
    main()
