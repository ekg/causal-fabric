"""Round 2 Program C2 corpus generator (PRIVATE side).

Writes separate public and private corpora from the homogeneous world class in
``world_model.py``:

* public: deterministic transition tables + generic measurement descriptions
  only (no dynamics names, fabric names, split factors, or outcome values);
* private: evaluator truth profile + provenance metadata for post-commitment
  reveal.

The generator role never scores an observer.  In the blinded pipeline
(``run_all.py``) the private truth payload is held in memory until after the
observer has written its committed predictions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import world_model as wm

SCHEMA_VERSION = "r2c2-public-v1"

# Public world keys are deliberately minimal and generic.
PUBLIC_WORLD_KEYS = (
    "id",
    "site_count",
    "action_count",
    "initial_index",
    "states",
    "transitions",
)

SCORED_FIELDS = (
    "reachable_state_count",
    "terminal_scc_count",
    "max_terminal_state_count",
    "terminal_total_states",
    "max_terminal_core_size",
    "max_terminal_union_support",
    "min_terminal_active",
    "max_terminal_active",
    "persistent_org",
    "generative",
    "recurrent_activity",
    "organization_class",
    "organization_signature",
)

MEASUREMENT_SCHEMA: Dict[str, Any] = {
    "schema_version": "r2c2-generic-feature-descriptions-v1",
    "scope": (
        "Generic measurements defined solely on any finite deterministic "
        "action-labelled transition table with binary site states. Public "
        "worlds contain no provenance, split-factor, generated-role or "
        "outcome metadata."
    ),
    "definitions": {
        "state_graph": (
            "Directed graph on the listed reachable states; for each state s and "
            "each action a with transition s->t, include directed edge s->t "
            "(self-loops allowed)."
        ),
        "terminal_class": (
            "A strongly connected component of the state graph with no directed "
            "edge leaving the component; a closed recurrent class."
        ),
        "core_site": (
            "A site coordinate equal to 1 in every state of a terminal class."
        ),
        "union_site": (
            "A site coordinate equal to 1 in at least one state of a terminal class."
        ),
        "active_count": "Number of site coordinates equal to 1 in a state.",
        "initial_active": "Active count of the initial state.",
    },
    "targets": [
        {
            "name": "reachable_state_count",
            "kind": "int",
            "description": "Number of states listed in the public transition table.",
        },
        {
            "name": "terminal_scc_count",
            "kind": "int",
            "description": "Number of terminal classes in the state graph.",
        },
        {
            "name": "max_terminal_state_count",
            "kind": "int",
            "description": "Largest number of states in a single terminal class.",
        },
        {
            "name": "terminal_total_states",
            "kind": "int",
            "description": "Total number of states lying in terminal classes.",
        },
        {
            "name": "max_terminal_core_size",
            "kind": "int",
            "description": "Maximum over terminal classes of the count of core sites.",
        },
        {
            "name": "max_terminal_union_support",
            "kind": "int",
            "description": "Maximum over terminal classes of the count of union sites.",
        },
        {
            "name": "min_terminal_active",
            "kind": "int",
            "description": "Minimum active count over all states in all terminal classes.",
        },
        {
            "name": "max_terminal_active",
            "kind": "int",
            "description": "Maximum active count over all states in all terminal classes.",
        },
        {
            "name": "persistent_org",
            "kind": "bool",
            "description": (
                "True iff at least one terminal class has at least one core site."
            ),
        },
        {
            "name": "generative",
            "kind": "bool",
            "description": (
                "True iff at least one terminal class has a core site and a state "
                "whose active count is strictly greater than initial_active."
            ),
        },
        {
            "name": "recurrent_activity",
            "kind": "bool",
            "description": (
                "True iff some state in a terminal class has positive active count."
            ),
        },
        {
            "name": "organization_class",
            "kind": "enum",
            "values": [
                "extinct",
                "active_noncore",
                "persistent_static",
                "persistent_generative",
            ],
            "description": (
                "extinct if not recurrent_activity; else active_noncore if not "
                "persistent_org; else persistent_static if not generative; else "
                "persistent_generative."
            ),
        },
        {
            "name": "organization_signature",
            "kind": "sorted_list",
            "description": (
                "Sorted list of [size, core_size, union_size, min_active, "
                "max_active] records, one per terminal class."
            ),
        },
    ],
    "invariance_requirements": [
        "Invariant under site-coordinate relabelling paired with action relabelling.",
        "Invariant under arbitrary action-order permutation.",
        "Invariant under state-index-order permutation.",
        "No dependence on world id strings, file order, or optional metadata fields.",
    ],
    "output_contract": {
        "required_per_world_keys": [
            "id",
            "reachable_state_count",
            "terminal_scc_count",
            "max_terminal_state_count",
            "terminal_total_states",
            "max_terminal_core_size",
            "max_terminal_union_support",
            "min_terminal_active",
            "max_terminal_active",
            "persistent_org",
            "generative",
            "recurrent_activity",
            "organization_class",
            "organization_signature",
            "initial_active",
            "diagnostic_features",
        ]
    },
}


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _digest_key(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_worlds() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
    """Build all worlds and split them without using truth for id assignment.

    Returns (train_public, query_public, private_payload).
    Assigns opaque ids by sorting configurations on a stable SHA-256 digest of
    private provenance, so world id order is independent of file order and
    carries no interpretable name.
    """
    configs = wm.world_configurations()
    configs_sorted = sorted(
        configs,
        key=lambda c: (
            _digest_key(
                "r2c2-id-v1|{grid_index}|{fabric}|{n_sites}|{rule}|{init_kind}".format(**c)
            ),
            c["grid_index"],
        ),
    )
    train_worlds: List[Dict[str, Any]] = []
    query_worlds: List[Dict[str, Any]] = []
    truth_records: List[Dict[str, Any]] = []
    homogeneity_checks: List[Dict[str, Any]] = []
    cache: Dict[Tuple[str, int, str, str], Dict[str, Any]] = {}
    equiv_cache: Dict[Tuple[str, int, str], Dict[str, Any]] = {}
    aut_cache: Dict[Tuple[str, int], Dict[str, Any]] = {}
    for seq, cfg in enumerate(configs_sorted):
        wid = f"w{seq:04d}"
        key = (cfg["fabric"], cfg["n_sites"], cfg["rule"], cfg["init_kind"])
        if key not in cache:
            states, transitions, init_idx = wm.build_transition_table(
                cfg["fabric"], cfg["n_sites"], cfg["rule"], cfg["init_kind"]
            )
            cache[key] = {
                "states": states,
                "transitions": transitions,
                "initial_index": init_idx,
            }
        built = cache[key]
        pw = wm.public_world_record(
            wid,
            cfg["n_sites"],
            built["states"],
            built["transitions"],
            built["initial_index"],
        )
        if cfg["split"] == "train":
            train_worlds.append(pw)
        else:
            query_worlds.append(pw)
        truth_records.append(
            wm.world_truth_record(
                pw,
                fabric=cfg["fabric"],
                rule=cfg["rule"],
                init_kind=cfg["init_kind"],
                split=cfg["split"],
            )
        )
        ekey = (cfg["fabric"], cfg["n_sites"], cfg["rule"])
        if ekey not in equiv_cache:
            equiv_cache[ekey] = wm.equivariance_check(*ekey)
        akey = (cfg["fabric"], cfg["n_sites"])
        if akey not in aut_cache:
            aut_cache[akey] = wm.fabric_automorphism_witnesses(*akey)
    for k in sorted(equiv_cache):
        homogeneity_checks.append(equiv_cache[k])
    aut_checks = [aut_cache[k] for k in sorted(aut_cache)]

    # Publicly indistinguishable transition tables: same n/site_count, states,
    # transitions, initial_index but possibly different private provenance.
    # They are genuine behavioural equivalences; the check records that no
    # public outcome metadata is attached to them.
    table_groups: Dict[str, List[Dict[str, Any]]] = {}
    pub_by_id: Dict[str, Dict[str, Any]] = {}
    for w in train_worlds + query_worlds:
        pub_by_id[w["id"]] = w
    for rec in truth_records:
        w = pub_by_id[rec["id"]]
        sig_payload = json.dumps(
            {
                "site_count": w["site_count"],
                "states": w["states"],
                "transitions": w["transitions"],
                "initial_index": w["initial_index"],
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        table_groups.setdefault(_digest_key(sig_payload), []).append(
            {
                "id": rec["id"],
                "split": rec["split"],
                "fabric": rec["fabric"],
                "rule_family": rec["rule_family"],
                "initial_kind": rec["initial_kind"],
                "truth_profile_key": {
                    k: rec["truth"][k]
                    for k in (
                        "persistent_org",
                        "generative",
                        "recurrent_activity",
                        "organization_class",
                        "max_terminal_core_size",
                        "max_terminal_active",
                    )
                },
            }
        )
    duplicate_groups = [g for g in table_groups.values() if len(g) > 1]
    cross_split_duplicate_groups = [
        g
        for g in duplicate_groups
        if len({r["split"] for r in g}) > 1
    ]
    duplicates_truth_consistent = all(
        len(
            {
                json.dumps(r["truth_profile_key"], sort_keys=True)
                for r in g
            }
        )
        == 1
        for g in duplicate_groups
    )
    provenance_summary = {
        "total_worlds": len(truth_records),
        "train_worlds": len(train_worlds),
        "query_worlds": len(query_worlds),
        "sizes": list(wm.ALL_SIZES),
        "train_sizes": list(wm.TRAIN_SIZES),
        "query_sizes": list(wm.QUERY_SIZES),
        "train_rules": list(wm.TRAIN_RULE_IDS),
        "heldout_rules": list(wm.HELDOUT_RULE_IDS),
        "fabrics": list(wm.FABRIC_IDS),
        "fabric_classes": dict(wm.FABRIC_CLASS),
        "initial_states": list(wm.INITIAL_IDS),
        "design": "full factorial over sizes x rules x fabrics x uniform initials",
        "private_truth_record_count": len(truth_records),
        "truth_records": truth_records,
    }
    private_payload = {
        "schema_version": "r2c2-private-truth-v1",
        "provenance": provenance_summary,
        "homogeneity": {
            "equivariance_checks": homogeneity_checks,
            "equivariance_failures_total": sum(
                c["equivariance_failures"] for c in homogeneity_checks
            ),
            "equivariance_triples_total": sum(
                c["checked_state_action_permutation_triples"]
                for c in homogeneity_checks
            ),
            "vertex_transitivity_checks": aut_checks,
            "vertex_transitivity_failures": sum(
                0 if c["witnesses_all_valid_map_0_to_each_site"] else 1
                for c in aut_checks
            ),
        },
        "duplicates": {
            "duplicate_public_table_groups": len(duplicate_groups),
            "duplicate_worlds_in_groups": sum(len(g) for g in duplicate_groups),
            "cross_split_duplicate_groups": len(cross_split_duplicate_groups),
            "cross_split_duplicate_groups_examples": cross_split_duplicate_groups[:5],
            "all_duplicate_groups_truth_consistent": duplicates_truth_consistent,
            "public_has_no_labels_so_duplicates_cannot_leak_outcomes": True,
        },
    }
    return train_worlds, query_worlds, private_payload


def generate_public(data_dir: Path) -> Dict[str, Any]:
    """Write public files only and return the in-memory private reveal payload."""
    public_dir = data_dir / "public"
    public_dir.mkdir(parents=True, exist_ok=True)
    train_worlds, query_worlds, private_payload = build_worlds()
    train_doc = {
        "schema_version": SCHEMA_VERSION,
        "split": "train",
        "world_count": len(train_worlds),
        "description": (
            "Finite deterministic single-site-update transition systems. "
            "Each state is a binary site tuple; action i writes site i. "
            "Transition tables only."
        ),
        "worlds": train_worlds,
    }
    query_doc = {
        "schema_version": SCHEMA_VERSION,
        "split": "query",
        "world_count": len(query_worlds),
        "description": (
            "Finite deterministic single-site-update transition systems. "
            "Each state is a binary site tuple; action i writes site i. "
            "Transition tables only; outcome metadata withheld until after "
            "observer commitment."
        ),
        "worlds": query_worlds,
    }
    (public_dir / "train.json").write_text(
        json.dumps(train_doc, indent=2, sort_keys=True) + "\n"
    )
    (public_dir / "queries.json").write_text(
        json.dumps(query_doc, indent=2, sort_keys=True) + "\n"
    )
    (public_dir / "measurement_schema.json").write_text(
        json.dumps(MEASUREMENT_SCHEMA, indent=2, sort_keys=True) + "\n"
    )
    public_hashes = {
        name: _sha256_file(public_dir / name)
        for name in ("train.json", "queries.json", "measurement_schema.json")
    }
    return {
        "public_dir": str(public_dir),
        "public_hashes": public_hashes,
        "train_world_count": len(train_worlds),
        "query_world_count": len(query_worlds),
        "private_payload": private_payload,
    }


def write_private(private_payload: Dict[str, Any], data_dir: Path) -> Dict[str, str]:
    """Reveal step: materialize private truth after observer commitment."""
    private_dir = data_dir / "private"
    private_dir.mkdir(parents=True, exist_ok=True)
    path = private_dir / "truth.json"
    path.write_text(json.dumps(private_payload, indent=2, sort_keys=True) + "\n")
    return {"truth_path": str(path), "truth_sha256": _sha256_file(path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Round 2 C2 public/private corpora.")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument(
        "--mode",
        choices=("public", "private", "both"),
        default="both",
        help="both is an UNBLINDED standalone convenience; run_all.py runs public, then observer, then private reveal.",
    )
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    info = generate_public(data_dir)
    out = {
        "train_world_count": info["train_world_count"],
        "query_world_count": info["query_world_count"],
        "public_hashes": info["public_hashes"],
    }
    if args.mode in ("private", "both"):
        out.update(write_private(info["private_payload"], data_dir))
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
