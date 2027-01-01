"""Generator (role G) for C4 Round-2 blinded homogeneous discovery.

Writes:
  data/public/L{1,2,3}/train.json      public observations + training target labels
  data/public/L{1,2,3}/queries.json    public observations only (heldout labels sealed)
  data/public/L{1,2,3}/nulls.json      public observations only for matched controls
  data/hidden/train_metadata.json      hidden train rule/topology mapping
  data/hidden/queries_truth.json       sealed query truth + world specs + metadata
  data/hidden/nulls_truth.json         sealed matched-null truth + specs
  data/public_manifest.json            hashes of public files
  data/hidden_manifest.json            hashes of hidden files + generator info

Generator never scores observer predictions.  Query truth is written to the
hidden directory and is not printed or copied until reveal.py is called after
the observer commitment.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
import sys
from typing import Any, Dict, List, Tuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import world as W

DATA = HERE / "data"
PUBLIC = DATA / "public"
HIDDEN = DATA / "hidden"

SEED_GEN = 20270102
SEED_BLIND = 20270103
SEED_RANDOM_RULES = 20270101
HORIZONS = [1, 2, 3]
TARGETS = W.TARGET_NAMES

TRAIN_RULES = ["stay", "all0", "all1", "copy0", "copy1", "flipboth", "swap", "complement", "noisy_stay"]
TRAIN_TOPOLOGIES = ["cycle", "complete"]
N_LIST = [4, 5, 6]
ICS = ["allzero", "one_active"]

HELDOUT_RULES_A = ["voter", "split", "biased_voter", "noisy_copy1", "random_structural_a", "random_structural_b"]
TOPOLOGY_SHIFT_RULES_B = ["stay", "all0", "copy1", "flipboth", "swap", "noisy_stay"]
BOTH_SHIFT_RULES_C = ["voter", "split", "biased_voter"]
TOPOLOGY_N_PAIRS = [["path", 4], ["path", 5], ["path", 6], ["star", 4], ["star", 5], ["star", 6], ["grid2x3", 6], ["K33", 6]]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n")


def spec_to_hidden(spec: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "n": int(spec["n"]),
        "action_count": int(spec["action_count"]),
        "edges_by_action": [[int(u), int(v)] for u, v in spec["edges_by_action"]],
        "initial_state": int(spec["initial_state"]),
        "rule_name": str(spec["rule_name"]),
        "topology": str(spec["topology"]),
        "ic": str(spec.get("ic", "matched")),
        "kernel": W.serialize_kernel(spec["kernel"]),
    }


def spec_from_hidden(h: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "n": int(h["n"]),
        "action_count": int(h["action_count"]),
        "edges_by_action": [tuple(e) for e in h["edges_by_action"]],
        "initial_state": int(h["initial_state"]),
        "rule_name": h["rule_name"],
        "topology": h["topology"],
        "ic": h["ic"],
        "kernel": W.deserialize_kernel(h["kernel"]),
    }


def make_model(spec: Dict[str, Any]) -> W.WorldModel:
    return W.WorldModel(spec["n"], spec["edges_by_action"], spec["initial_state"], spec["kernel"])


def build_train_worlds() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(SEED_GEN)
    blind_rng = random.Random(SEED_BLIND)
    public_entries = []
    hidden_meta = []
    seq = 0
    for rule in TRAIN_RULES:
        for topo in TRAIN_TOPOLOGIES:
            for n in N_LIST:
                for ic in ICS:
                    anchor = rng.randrange(n) if ic == "one_active" else 0
                    spec = W.make_public_spec(n, topo, rule, ic, anchor, blind_rng)
                    model = make_model(spec)
                    analysis = W.analyze_world(model)
                    wid = f"t{seq:04d}"
                    seq += 1
                    obs_by_h = {str(L): W.partial_observation(model, L) for L in HORIZONS}
                    public_entries.append({
                        "id": wid,
                        "obs_by_horizon": obs_by_h,
                        "labels": analysis["truth"],
                    })
                    hidden_meta.append({
                        "id": wid,
                        "rule_name": rule,
                        "rule_family": W.rule_family(rule),
                        "topology": topo,
                        "topology_family": W.topology_family(topo),
                        "n": n,
                        "ic": ic,
                        "anchor": anchor,
                        "spec": spec_to_hidden(spec),
                        "truth": analysis["truth"],
                        "reachable_count": analysis["reachable_count"],
                        "terminal_scc_count": analysis["terminal_scc_count"],
                    })
    rng.shuffle(public_entries)
    return public_entries, hidden_meta


def build_query_definitions() -> List[Dict[str, Any]]:
    defs = []
    # Axis A: rule-shift (heldout rules on train topologies)
    for rule in HELDOUT_RULES_A:
        for topo in TRAIN_TOPOLOGIES:
            for n in N_LIST:
                for ic in ICS:
                    defs.append({"axis": "A_rule_shift", "rule": rule, "topology": topo, "n": n, "ic": ic})
    # Axis B: topology-shift (train rules on heldout topologies)
    for rule in TOPOLOGY_SHIFT_RULES_B:
        for topo, n in TOPOLOGY_N_PAIRS:
            for ic in ICS:
                defs.append({"axis": "B_topology_shift", "rule": rule, "topology": topo, "n": n, "ic": ic})
    # Axis C: both-shift
    for rule in BOTH_SHIFT_RULES_C:
        for topo, n in TOPOLOGY_N_PAIRS:
            for ic in ICS:
                defs.append({"axis": "C_both_shift", "rule": rule, "topology": topo, "n": n, "ic": ic})
    return defs


def build_query_worlds() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    rng = random.Random(SEED_GEN + 17)
    blind_rng = random.Random(SEED_BLIND + 17)
    defs = build_query_definitions()
    q_public = []
    q_hidden = []
    null_public = []
    null_hidden = []
    qseq = 0
    cseq = 0
    for d in defs:
        n = d["n"]
        anchor = rng.randrange(n) if d["ic"] == "one_active" else 0
        spec = W.make_public_spec(n, d["topology"], d["rule"], d["ic"], anchor, blind_rng)
        model = make_model(spec)
        analysis = W.analyze_world(model)
        qid = f"q{qseq:04d}"
        qseq += 1
        obs_by_h = {str(L): W.partial_observation(model, L) for L in HORIZONS}
        q_public.append({"id": qid, "obs_by_horizon": obs_by_h})
        matched_ids = []
        for kind in ("random_reset", "static_identity"):
            cspec = W.make_control_spec(n, spec["edges_by_action"], spec["initial_state"], kind)
            cmodel = make_model(cspec)
            canaly = W.analyze_world(cmodel)
            cid = f"c{cseq:04d}"
            cseq += 1
            matched_ids.append(cid)
            null_public.append({
                "id": cid,
                "obs_by_horizon": {str(L): W.partial_observation(cmodel, L) for L in HORIZONS},
            })
            null_hidden.append({
                "id": cid,
                "matched_query_id": qid,
                "control_kind": kind,
                "n": n,
                "topology": d["topology"],
                "spec": spec_to_hidden(cspec),
                "truth": canaly["truth"],
                "reachable_count": canaly["reachable_count"],
                "terminal_scc_count": canaly["terminal_scc_count"],
            })
        q_hidden.append({
            "id": qid,
            "axis": d["axis"],
            "rule_name": d["rule"],
            "rule_family": W.rule_family(d["rule"]),
            "topology": d["topology"],
            "topology_family": W.topology_family(d["topology"]),
            "n": n,
            "ic": d["ic"],
            "anchor": anchor,
            "matched_null_ids": matched_ids,
            "spec": spec_to_hidden(spec),
            "truth": analysis["truth"],
            "reachable_count": analysis["reachable_count"],
            "terminal_scc_count": analysis["terminal_scc_count"],
            "terminal_sccs_summary": [
                {
                    "size": C["size"],
                    "all_mixed": C["all_mixed"],
                    "core_size": len(C["core_sites"]),
                    "core_comp_size": len(C["core_comp_sites"]),
                    "min_active": C["min_active"],
                    "max_active": C["max_active"],
                }
                for C in analysis["terminal_sccs"]
            ],
        })
    # shuffle public query and null ids independently while preserving hidden mapping ids
    q_ids = [e["id"] for e in q_public]
    random.Random(SEED_BLIND + 31).shuffle(q_ids)
    q_rank = {qid: i for i, qid in enumerate(q_ids)}
    q_public.sort(key=lambda e: q_rank[e["id"]])
    c_ids = [e["id"] for e in null_public]
    random.Random(SEED_BLIND + 37).shuffle(c_ids)
    c_rank = {cid: i for i, cid in enumerate(c_ids)}
    null_public.sort(key=lambda e: c_rank[e["id"]])
    return q_public, q_hidden, null_public, null_hidden


def main() -> None:
    PUBLIC.mkdir(parents=True, exist_ok=True)
    HIDDEN.mkdir(parents=True, exist_ok=True)
    train_entries, train_meta = build_train_worlds()
    q_public, q_hidden, null_public, null_hidden = build_query_worlds()

    # Write per-horizon public files
    for L in HORIZONS:
        ldir = PUBLIC / f"L{L}"
        train_public = [
            {"id": e["id"], "world": e["obs_by_horizon"][str(L)], "labels": e["labels"]}
            for e in train_entries
        ]
        query_public = [
            {"id": e["id"], "world": e["obs_by_horizon"][str(L)]}
            for e in q_public
        ]
        null_public_l = [
            {"id": e["id"], "world": e["obs_by_horizon"][str(L)]}
            for e in null_public
        ]
        write_json(ldir / "train.json", {
            "role": "public_train",
            "horizon": L,
            "target_names": TARGETS,
            "worlds": train_public,
        })
        write_json(ldir / "queries.json", {
            "role": "public_queries",
            "horizon": L,
            "target_names": TARGETS,
            "worlds": query_public,
        })
        write_json(ldir / "nulls.json", {
            "role": "public_matched_nulls",
            "horizon": L,
            "target_names": TARGETS,
            "worlds": null_public_l,
        })

    write_json(HIDDEN / "train_metadata.json", {
        "role": "hidden_train_metadata",
        "seed_gen": SEED_GEN,
        "seed_blind": SEED_BLIND,
        "worlds": train_meta,
    })
    write_json(HIDDEN / "queries_truth.json", {
        "role": "sealed_query_truth",
        "target_names": TARGETS,
        "worlds": q_hidden,
    })
    write_json(HIDDEN / "nulls_truth.json", {
        "role": "sealed_null_truth",
        "target_names": TARGETS,
        "worlds": null_hidden,
    })

    # manifests
    pub_files = sorted(p for p in PUBLIC.rglob("*.json"))
    hid_files = sorted(p for p in HIDDEN.rglob("*.json"))
    pub_manifest = {
        "files": [{"path": str(p.relative_to(DATA)), "sha256": sha256_file(p)} for p in pub_files],
    }
    write_json(DATA / "public_manifest.json", pub_manifest)
    hid_manifest = {
        "files": [{"path": str(p.relative_to(DATA)), "sha256": sha256_file(p)} for p in hid_files],
        "public_manifest_sha256": sha256_file(DATA / "public_manifest.json"),
        "seed_gen": SEED_GEN,
        "seed_blind": SEED_BLIND,
        "seed_random_rules": SEED_RANDOM_RULES,
        "world_counts": {
            "train": len(train_entries),
            "queries": len(q_public),
            "nulls": len(null_public),
        },
    }
    write_json(DATA / "hidden_manifest.json", hid_manifest)

    # Print only public-safe summary and hashes; never hidden truth aggregates.
    train_label_counts = {t: sum(1 for e in train_entries if e["labels"][t]) for t in TARGETS}
    print(json.dumps({
        "public_train_worlds": len(train_entries),
        "public_query_worlds": len(q_public),
        "public_null_worlds": len(null_public),
        "train_public_label_counts": train_label_counts,
        "public_file_count": len(pub_files),
        "hidden_file_count": len(hid_files),
        "public_manifest_sha256": sha256_file(DATA / "public_manifest.json"),
        "hidden_manifest_sha256": sha256_file(DATA / "hidden_manifest.json"),
        "note": "Hidden query/null truth written sealed; not printed. Run observer before reveal.py.",
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
