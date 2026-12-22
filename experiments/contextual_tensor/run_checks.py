"""Deterministic certificate runner for lane 3.

Usage:
    python3 -m experiments.contextual_tensor.run_checks

Writes ``experiments/contextual_tensor/data/results.json`` with exact
certificate data, code hashes, and validation cross-checks.  No floats are
used as rank/spectrum certificates.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

from . import ca_blocks, certificates

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cross_validate_with_transducer() -> dict:
    """Cross-check our open-rectangle builders against the transducer lane."""
    from experiments.transducer.rectangle import (
        build_block,
        rank_profile as transducer_rank_profile,
    )

    rel_matches = []
    profile_matches = []
    for rule, w, h in [
        (1, 1, 1),
        (5, 1, 2),
        (22, 1, 2),
        (90, 2, 1),
        (7, 2, 1),
        (30, 2, 2),
        (102, 1, 2),
    ]:
        rel_ours = ca_blocks.relation_for_rules([rule] * w, w, h)
        rel_theirs = {inp: out for inp, out in build_block(rule, w, h).relation.items()}
        rel_matches.append(rel_ours == rel_theirs)
        prof_ours = ca_blocks.rank_profile(rule, w, h)
        prof_theirs = {
            k: v["rational_rank"]
            for k, v in transducer_rank_profile(build_block(rule, w, h), check_fraction=False).items()
            if k in ca_blocks.FOUR_PARTY_CUTS
        }
        profile_matches.append(prof_ours == prof_theirs)
    gluing_matches = []
    for rules in ([5, 5, 0], [22, 26], [90, 90, 170], [7, 7, 90]):
        h = 2 if len(rules) == 2 else 1
        left = rules[:-1]
        right = rules[-1:]
        gluing_matches.append(ca_blocks.verify_gluing_exact(left, right, h))
    return {
        "relation_matches_build_block": rel_matches,
        "rank_profile_matches_transducer": profile_matches,
        "gluing_matches_direct_simulation": gluing_matches,
        "all_ok": all(rel_matches) and all(profile_matches) and all(gluing_matches),
    }


def main() -> dict:
    t0 = time.time()
    cert = certificates.full_certificate()
    cross = cross_validate_with_transducer()
    metadata = {
        "schema": "contextual-tensor-lane3-v1",
        "created_by": "experiments.contextual_tensor.run_checks",
        "arithmetic": "exact Q Fractions and exact GF(2); no numerical SVD",
        "code_sha256": {
            name: _sha256_file(HERE / name)
            for name in [
                "exact_linalg.py",
                "linear_context.py",
                "ca_blocks.py",
                "certificates.py",
                "search.py",
            ]
        },
        "runtime_seconds": round(time.time() - t0, 2),
    }
    out = {
        "metadata": metadata,
        "cross_validation": cross,
        "certificates": cert,
    }
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / "results.json"
    path.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return out


if __name__ == "__main__":
    result = main()
    print(
        json.dumps(
            {
                "path": "experiments/contextual_tensor/data/results.json",
                "cross_validation_ok": result["cross_validation"]["all_ok"],
                "runtime_seconds": result["metadata"]["runtime_seconds"],
            },
            indent=1,
        )
    )
