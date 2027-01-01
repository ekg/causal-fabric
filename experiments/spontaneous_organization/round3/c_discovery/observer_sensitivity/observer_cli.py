"""Isolated public-only observer CLI for C7.

Reads only the public queries JSON path supplied on the command line, computes
the declared pure public observer bundle, and writes predictions plus a
SHA-256 digest.  No private files, provenance names, outcome labels or hidden
paths are read or referenced.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import c7_observers


def canonical_bytes(obj: object) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queries", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    queries_doc = json.loads(Path(args.queries).read_text())
    worlds = queries_doc["worlds"]
    if int(queries_doc.get("world_count", len(worlds))) != len(worlds):
        raise ValueError("query world_count mismatch")
    bundle = c7_observers.pure_observer_bundle(worlds)
    digest = hashlib.sha256(canonical_bytes(bundle)).hexdigest()
    out_doc = {"bundle": bundle, "bundle_sha256": digest}
    Path(args.out).write_text(json.dumps(out_doc, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"world_count": len(worlds), "bundle_sha256": digest}))


if __name__ == "__main__":
    main()
