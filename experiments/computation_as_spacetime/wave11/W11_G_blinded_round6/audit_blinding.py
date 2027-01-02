"""W11-G post-reveal blinding reconstruction audit.

Usage: python3 -I audit_blinding.py --run-dir RUN_DIR

Checks, with the revealed salt, that every public_id is reconstructed and every
truth record matches the canonical spec implied by its canonical_index; checks
that without the secret the legacy token formula and canonical-order guesses
are at chance; checks the salt is absent from the public bundle and observer
process surfaces; checks schema/leak scans and permutation/relabel audit
predictions.  Writes RUN/blinding_audit.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

TOKEN_DOMAIN = "W11G_PUBLIC_TOKEN_v1"
LEGACY_TOKEN_DOMAIN = "W11G_PUBLIC_TOKEN_V1_LEGACY"
CLASS_ORDER = ("C", "X", "S", "M")
FORBIDDEN_TOKENS = ["W11G_", "self_maintenance", "catalyst", "template",
                    "truth", "private", "generator", "evaluator",
                    "canonical_index", "source_index"]
FORBIDDEN_KEYS = {"class", "family", "kind", "pair", "pair_id", "seed",
                  "source", "twin", "null", "split", "truth", "private",
                  "generator", "evaluator", "rule", "construction", "pi",
                  "permutation", "template", "repair", "maintenance", "tail",
                  "background", "shadow"}
EXPECTED_OBSERVERS = ("untyped", "census1", "motif2", "flow", "ancprot", "prov")
ALLOWED_KEYS = {"public_id", "world", "format", "focus_id", "events",
                "id", "preds", "sym"}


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
    import generator  # post-reveal audit may reconstruct canonical specs

    public = json.loads((run_dir / "public/public_fabrics.json").read_text())
    truth = json.loads((run_dir / "private/truth_private.json").read_text())
    predictions = json.loads((run_dir / "predictions.json").read_text())
    salt_reveal = json.loads((run_dir / "commitment/salt_reveal.json").read_text())
    protocol = json.loads((run_dir / "protocol_log.json").read_text())
    salt_hex = salt_reveal["salt_hex"]
    n_ex = len(public["examples"])
    records = truth["records"]
    split = truth["split"]
    n_src = truth["n_sources"]
    worlds_by_src = {src: generator.build_canonical(split, src)
                     for src in range(n_src)}

    id_matches = spec_matches = 0
    for pid, tr in records.items():
        split_r = tr["split"]
        ci = tr["canonical_index"]
        if sha256_text(f"{TOKEN_DOMAIN}|{salt_hex}|{split_r}|{ci}")[:16] == pid:
            id_matches += 1
        exp_class = CLASS_ORDER[ci % 4]
        exp_src = ci // 4
        exp_tail = worlds_by_src[exp_src]["C"]["tail_len"]
        exp_n = len(worlds_by_src[exp_src][exp_class]["events"])
        exp_truth = bool(worlds_by_src[exp_src][exp_class]["truth"])
        if (tr["class"] == exp_class and tr["source_index"] == exp_src
                and tr["tail_len"] == exp_tail and tr["n_events"] == exp_n
                and bool(tr["truth"]) == exp_truth):
            spec_matches += 1

    legacy_id_matches = 0
    for i in range(n_ex):
        legacy = sha256_text(f"{LEGACY_TOKEN_DOMAIN}|{i}")[:16]
        if legacy in records:
            legacy_id_matches += 1
    order_class_matches = order_exact_spec = 0
    for i, ex in enumerate(public["examples"]):
        tr = records[ex["public_id"]]
        exp_class = CLASS_ORDER[i % 4]
        exp_src = i // 4
        exp_tail = worlds_by_src[exp_src]["C"]["tail_len"]
        if tr["class"] == exp_class:
            order_class_matches += 1
        if (tr["class"] == exp_class and tr["source_index"] == exp_src
                and tr["tail_len"] == exp_tail):
            order_exact_spec += 1
    order_class_agreement = round(order_class_matches / n_ex, 6)

    public_text = (run_dir / "public/public_fabrics.json").read_text()
    salt_in_public = salt_hex in public_text
    leak_tokens_found = [t for t in FORBIDDEN_TOKENS if t in public_text]
    forbidden_keys = [k for k in FORBIDDEN_KEYS if f'"{k}"' in public_text]
    schema_keys = set()
    for ex in public["examples"]:
        schema_keys.update(ex.keys())
        schema_keys.update(ex["world"].keys())
        for ev in ex["world"]["events"]:
            schema_keys.update(ev.keys())
    schema_clean = (schema_keys <= ALLOWED_KEYS and not leak_tokens_found
                    and not forbidden_keys and not salt_in_public)

    self_report = json.loads((run_dir / "observer_self_report.json").read_text())
    source_audit = protocol.get("observer_source_audit", {})
    salt_in_self_report = salt_hex in json.dumps(self_report)

    def by_id(pred_obj):
        return {r["public_id"]: r for r in pred_obj["predictions"]}

    official = by_id(predictions)
    perm_pred = json.loads((run_dir / "audits/permutation/predictions.json").read_text())
    rel_pred = json.loads(
        (run_dir / "audits/public_id_relabel/predictions.json").read_text())
    rel_map = json.loads(
        (run_dir / "audits/public_id_relabel/public_id_map.json").read_text())
    perm_same = sum(1 for pid in official
                    if pid in by_id(perm_pred) and
                    pred_key(official[pid]) == pred_key(by_id(perm_pred)[pid]))
    rel_same = sum(1 for new_id, old_id in rel_map.items()
                   if new_id in by_id(rel_pred) and
                   pred_key(official[old_id]) == pred_key(by_id(rel_pred)[new_id]))

    checks = {
        "with_salt_public_ids_reconstructed": id_matches == n_ex,
        "with_salt_truth_specs_reconstructed": spec_matches == n_ex,
        "without_salt_legacy_ids_none": legacy_id_matches == 0,
        "without_salt_canonical_class_at_chance":
            0.10 <= order_class_agreement <= 0.40,
        "without_salt_exact_spec_matches_low": order_exact_spec <= 2,
        "salt_absent_public": not salt_in_public,
        "schema_leak_scan_clean": schema_clean,
        "salt_absent_observer_surfaces":
            not salt_in_self_report and
            protocol.get("blinding_design", {}).get("salt_revealed_after_all_observers")
            is True,
        "observer_imports_ok": source_audit.get("imports_ok") is True,
        "observer_forbidden_strings_ok":
            source_audit.get("forbidden_strings_ok") is True,
        "permutation_identical": perm_same == n_ex,
        "public_id_relabel_identical": rel_same == n_ex,
    }
    ok = all(checks.values())
    out = {
        "format": "w11g_blinding_audit_v1",
        "ok": ok,
        "n_examples": n_ex,
        "with_salt_public_id_matches": f"{id_matches}/{n_ex}",
        "with_salt_truth_spec_matches": f"{spec_matches}/{n_ex}",
        "without_salt_legacy_id_matches": legacy_id_matches,
        "without_salt_order_class_agreement": order_class_agreement,
        "without_salt_order_exact_spec_matches": order_exact_spec,
        "salt_in_public": salt_in_public,
        "salt_in_observer_self_report": salt_in_self_report,
        "leak_tokens_found": leak_tokens_found,
        "forbidden_keys_found": forbidden_keys,
        "schema_keys": sorted(schema_keys),
        "permutation_identical": f"{perm_same}/{n_ex}",
        "public_id_relabel_identical": f"{rel_same}/{n_ex}",
        "checks": checks,
    }
    with open(run_dir / "blinding_audit.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, sort_keys=True, indent=1)
        fh.write("\n")
        fh.flush()
    print(json.dumps({"ok": ok, "checks": checks}, sort_keys=True))


if __name__ == "__main__":
    main()
