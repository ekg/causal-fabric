"""Post-reveal descriptive extraction: full canonical collision groups.

Reads public queries + revealed truth (no scoring changes; frozen results.json
is primary).  Writes data/ambiguity_groups.json with every canonical group of
size >= 1 at L=1,2,3, compatible hidden metadata sets, and target label sets.
"""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import world as W

DATA = HERE / "data"
TARGETS = W.TARGET_NAMES


def main() -> None:
    q_truth = {w["id"]: w for w in json.loads((DATA / "revealed" / "queries_truth.json").read_text())["worlds"]}
    out = {"role": "ambiguity_groups_descriptive", "note": "Post-reveal extraction; frozen results.json remains the primary scored output.", "horizons": {}}
    for L in (1, 2, 3):
        qpub = json.loads((DATA / "public" / f"L{L}" / "queries.json").read_text())["worlds"]
        groups = defaultdict(list)
        for e in qpub:
            groups[W.canonical_key_digest(e["world"])].append(e["id"])
        recs = []
        for digest, ids in groups.items():
            ids = sorted(ids)
            compat = sorted({(q_truth[i]["rule_name"], q_truth[i]["topology"], q_truth[i]["n"], q_truth[i]["ic"]) for i in ids})
            label_sets = {t: sorted({bool(q_truth[i]["truth"][t]) for i in ids}) for t in TARGETS}
            recs.append({
                "group_size": len(ids),
                "ids": ids,
                "compatible_hidden_worlds": [list(c) for c in compat],
                "target_bool_sets": label_sets,
                "opposite_targets": sorted([t for t, vs in label_sets.items() if len(vs) > 1]),
            })
        recs.sort(key=lambda r: (-r["group_size"], r["ids"]))
        out["horizons"][str(L)] = {
            "n_worlds": sum(r["group_size"] for r in recs),
            "n_groups": len(recs),
            "collision_groups": [r for r in recs if r["group_size"] > 1],
            "all_groups": recs,
        }
    (DATA / "ambiguity_groups.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps({L: {"n_groups": v["n_groups"], "collision_groups": len(v["collision_groups"]),
                          "opposite_groups_any_target": sum(1 for r in v["collision_groups"] if r["opposite_targets"]),
                          "max_group": max([r["group_size"] for r in v["all_groups"]], default=0)}
                      for L, v in out["horizons"].items()}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
