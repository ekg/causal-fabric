"""W8-H post-reveal blinding reconstruction audit.

Usage: python3 -I audit_blinding.py --run-dir RUN_DIR

Checks, with the revealed salt, that every public_id is reconstructed and every
truth record matches the canonical spec implied by its canonical_index; checks
that without the secret the legacy token formula and canonical-order guesses
are at chance; checks the salt is absent from the public bundle and observer
process surfaces; checks schema/leak scans and the permutation/relabel audit
predictions.  Writes RUN/blinding_audit.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

TOKEN_DOMAIN = "W8H_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W8H_PUBLIC_TOKEN_V1_LEGACY"
CLASS_ORDER = ("P", "R", "S", "I")
TSTAR_CHOICES = (2, 3, 4)
FORBIDDEN_TOKENS = ["W8H_", "P_persist", "R_reattach", "S_shuffle",
                    "I_switch", "truth", "private", "generator", "evaluator",
                    "src_", "pair_index", "canonical_index", "tstar"]
EXPECTED_OBSERVERS = ("untyped", "census1", "motif2", "typed")


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pred_key(rec):
    return tuple(rec["pred_" + o] for o in EXPECTED_OBSERVERS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True)
    args = ap.parse_args()
    run_dir = Path(args.run_dir)
    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    salt_hex = salt_reveal["salt_hex"]
    n_ex = len(public["examples"])
    records = truth["records"]

    # --- with revealed salt: reconstruct public ids and exact truth records ---
    id_matches = 0
    spec_matches = 0
    for pid, tr in records.items():
        split = tr["split"]
        ci = tr["canonical_index"]
        expect_id = sha256_text(f"{TOKEN_DOMAIN}|{salt_hex}|{split}|{ci}")[:16]
        if expect_id == pid:
            id_matches += 1
        exp_class = CLASS_ORDER[ci % 4]
        exp_src = ci // 4
        exp_tstar = TSTAR_CHOICES[exp_src % len(TSTAR_CHOICES)]
        if (tr["class"] == exp_class and tr["source_index"] == exp_src
                and tr["tstar"] == exp_tstar):
            spec_matches += 1

    # --- without the secret: legacy formula + canonical-order guesses ---
    legacy_id_matches = 0
    for i in range(n_ex):
        legacy = sha256_text(f"{LEGACY_TOKEN_DOMAIN}|{i}")[:16]
        if legacy in records:
            legacy_id_matches += 1
    # if the bundle were unshuffled (canonical order), how often would the
    # order guess agree with the revealed truth?
    order_class_matches = 0
    order_exact_spec = 0
    for i, ex in enumerate(public["examples"]):
        tr = records[ex["public_id"]]
        exp_class = CLASS_ORDER[i % 4]
        exp_src = i // 4
        exp_tstar = TSTAR_CHOICES[exp_src % len(TSTAR_CHOICES)]
        if tr["class"] == exp_class:
            order_class_matches += 1
        if (tr["class"] == exp_class and tr["source_index"] == exp_src
                and tr["tstar"] == exp_tstar):
            order_exact_spec += 1
    # chance class agreement = 1/4 = 0.25 (balanced classes)
    order_class_agreement = round(order_class_matches / n_ex, 6)

    # --- salt absence and schema/leak scan ---
    public_text = (run_dir / "public/public_fabrics.json").read_text()
    salt_in_public = salt_hex in public_text
    leak_tokens_found = [t for t in FORBIDDEN_TOKENS if t in public_text]
    forbidden_keys = {"class", "family", "kind", "pair", "pair_id", "seed",
                      "source", "twin", "null", "split", "truth", "private",
                      "generator", "evaluator", "rule", "construction",
                      "lane", "level", "tstar", "continuity"}
    leaked_keys = []
    ids_valid = 0
    for ex in public["examples"]:
        leaked_keys.extend(k for k in ex.keys() if k in forbidden_keys)
        leaked_keys.extend(k for k in ex["fabric"].keys() if k in forbidden_keys)
        evs = ex["fabric"]["events"]
        eids = {e["id"] for e in evs}
        if eids == set(range(len(evs))):
            ids_valid += 1
        for ev in evs:
            leaked_keys.extend(k for k in ev.keys() if k in forbidden_keys)
            if any(p not in eids for p in ev["preds"]):
                leaked_keys.append("bad_pred_ref")
    schema_ok = (not leaked_keys) and (not leak_tokens_found) and (not salt_in_public) \
        and ids_valid == n_ex and public["format"] == "w8h_public_bundle_v1"

    # --- observer process surfaces must not contain the salt ---
    obs_entries = [p for p in protocol.get("processes", [])
                   if p.get("label") in ("observer", "audit_permutation",
                                         "audit_public_id_relabel")]
    surfaces = []
    salt_in_surfaces = False
    for p in obs_entries:
        blob = json.dumps({"command": p.get("command"), "cwd": p.get("cwd"),
                           "env_keys": p.get("env_keys")})
        surfaces.append(blob)
        if salt_hex in blob:
            salt_in_surfaces = True
    iso = protocol.get("isolation_assertions", {})
    sandbox_ok = bool(iso.get("sandbox_files_before_exact")) and not bool(
        iso.get("sandbox_contains_private_dir"))

    # --- permutation / relabel invariance (recomputed here) ---
    def by_id(pred_doc):
        return {r["public_id"]: r for r in pred_doc["predictions"]}

    perm_same = None
    perm_path = run_dir / "audits/permutation/predictions.json"
    if perm_path.exists():
        p_off = by_id(predictions)
        p_perm = by_id(json.loads(perm_path.read_text()))
        same = sum(1 for pid in p_off if pid in p_perm
                   and pred_key(p_off[pid]) == pred_key(p_perm[pid])
                   and p_off[pid]["features"] == p_perm[pid]["features"])
        perm_same = {"same": same, "n": len(p_off), "ok": same == len(p_off)}
    rel_same = None
    rel_path = run_dir / "audits/public_id_relabel/predictions.json"
    map_path = run_dir / "audits/public_id_relabel/public_id_map.json"
    if rel_path.exists() and map_path.exists():
        p_off = by_id(predictions)
        p_rel = by_id(json.loads(rel_path.read_text()))
        rmap = json.loads(map_path.read_text())
        same = 0
        for new_id, old_id in rmap.items():
            if old_id in p_off and new_id in p_rel and \
                    pred_key(p_off[old_id]) == pred_key(p_rel[new_id]):
                same += 1
        rel_same = {"same": same, "n": len(rmap), "ok": same == len(rmap)}

    checks = {
        "salt_reconstruct_public_ids": id_matches == n_ex,
        "salt_reconstruct_truth_specs": spec_matches == n_ex,
        "legacy_public_id_zero_matches": legacy_id_matches == 0,
        "canonical_order_near_chance": 0.15 <= order_class_agreement <= 0.35,
        "salt_absent_from_public": not salt_in_public,
        "salt_absent_from_observer_surfaces": not salt_in_surfaces,
        "schema_leak_scan_clean": schema_ok,
        "sandbox_files_exact_and_no_private": sandbox_ok,
        "permutation_invariance": bool(perm_same and perm_same["ok"]),
        "relabel_invariance": bool(rel_same and rel_same["ok"]),
    }
    out = {
        "format": "w8h_blinding_audit_v1",
        "ok": all(checks.values()),
        "checks": checks,
        "n_examples": n_ex,
        "salt_reconstruction": {
            "public_ids_reconstructed": id_matches,
            "truth_specs_reconstructed": spec_matches,
            "n": n_ex,
        },
        "without_secret": {
            "legacy_domain": LEGACY_TOKEN_DOMAIN,
            "legacy_public_id_matches": legacy_id_matches,
            "canonical_order_class_matches": order_class_matches,
            "canonical_order_class_agreement": order_class_agreement,
            "canonical_order_exact_spec_matches": order_exact_spec,
            "chance_class_agreement": 0.25,
        },
        "schema_scan": {
            "salt_in_public": salt_in_public,
            "leak_tokens_found": leak_tokens_found,
            "leaked_keys": sorted(set(leaked_keys)),
            "valid_id_permutations": ids_valid,
            "n": n_ex,
        },
        "salt_in_observer_surfaces": salt_in_surfaces,
        "permutation": perm_same,
        "relabel": rel_same,
        "artifact_hashes": {
            "public_sha256": sha256_file(run_dir / "public/public_fabrics.json"),
            "truth_sha256": sha256_file(run_dir / "private/truth_private.json"),
            "predictions_sha256": sha256_file(run_dir / "predictions.json"),
            "salt_reveal_sha256": sha256_file(run_dir / "commitment/salt_reveal.json"),
        },
    }
    (run_dir / "blinding_audit.json").write_text(
        json.dumps(out, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"ok": out["ok"], "checks": checks}, sort_keys=True))
    if not out["ok"]:
        raise SystemExit("blinding audit failed")


if __name__ == "__main__":
    main()
