from __future__ import annotations
import hashlib, json
from pathlib import Path
from . import sections

ROOT = Path(__file__).resolve().parents[2]
LANE_DIR = Path(__file__).resolve().parent
REL_DIR = LANE_DIR.relative_to(ROOT)
LANE = "round24_regularization_deadlines"; OWNER = "round24-regularization-deadlines"; ROUND = 24; PREFIX = "R24REG-"
COMMAND = "python3 -m experiments.round24_regularization_deadlines.run_all"
TEST_COMMAND = "python3 -m pytest -q round24_tests/test_round24_regularization_deadlines.py"
SOURCE_NAMES = ["__init__.py", "core.py", "sections.py", "run_all.py", "notes.md", "claims.tsv"]

def bh(b): return hashlib.sha256(b).hexdigest()
def fh(p): return bh(p.read_bytes())
def claim_count():
    p = LANE_DIR / "claims.tsv"
    if not p.exists(): return 0
    return max(0, len([x for x in p.read_text().splitlines() if x.strip()]) - 1)

def main():
    results = sections.build_results()
    d = LANE_DIR / "data"; d.mkdir(parents=True, exist_ok=True)
    blob = (json.dumps(results, sort_keys=True, indent=2, default=str) + "\n").encode()
    (d / "results.json").write_bytes(blob)
    src = {str((REL_DIR / n).as_posix()): fh(LANE_DIR / n) for n in SOURCE_NAMES if (LANE_DIR / n).exists()}
    tp = ROOT / "round24_tests" / "test_round24_regularization_deadlines.py"
    if tp.exists(): src["round24_tests/test_round24_regularization_deadlines.py"] = fh(tp)
    man = {"lane": LANE, "owner": OWNER, "round": ROUND, "prefix": PREFIX,
           "command": COMMAND, "test_command": TEST_COMMAND,
           "results_file": "data/results.json", "results_sha256": bh(blob),
           "results_bytes": len(blob), "source_sha256": src,
           "check_count": results["summary"]["check_count"],
           "claim_count": claim_count(), "notes_file": "notes.md",
           "parameters": sections.CAPS}
    (LANE_DIR / "manifest.json").write_text(json.dumps(man, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"lane": LANE, "checks_passed": results["summary"]["checks_passed"],
                      "failed_checks": results["summary"]["failed_checks"],
                      "results_sha256": man["results_sha256"]}, sort_keys=True))

if __name__ == "__main__": main()
