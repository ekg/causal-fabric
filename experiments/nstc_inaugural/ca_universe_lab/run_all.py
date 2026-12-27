"""Run the full CA-universe-lab pipeline and write data/results.json.

Usage (from repository root or anywhere):

    python3 experiments/nstc_inaugural/ca_universe_lab/run_all.py

Deterministic: fixed seeds, iteration in sorted order, no network, no
floats.  After computing all experiment blocks it writes
data/results.json, runs the independent verifier as a subprocess
(verify.py shares no code with the lab modules), embeds the verifier
summary, and writes data/manifest.json with SHA-256 digests.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parents[2]
for p in (str(ROOT), str(LAB)):  # LAB last so lab modules shadow repo-root names
    if p not in sys.path:
        sys.path.insert(0, p)

import experiments  # noqa: E402

DATA = LAB / "data"
DATA.mkdir(exist_ok=True)

SOURCES = [
    "ca.py", "bandgraph.py", "channels.py", "universes.py", "inference.py",
    "experiments.py", "run_all.py", "verify.py", "README.md",
    "tests/test_ca_universe_lab.py",
]


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def no_floats(obj, path="$") -> list:
    """Assert the results structure contains no floats (exactness policy)."""
    bad = []
    if isinstance(obj, float):
        bad.append(path)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            bad += no_floats(v, f"{path}.{k}")
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            bad += no_floats(v, f"{path}[{i}]")
    return bad


def main() -> int:
    t0 = time.time()
    claims = []
    results = {
        "lane": "nstc-inaugural-ca-universe-lab",
        "seed": experiments.SEED,
        "exactness": "integers and rationals only; no floats anywhere in results",
    }

    def run(name, fn, *args):
        t = time.time()
        out = fn(*args)
        dt = time.time() - t
        print(f"[{dt:6.2f}s] {name}")
        return out

    results["e0_rule_table_group"] = run("E0 rule-table group (88 classes)",
                                         experiments.exp0_rule_table_group)
    exp1 = run("E1 multi-channel census N=6", experiments.exp1_multichannel, claims)
    results["e1_multichannel_census"] = {
        k: v for k, v in exp1.items() if not k.startswith("_")
    }
    results["e2_word_coverage"] = run("E2 word coverage", experiments.exp2_word_coverage, claims)
    results["e3_shear_n4"] = run("E3 N=4 shear census", experiments.exp3_shear, claims)
    results["e4_temporal"] = run("E4 tick-multiple equivalence", experiments.exp4_temporal, claims)
    results["e5_patch_geometry"] = run("E5 patch geometry", experiments.exp5_patch_geometry, claims)
    results["e6_line_ring"] = run("E6 line vs ring", experiments.exp6_line_ring, claims)
    results["e7_kmer"] = run("E7 k-mer obstructions", experiments.exp7_kmer, claims)
    results["e8_band_structure"] = run("E8 band automorphism groups", experiments.exp8_band_structure, claims)
    results["e9_blinded_trials"] = run("E9 blinded trials", experiments.exp9_trials, exp1, claims)
    results["e10_adversarial"] = run("E10 adversarial mutations", experiments.exp10_adversarial, exp1, claims)

    results["claims_for_verifier"] = claims
    bad = no_floats(results)
    assert not bad, f"floats found in results: {bad[:5]}"
    results["runtime_seconds_before_verify"] = round(time.time() - t0)

    results_path = DATA / "results.json"
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")

    # independent verifier as a separate process
    v = subprocess.run(
        [sys.executable, str(LAB / "verify.py"), str(results_path)],
        capture_output=True, text=True, timeout=300,
    )
    print(v.stdout.strip()[-2000:])
    if v.returncode != 0:
        print(v.stderr.strip()[-2000:])
        return 1
    vreport = json.loads((DATA / "verify_report.json").read_text())
    results["verifier"] = vreport

    total = time.time() - t0
    results["runtime_seconds_total"] = round(total)
    results_path.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n")

    manifest = {
        "lane": "nstc-inaugural-ca-universe-lab",
        "results_sha256": sha256_file(results_path),
        "verify_report_sha256": sha256_file(DATA / "verify_report.json"),
        "sources_sha256": {s: sha256_file(LAB / s) for s in SOURCES},
        "runtime_seconds": round(total),
        "seed": experiments.SEED,
    }
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print(f"done in {total:.1f}s; results at {results_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
