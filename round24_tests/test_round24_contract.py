"""Round-24 verification-contract bridge executed by the quick pytest suite.

The historical tools/reproduce.sh is preserved byte-identically to the baseline;
these tests ensure `bash tools/reproduce.sh --quick` actually runs the Round-24
lane/manifest, Lean and claim-union checkers and fails if any of them fail.
"""
from __future__ import annotations
import hashlib, importlib, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(args):
    r = subprocess.run([sys.executable, *args], cwd=str(ROOT), capture_output=True, text=True)
    assert r.returncode == 0, (args, r.stdout[-2000:], r.stderr[-2000:])


def test_round24_all_lanes_claims_manifests_and_lean():
    _run(["tools/check_round24_all.py"])
    _run(["tools/verify_round24_manifests.py"])
    _run(["tools/check_round24_lean.py"])


LANES = [
    "round24_reconcile","round24_foundations","round24_flagship","round24_graphs",
    "round24_higher_order","round24_memory_rigidity","round24_spatial_geometry",
    "round24_regularization_deadlines","round24_cadence_bridge","round24_nonshannon",
    "round24_causal_lab","round24_sources","round24_priority_time",
    "round24_adversarial_audit",
]


def test_all_lane_exact_builders_reproduce_stored_results():
    lanes = LANES
    for lane in lanes:
        mod = importlib.import_module(f"experiments.{lane}.sections")
        rebuilt = mod.build_results()
        blob = (json.dumps(rebuilt, sort_keys=True, indent=2, default=str) + "\n").encode()
        stored = (ROOT / "experiments" / lane / "data" / "results.json").read_bytes()
        assert blob == stored, f"{lane}: exact solver result not reproduced"
        man = json.loads((ROOT / "experiments" / lane / "manifest.json").read_text())
        assert hashlib.sha256(blob).hexdigest() == man["results_sha256"], f"{lane}: manifest"
